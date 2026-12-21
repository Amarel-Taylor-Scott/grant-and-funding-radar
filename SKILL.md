---
name: grant-and-funding-radar
description: Zero-dependency Python EV/hr funding ranker and Computer-Use portal-harvested NOFO/credit 0-100 analog signal verifier (70.0 default usable floor) with RFC 8785 JCS receipts and Grants.gov NOFO discovery.
---

# grant-and-funding-radar

Use this skill to rank non-dilutive federal R&D grants, cloud credit programs, and accelerators by expected value per founder hour (`EV / hr`) and to verify Computer-Use portal-harvested NOFO/credit captures on a continuous `0-100` analog eligibility and freshness scale (`70.0` default usable floor) with tamper-evident RFC 8785 JCS SHA-256 receipts.

## Guarantees and Scope

- Pure Python 3.10+ standard library (`json`, `csv`, `sqlite3`, `hashlib`, `hmac`, `re`, `urllib.request`, `argparse`): zero third-party runtime dependencies.
- Grid-parameterized scoring & verification (`config/default_radar_grid.json` and `src/grant_funding_radar/data/default_radar_grid.json`): category weights, urgency multipliers, freshness decay windows, usable floors (`default` `70.0`, `strict_nofo` `80.0`, `fast_triage` `60.0`), and JCS limits are resolved declaratively.
- Fail-closed portal handoff & OS-14 redaction: Login.gov / SAM.gov / CAPTCHA / MFA checkpoints immediately force `halt_for_operator_handoff` (`0.0` confidence), and Bearer/API keys + emails are redacted before receipt sealing.

## Deterministic CLI Workflow

```bash
# 1. Rank configured programs offline by EV/hr and composite priority_score
PYTHONPATH=src python3 -m grant_funding_radar.cli --grid config/default_radar_grid.json

# 2. Verify Computer-Use portal-harvested NOFO/credit captures + RFC 8785 JCS receipt
PYTHONPATH=src python3 -m grant_funding_radar.cli --verify-portal-json captures.json > portal_receipt.json
PYTHONPATH=src python3 -m grant_funding_radar.cli --verify-receipt portal_receipt.json

# 3. Query live posted Notices of Funding Opportunity from Grants.gov
PYTHONPATH=src python3 -m grant_funding_radar.cli --live-grants-keyword "artificial intelligence"

# 4. Run full unit and AST zero-magic-literal test suite
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Reference Files

- Overview and quickstart: [README.md](README.md)
- Default scoring & verification grid: [config/default_radar_grid.json](config/default_radar_grid.json)
- LLM discovery manifest: [llms.txt](llms.txt)
- Prior art and originality notice: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
- License terms: [LICENSE](LICENSE)
