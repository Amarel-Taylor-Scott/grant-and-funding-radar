# grant-and-funding-radar

Zero-dependency Python engine for continuously discovering and ranking non-dilutive federal grants (Grants.gov public REST API), startup cloud credits, fellowships, and pre-seed accelerators by expected value per founder hour (`EV / hr`) and continuous `0-100` readiness / win-probability parameters.

## Features

- **Grid-driven EV/hr ranking (`config/default_radar_grid.json`):** Separately weights `0%`-equity cash grants (`cash_weight_pct`), stackable cloud/GPU credits (`credit_weight_pct`), and optional equity rounds (`equity_weight_pct`) with non-dilutive bonuses, deadline urgency multipliers, and `0-100` readiness scaling (`readiness_pct`).
- **Live Grants.gov API connector:** Queries open federal Notices of Funding Opportunity (NOFOs) directly via `https://api.grants.gov/v1/api/search2` without API keys and emits SHA-256 content-addressed signal IDs.
- **Portable persistence:** Exports deterministic SQLite tables (`ranked_opportunities`) and spreadsheet-ready CSV priority pipelines via `export_sqlite_and_csv()`.

## Quickstart

```bash
PYTHONPATH=src python3 -m grant_funding_radar.cli --grid config/default_radar_grid.json
PYTHONPATH=src python3 -m grant_funding_radar.cli --live-grants-keyword "artificial intelligence"
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Signal Interpretation

Each opportunity combines continuous `0-100` input signals (`win_prob_pct` and `readiness_pct`) with category weights and time-to-complete estimates to compute `expected_value_usd`, `ev_per_hour_usd`, and `priority_score`. Rather than binary apply/skip cutoffs, teams rank the full opportunity manifold by `priority_score` and allocate founder hours from the top of the curve downward.

## Reference Artifacts

- Agent Skill specification: [SKILL.md](SKILL.md)
- LLM context index: [llms.txt](llms.txt)
- Prior art & clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

## Ecosystem, Live Browser Playgrounds & Hosted Org Brain

- **Open-Core Analog Org Brain Generator:** [Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)
- **Zero-Upload Browser Playgrounds:** [amarel-taylor-scott.github.io/playgrounds](https://amarel-taylor-scott.github.io/playgrounds/)
- **Free Zero-Login Policy Contradiction Shield:** [teleionlabs.com/grader](https://teleionlabs.com/grader)
- **Managed Multi-Workspace Analog `0-100` Org Brain:** [teleionlabs.com/pricing](https://teleionlabs.com/pricing)

## License

Licensed under the [MIT License](LICENSE).
