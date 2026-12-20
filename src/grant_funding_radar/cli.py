"""CLI entrypoint for grant-and-funding-radar."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from grant_funding_radar.engine import fetch_grants_gov, score_programs


def main() -> int:
    parser = argparse.ArgumentParser(description="Score grants, cloud credits, and startup funding by EV/hr.")
    parser.add_argument("--grid", default="config/default_radar_grid.json")
    parser.add_argument("--live-grants-keyword", default="")
    args = parser.parse_args()

    grid = json.loads(Path(args.grid).read_text(encoding="utf-8"))
    ranked = score_programs(grid["sample_programs"], grid["parameters"])
    out = {"ranked_count": len(ranked), "top": ranked}
    if args.live_grants_keyword:
        out["live_grants_gov"] = fetch_grants_gov(
            args.live_grants_keyword,
            int(grid["parameters"]["feed_limit"]),
            int(grid["parameters"]["http_timeout_sec"]),
        )
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
