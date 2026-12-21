---
name: grant-and-funding-radar
description: Zero-dependency Python engine for ranking non-dilutive grants, cloud startup credits, and accelerators by expected value per founder hour (EV/hr) with optional live Grants.gov NOFO discovery and SQLite/CSV export.
---

# grant-and-funding-radar

Use this skill to evaluate and prioritize non-dilutive federal R&D grants, cloud/compute credit programs, fellowships, and startup accelerators using a grid-configured expected-value-per-hour (`EV / hr`) model, with optional live search against the public Grants.gov REST endpoint.

## Guarantees and Scope

- Pure Python 3.10+ standard library (`json`, `csv`, `sqlite3`, `hashlib`, `urllib.request`, `argparse`): zero third-party runtime dependencies.
- Grid-parameterized scoring (`config/default_radar_grid.json`): category weights (`cash_weight_pct`, `credit_weight_pct`, `equity_weight_pct`), non-dilutive multipliers, urgency windows, minimum hour denominators, and timeouts are resolved from declarative JSON configuration.
- Offline-first evaluation: `score_programs()` and `export_sqlite_and_csv()` run completely offline; network access occurs only when `--live-grants-keyword` is explicitly passed.

## Deterministic CLI Workflow

```bash
# 1. Rank configured programs offline by EV/hr and composite priority_score
PYTHONPATH=src python3 -m grant_funding_radar.cli --grid config/default_radar_grid.json

# 2. Query live posted Notices of Funding Opportunity from Grants.gov alongside grid ranking
PYTHONPATH=src python3 -m grant_funding_radar.cli --grid config/default_radar_grid.json --live-grants-keyword "artificial intelligence"

# 3. Export ranked pipeline to SQLite and CSV from Python
PYTHONPATH=src python3 -c "import json; from pathlib import Path; from grant_funding_radar.engine import score_programs, export_sqlite_and_csv; g = json.loads(Path('config/default_radar_grid.json').read_text()); export_sqlite_and_csv(score_programs(g['sample_programs'], g['parameters']), Path('/tmp/radar.sqlite'), Path('/tmp/radar.csv'))"

# 4. Run unit test suite
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Signal Interpretation

Instead of binary yes/no eligibility labels, `grant-and-funding-radar` consumes and normalizes `0-100` continuous signals to order capital opportunities:

| Signal / Metric | Scale / Unit | Epistemic & Operational Meaning |
| --- | --- | --- |
| `win_prob_pct` | `0 - 100` | Estimated analog confidence of award given current technical and organizational evidence |
| `readiness_pct` | `0 - 100` | Submission readiness signal strength (registrations, narrative completeness, supporting exhibits) |
| `ev_per_hour_usd` | USD / hr | Raw expected dollar yield per founder/grant-writer hour (`(award_mid_usd * win_prob) / hours`) |
| `priority_score` | Weighted USD / hr | Urgency-, dilution-, category-, and `0-100` readiness-adjusted value density for queue ordering |

Normalize `priority_score` across an active cohort (`100 * score / max_score`) when merging funding opportunities into a `0-100` Analog Org Brain decision queue.

## Reference Files

- Overview and quickstart: [README.md](README.md)
- Default scoring grid: [config/default_radar_grid.json](config/default_radar_grid.json)
- LLM discovery manifest: [llms.txt](llms.txt)
- Prior art and originality notice: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
- License terms: [LICENSE](LICENSE)
