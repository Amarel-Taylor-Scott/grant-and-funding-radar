"""EV-per-hour grant, credit, and accelerator scorer + multi-API live radar."""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import urllib.request
from pathlib import Path
from typing import Any


def score_programs(programs: list[dict[str, Any]], params: dict[str, Any]) -> list[dict[str, Any]]:
    pct_div = float(params["pct_divisor"])
    cash_w = float(params["cash_weight_pct"]) / pct_div
    eq_w = float(params["equity_weight_pct"]) / pct_div
    cred_w = float(params["credit_weight_pct"]) / pct_div
    nd_bonus = 1.0 + (float(params["non_dilutive_bonus_pct"]) / pct_div)
    urg_days = int(params["urgent_deadline_days"])
    urg_mult = float(params["urgent_multiplier_pct"]) / pct_div
    min_hrs = 1.0 / float(params["min_hours_denom"])
    digits = int(params["round_digits"])

    ranked: list[dict[str, Any]] = []
    for item in programs:
        cat = str(item["category"])
        ev = float(item["award_mid_usd"]) * (float(item["win_prob_pct"]) / pct_div)
        hrs = max(min_hrs, float(item["hours_to_complete"]))
        ev_hr = ev / hrs
        val_w = cash_w if cat in ("cash_grant", "cash_prize") else (cred_w if cat == "cloud_credits" else eq_w)
        mult = (nd_bonus if bool(item.get("non_dilutive", True)) else 1.0) * (
            urg_mult if int(item.get("days_to_deadline", 0)) <= urg_days else 1.0
        )
        ready = float(item.get("readiness_pct", pct_div)) / pct_div
        ranked.append(
            {
                **item,
                "expected_value_usd": round(ev, digits),
                "ev_per_hour_usd": round(ev_hr, digits),
                "priority_score": round(ev_hr * val_w * mult * ready, digits),
            }
        )
    ranked.sort(key=lambda r: (r["priority_score"], r["expected_value_usd"]), reverse=True)
    return ranked


def fetch_grants_gov(keyword: str, limit: int, timeout_sec: int) -> list[dict[str, Any]]:
    req = urllib.request.Request(
        "https://api.grants.gov/v1/api/search2",
        data=json.dumps({"keyword": keyword, "oppStatuses": "posted", "rows": limit}).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "grant-funding-radar/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    hits = ((data.get("data") or {}).get("oppHits")) or data.get("oppHits") or []
    out: list[dict[str, Any]] = []
    for h in hits[:limit]:
        oid = str(h.get("id") or "")
        title = " ".join(str(h.get("title") or "").split())
        if not title:
            continue
        out.append(
            {
                "signal_id": hashlib.sha256(f"grants|{oid}|{title}".encode("utf-8")).hexdigest()[:16],
                "source": "grants_gov",
                "agency": str(h.get("agencyCode") or "FED"),
                "close_date": str(h.get("closeDate") or "rolling"),
                "title": title,
                "url": f"https://www.grants.gov/search-results-detail/{oid}" if oid else "https://www.grants.gov/",
            }
        )
    return out


def export_sqlite_and_csv(ranked: list[dict[str, Any]], sqlite_path: Path, csv_path: Path) -> None:
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(sqlite_path))
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS ranked_opportunities ("
            "opp_id TEXT PRIMARY KEY, name TEXT, category TEXT, non_dilutive INTEGER, "
            "expected_value_usd REAL, ev_per_hour_usd REAL, priority_score REAL, url TEXT)"
        )
        conn.execute("DELETE FROM ranked_opportunities")
        conn.executemany(
            "INSERT INTO ranked_opportunities VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    r["opp_id"], r["name"], r["category"], 1 if r["non_dilutive"] else 0,
                    r["expected_value_usd"], r["ev_per_hour_usd"], r["priority_score"], r["url"],
                )
                for r in ranked
            ],
        )
        conn.commit()
    finally:
        conn.close()

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "opp_id", "name", "category", "non_dilutive", "expected_value_usd", "ev_per_hour_usd", "priority_score", "url"])
        for idx, r in enumerate(ranked, start=1):
            w.writerow([idx, r["opp_id"], r["name"], r["category"], r["non_dilutive"], r["expected_value_usd"], r["ev_per_hour_usd"], r["priority_score"], r["url"]])
