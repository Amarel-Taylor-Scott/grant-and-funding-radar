# grant-and-funding-radar

Zero-dependency Python engine for continuously discovering, verifying, and ranking non-dilutive federal grants (Grants.gov public REST API), startup cloud credits, fellowships, and Computer-Use portal-harvested NOFO captures by expected value per founder hour (`EV / hr`), continuous `0-100` analog eligibility & freshness confidence (`70.0` default usable floor), and tamper-evident **RFC 8785 JCS SHA-256 receipts**.

## Features (`v0.2.0`)

- **Computer-Use Portal NOFO & Credit Signal Verifier (`portal_verifier.py`, `jcs.py`):** Evaluates portal-harvested NOFO and cloud-credit captures across eligibility, freshness decay, and source provenance on a continuous `0-100` analog scale (`70.0` `default`, `80.0` `strict_nofo`, `60.0` `fast_triage`), retains stale/sub-floor opportunities in `retained_low_confidence_manifold`, fails closed (`0.0`, `halt_for_operator_handoff`) on Login.gov/SAM.gov/CAPTCHA/MFA gates, scrubs OS-14 secrets/emails, and seals every report with an RFC 8785 JCS SHA-256 receipt (`verify_portal_signal_receipt`).
- **Grid-driven EV/hr ranking (`config/default_radar_grid.json`):** Separately weights `0%`-equity cash grants (`cash_weight_pct`), stackable cloud/GPU credits (`credit_weight_pct`), and optional equity rounds (`equity_weight_pct`) with non-dilutive bonuses, deadline urgency multipliers, and `0-100` readiness scaling (`readiness_pct`).
- **Live Grants.gov API connector:** Queries open federal Notices of Funding Opportunity (NOFOs) directly via `https://api.grants.gov/v1/api/search2` without API keys and emits SHA-256 content-addressed signal IDs.
- **Portable persistence:** Exports deterministic SQLite tables (`ranked_opportunities`) and spreadsheet-ready CSV priority pipelines via `export_sqlite_and_csv()`.

## Quickstart

```bash
# Offline EV/hr ranking
PYTHONPATH=src python3 -m grant_funding_radar.cli --grid config/default_radar_grid.json

# Verify Computer-Use portal-harvested NOFO / credit captures + RFC 8785 JCS receipt
PYTHONPATH=src python3 -m grant_funding_radar.cli --verify-portal-json captures.json > portal_receipt.json
PYTHONPATH=src python3 -m grant_funding_radar.cli --verify-receipt portal_receipt.json

# Live Grants.gov NOFO query
PYTHONPATH=src python3 -m grant_funding_radar.cli --live-grants-keyword "artificial intelligence"

# Run full unit + AST zero-magic-literal test suite
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

```python
from grant_funding_radar import verify_portal_funding_signals, verify_portal_signal_receipt

receipt = verify_portal_funding_signals([
    {
        "opp_id": "NSF-SBIR-2026",
        "title": "NSF SBIR Phase I",
        "portal_url": "https://seedfund.nsf.gov/",
        "captured_text": "Open solicitation for deep tech small businesses.",
        "eligibility_0_100": 90.0,
        "days_since_verified": 2,
        "days_to_deadline": 24,
        "source_refs": ["https://seedfund.nsf.gov/", "https://api.grants.gov/v1/api/search2"],
    }
])
assert receipt["usable_primary_ids"] == ["NSF-SBIR-2026"]
assert receipt["usable_confidence_floor_0_100"] == 70.0
assert verify_portal_signal_receipt(receipt) is True
```

## Reference Artifacts

- Agent Skill specification: [SKILL.md](SKILL.md)
- LLM context index: [llms.txt](llms.txt)
- Prior art & clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

## Analog Org Brain & Computer-Use Ecosystem

- **Open-Core Analog Org Brain Generator:** [Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)
- **Computer-Use Org Brain Overview:** [teleionlabs.com/computer-use](https://teleionlabs.com/computer-use)
- **Zero-Login 0-100 Analog Contradiction Grader:** [teleionlabs.com/grader](https://teleionlabs.com/grader)
- **Interactive Pre-Click Confidence Co-Pilot Playground:** [amarel-taylor-scott.github.io/playgrounds/pre-click-confidence-copilot](https://amarel-taylor-scott.github.io/playgrounds/pre-click-confidence-copilot/)
- [Teleion Labs](https://teleionlabs.com/): Your Org Brain is a combined graph and vector database that supercharges your bots and agents.

## License

Licensed under the [MIT License](LICENSE).
