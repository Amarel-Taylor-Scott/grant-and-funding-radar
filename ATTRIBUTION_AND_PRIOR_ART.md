# Attribution, Prior Art, and Originality Notice

This repository contains **original, clean-room Python standard library implementations** released under the MIT License ([LICENSE](LICENSE)). No third-party source code or proprietary grant databases are copied or vendored into `src/` or `config/`.

| Concept Used | Foundational Author(s) / Standard | Reference | Our Implementation |
| --- | --- | --- | --- |
| Expected Value & Value-Density Allocation | J. von Neumann, O. Morgenstern (1944); G. B. Dantzig (1957) | *Theory of Games and Economic Behavior*; value-per-unit-effort knapsack ordering | `expected_value_usd`, `ev_per_hour_usd`, and weighted `priority_score` ranking in `src/grant_funding_radar/engine.py`. |
| Federal Funding Opportunity Search API | U.S. Department of Health and Human Services / Grants.gov | Public Grants.gov REST API (`POST /v1/api/search2`) for posted Notices of Funding Opportunity | Keyless stdlib `urllib.request` connector and agency/deadline normalizer in `fetch_grants_gov()`. |
| Content-Addressed Signal Identifiers | NIST | FIPS 180-4 (SHA-256) | Deterministic `signal_id` digest generation over `(source, opp_id, title)` in `src/grant_funding_radar/engine.py`. |
| Portable Relational & Tabular Persistence | R. Hipp (SQLite); Y. Shafranovich (IETF RFC 4180) | Public-domain SQLite engine; RFC 4180 CSV specification | `export_sqlite_and_csv()` persistence pipeline in `src/grant_funding_radar/engine.py`. |

Please report any missing attribution or license notice issue via the repository issue tracker.
