"""CLI entrypoint for grant-and-funding-radar."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from grant_funding_radar.engine import fetch_grants_gov, score_programs
from grant_funding_radar.portal_verifier import (
    load_radar_grid,
    verify_portal_funding_signals,
    verify_portal_signal_receipt,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Score grants, cloud credits, and Computer-Use portal-harvested NOFO signals with 0-100 analog confidence and RFC 8785 JCS receipts."
    )
    parser.add_argument("--grid", default=None, help="Optional path to default_radar_grid.json")
    parser.add_argument("--live-grants-keyword", default="", help="Optional Grants.gov live search keyword")
    parser.add_argument("--verify-portal-json", default="", help="Path to JSON file of Computer-Use portal NOFO/credit captures")
    parser.add_argument("--regime", default=None, help="Portal verifier regime (default 70/100, strict_nofo 80/100, fast_triage 60/100)")
    parser.add_argument("--usable-floor", type=float, default=None, help="Optional 0-100 usable confidence floor override")
    parser.add_argument("--verify-receipt", default="", help="Verify an RFC 8785 JCS portal signal receipt JSON file")
    args = parser.parse_args()

    grid = load_radar_grid(args.grid)
    indent = int(grid["portal_signal_verifier"]["json_indent"])

    if args.verify_receipt:
        receipt = json.loads(Path(args.verify_receipt).read_text(encoding="utf-8"))
        ok = verify_portal_signal_receipt(receipt, grid=grid)
        print(json.dumps({"valid": ok, "receipt_sha256": receipt.get("receipt_sha256") if isinstance(receipt, dict) else None}, indent=indent))
        return 0 if ok else 1

    if args.verify_portal_json:
        raw = json.loads(Path(args.verify_portal_json).read_text(encoding="utf-8"))
        captures = raw.get("captures", []) if isinstance(raw, dict) else raw
        receipt = verify_portal_funding_signals(
            captures,
            grid=grid,
            regime=args.regime,
            usable_floor_override=args.usable_floor,
        )
        print(json.dumps(receipt, indent=indent))
        return 0

    ranked = score_programs(grid["sample_programs"], grid["parameters"])
    out = {"ranked_count": len(ranked), "top": ranked}
    if args.live_grants_keyword:
        out["live_grants_gov"] = fetch_grants_gov(
            args.live_grants_keyword,
            int(grid["parameters"]["feed_limit"]),
            int(grid["parameters"]["http_timeout_sec"]),
        )
    print(json.dumps(out, indent=indent))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
