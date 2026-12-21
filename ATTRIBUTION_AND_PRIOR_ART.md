# Attribution, Prior Art, and Originality Notice

This repository contains **original, clean-room Python standard library implementations** released under the MIT License ([LICENSE](LICENSE)). No third-party source code or proprietary funding databases are copied or vendored into `src/` or `tests/`.

| Concept Used | Foundational Author(s) / Standard | Reference | Our Implementation |
| --- | --- | --- | --- |
| Expected Value & Time-Weighted Capital Allocation | J. von Neumann, O. Morgenstern (1944) | *Theory of Games and Economic Behavior* | Grid-parameterized `EV / hr` and non-dilutive urgency scoring in `src/grant_funding_radar/engine.py`. |
| Public Federal Grants Discovery API | U.S. Department of Health and Human Services / Grants.gov | Public keyless `https://api.grants.gov/v1/api/search2` REST endpoint | Optional read-only `fetch_grants_gov()` query client in `src/grant_funding_radar/engine.py`. |
| JSON Canonicalization Scheme (JCS) | A. Rundgren, B. Jordan, S. Erdtman (2020) | IETF RFC 8785 (*JSON Canonicalization Scheme (JCS)*) | Pure-stdlib UTF-16 code-unit sorting, ECMAScript number formatting, and SHA-256 receipt sealing in `src/grant_funding_radar/jcs.py` and `portal_verifier.py`. |
| Continuous 0-100 Analog Eligibility & Freshness Verification | Teleion Labs Analog Epistemic Architecture | `70.0` default usable floor + sub-floor manifold retention + fail-closed portal handoff | Grid-governed `verify_portal_funding_signals()` in `src/grant_funding_radar/portal_verifier.py`. |

Please report any missing attribution or license notice issue via the repository issue tracker.
