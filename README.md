# grant-and-funding-radar

Zero-dependency Python engine for continuously discovering and ranking non-dilutive federal grants (Grants.gov public REST API), startup cloud credits, fellowships, and pre-seed accelerators by expected value per founder hour (`EV / hr`).

## Features
- **Grid-driven EV/hr ranking:** Separately weights 0%-equity cash grants, stackable cloud/GPU credits, and optional equity rounds with deadline urgency multipliers.
- **Live Grants.gov API connector:** Queries open federal Notices of Funding Opportunity (NOFOs) directly without API keys.
- **Portable persistence:** Exports deterministic SQLite + Sheets-ready CSV priority pipelines.

## Quickstart
```bash
PYTHONPATH=src python3 -m grant_funding_radar.cli --grid config/default_radar_grid.json
PYTHONPATH=src python3 -m grant_funding_radar.cli --live-grants-keyword "artificial intelligence"
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License
MIT
