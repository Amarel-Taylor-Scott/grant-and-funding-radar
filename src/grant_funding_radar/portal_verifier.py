"""Computer-Use portal-harvested NOFO and credit signal verifier with 0-100 analog confidence and RFC 8785 JCS receipts."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .jcs import jcs_sha256, verify_jcs_receipt


class PortalSignalVerifierError(ValueError):
    """Raised when the portal signal verifier grid, regime, or capture input is invalid."""


def default_radar_grid_path() -> Path:
    pkg = Path(__file__).resolve().parent / "data" / "default_radar_grid.json"
    if pkg.is_file():
        return pkg
    return Path(__file__).resolve().parent.parent.parent / "config" / "default_radar_grid.json"


def load_radar_grid(path: Optional[str | Path] = None) -> Dict[str, Any]:
    """Load the declarative grant-and-funding-radar grid JSON."""
    target = default_radar_grid_path() if path is None else Path(path)
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "portal_signal_verifier" not in data:
        raise PortalSignalVerifierError(f"Grid at {target} missing 'portal_signal_verifier' section")
    return data


def _clamp(value: float, low: float, high: float) -> float:
    if value < low:
        return low
    if value > high:
        return high
    return value


def _scrub_os14(raw: str, specs: Sequence[Mapping[str, Any]]) -> str:
    text = str(raw or "")
    for spec in specs:
        text = re.sub(str(spec["regex"]), str(spec["replacement"]), text)
    return text.strip()


def _detect_handoff(text: str, specs: Sequence[Mapping[str, Any]]) -> List[str]:
    hits: List[str] = []
    if not text:
        return hits
    for spec in specs:
        rx = re.compile(str(spec["regex"]), re.IGNORECASE)
        if rx.search(text):
            hits.append(str(spec["id"]))
    return hits


def verify_portal_funding_signals(
    captures: Sequence[Mapping[str, Any]],
    *,
    grid: Optional[Mapping[str, Any]] = None,
    regime: Optional[str] = None,
    usable_floor_override: Optional[float] = None,
) -> Dict[str, Any]:
    """Verify Computer-Use portal-harvested NOFO and credit captures with 0-100 analog confidence and RFC 8785 JCS receipts."""
    active_grid = load_radar_grid() if grid is None else grid
    pv = active_grid["portal_signal_verifier"]
    regimes = pv["regimes"]
    selected_regime = str(pv["default_regime"]) if regime is None else str(regime)
    if selected_regime not in regimes:
        raise PortalSignalVerifierError(
            f"Unknown regime {selected_regime!r}; available: {sorted(regimes.keys())}"
        )

    regime_cfg = regimes[selected_regime]
    scale_max = float(pv["scale_max"])
    round_digits = int(pv["round_digits"])
    hex_len = int(pv["sha256_hex_length"])
    max_excerpt = int(pv["max_excerpt_chars"])
    floor_bounds = pv["bounds"]["usable_confidence_floor_0_100"]

    raw_floor = (
        float(regime_cfg["usable_confidence_floor_0_100"])
        if usable_floor_override is None
        else float(usable_floor_override)
    )
    usable_floor = round(
        _clamp(raw_floor, float(floor_bounds[0]), float(floor_bounds[1])),
        round_digits,
    )
    max_age_days = max(1, int(regime_cfg["max_freshness_age_days"]))

    weights = pv["weights"]
    w_elig = float(weights["eligibility"])
    w_fresh = float(weights["freshness"])
    w_prov = float(weights["provenance"])
    w_total = w_elig + w_fresh + w_prov

    default_elig = float(pv["default_eligibility_0_100"])
    ref_sat = max(1, int(pv["provenance_refs_saturation"]))
    expired_penalty = float(pv["expired_deadline_penalty_0_100"])
    handoff_specs = pv["handoff_patterns"]
    scrub_specs = pv["scrub_patterns"]

    verified_records: List[Dict[str, Any]] = []
    usable_ids: List[str] = []
    retained_ids: List[str] = []
    handoff_ids: List[str] = []

    for idx, cap in enumerate(captures):
        if not isinstance(cap, Mapping):
            raise PortalSignalVerifierError(f"Capture at index {idx} must be a mapping")
        opp_id = str(cap.get("opp_id") or f"portal_opp_{idx}")
        title = _scrub_os14(str(cap.get("title") or opp_id), scrub_specs)
        portal_url = _scrub_os14(str(cap.get("portal_url") or cap.get("url") or ""), scrub_specs)
        raw_text = str(cap.get("captured_text") or cap.get("text") or "")
        scrubbed_text = _scrub_os14(raw_text, scrub_specs)
        excerpt = " ".join(scrubbed_text.split())[:max_excerpt]

        handoff_flags = _detect_handoff(raw_text + " " + portal_url, handoff_specs)
        if bool(cap.get("human_handoff_required", False)) and "explicit_human_handoff_flag" not in handoff_flags:
            handoff_flags.append("explicit_human_handoff_flag")
        human_handoff = bool(handoff_flags)

        raw_elig = cap.get("eligibility_0_100")
        elig_score = _clamp(
            default_elig if raw_elig is None else float(raw_elig),
            0.0,
            scale_max,
        )

        age_days = max(0.0, float(cap.get("days_since_verified", 0.0)))
        fresh_ratio = _clamp(1.0 - (age_days / float(max_age_days)), 0.0, 1.0)
        fresh_score = round(fresh_ratio * scale_max, round_digits)

        refs = cap.get("source_refs")
        if isinstance(refs, Sequence) and not isinstance(refs, (str, bytes)):
            ref_count = len(refs)
        else:
            ref_count = 1 if portal_url else 0
        prov_ratio = _clamp(float(ref_count) / float(ref_sat), 0.0, 1.0)
        prov_score = round(prov_ratio * scale_max, round_digits)

        days_to_deadline = cap.get("days_to_deadline")
        deadline_expired = days_to_deadline is not None and float(days_to_deadline) < 0.0

        blended = (
            (w_elig * elig_score)
            + (w_fresh * fresh_score)
            + (w_prov * prov_score)
        ) / w_total
        if human_handoff:
            analog_conf = 0.0
        else:
            penalty = expired_penalty if deadline_expired else 0.0
            analog_conf = round(_clamp(blended - penalty, 0.0, scale_max), round_digits)

        margin = round(analog_conf - usable_floor, round_digits)
        meets_floor = (not human_handoff) and (not deadline_expired) and (analog_conf >= usable_floor)

        if human_handoff:
            verdict = "halt_for_operator_handoff"
            routing_band = "operator_handoff_quarantine"
            handoff_ids.append(opp_id)
        elif meets_floor:
            verdict = "verified_usable_signal"
            routing_band = "usable_primary"
            usable_ids.append(opp_id)
        else:
            verdict = "retained_needs_refresh_or_review"
            routing_band = "retained_low_confidence_manifold"
            retained_ids.append(opp_id)

        verified_records.append({
            "opp_id": opp_id,
            "title": title,
            "portal_url": portal_url,
            "eligibility_confidence_0_100": round(elig_score, round_digits),
            "freshness_confidence_0_100": fresh_score,
            "provenance_confidence_0_100": prov_score,
            "analog_signal_confidence_0_100": analog_conf,
            "usable_confidence_floor_0_100": usable_floor,
            "confidence_margin_vs_floor": margin,
            "meets_usable_confidence_floor": meets_floor,
            "deadline_expired": deadline_expired,
            "human_handoff_required": human_handoff,
            "handoff_flags": handoff_flags,
            "signal_verdict": verdict,
            "routing_band": routing_band,
            "scrubbed_excerpt": excerpt,
        })

    body: Dict[str, Any] = {
        "schema_id": str(pv["receipt_schema_id"]),
        "grid_schema_id": str(active_grid["schema_id"]),
        "regime": selected_regime,
        "usable_confidence_floor_0_100": usable_floor,
        "max_freshness_age_days": max_age_days,
        "total_signals": len(verified_records),
        "usable_primary_count": len(usable_ids),
        "retained_manifold_count": len(retained_ids),
        "operator_handoff_count": len(handoff_ids),
        "usable_primary_ids": usable_ids,
        "retained_manifold_ids": retained_ids,
        "operator_handoff_ids": handoff_ids,
        "records": verified_records,
    }
    receipt_sha = jcs_sha256(body, grid=active_grid)[:hex_len]
    return {**body, "receipt_sha256": receipt_sha}


def verify_portal_signal_receipt(
    receipt: Mapping[str, Any],
    *,
    grid: Optional[Mapping[str, Any]] = None,
) -> bool:
    """Return True iff the receipt matches its embedded RFC 8785 JCS SHA-256 digest."""
    active_grid = load_radar_grid() if grid is None else grid
    return verify_jcs_receipt(receipt, hash_field="receipt_sha256", grid=active_grid)
