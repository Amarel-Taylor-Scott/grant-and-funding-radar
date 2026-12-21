"""Tests for Computer-Use portal NOFO/credit 0-100 analog signal verifier and RFC 8785 JCS."""

from __future__ import annotations

import ast
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from grant_funding_radar import (
    PortalSignalVerifierError,
    cli,
    jcs_canonicalize,
    jcs_sha256,
    load_radar_grid,
    verify_portal_funding_signals,
    verify_portal_signal_receipt,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestPortalFundingSignalVerifier(unittest.TestCase):
    def test_portal_signal_partitioning_handoff_and_os14_scrub(self) -> None:
        captures = [
            {
                "opp_id": "NSF-SBIR-2026",
                "title": "NSF SBIR Phase I",
                "portal_url": "https://seedfund.nsf.gov/sbir",
                "captured_text": "Open deep-tech NOFO. Contact grants@example.com with Bearer secret_token_99887766.",
                "eligibility_0_100": 92.0,
                "days_since_verified": 2,
                "days_to_deadline": 25,
                "source_refs": ["https://seedfund.nsf.gov/sbir", "https://api.grants.gov/v1/api/search2"],
            },
            {
                "opp_id": "CLOUD-CREDITS-STALE",
                "title": "Stale Cloud Credits",
                "portal_url": "https://credits.example.test",
                "captured_text": "Older credit tier needing refresh.",
                "eligibility_0_100": 70.0,
                "days_since_verified": 28,
                "days_to_deadline": 15,
                "source_refs": ["https://credits.example.test"],
            },
            {
                "opp_id": "EXPIRED-NOFO",
                "title": "Expired Solicitation",
                "portal_url": "https://grants.example.test/expired",
                "captured_text": "Closed yesterday.",
                "eligibility_0_100": 90.0,
                "days_since_verified": 1,
                "days_to_deadline": -2,
                "source_refs": ["a", "b"],
            },
            {
                "opp_id": "SAM-LOGIN-GATE",
                "title": "SAM Portal Login",
                "portal_url": "https://sam.gov/auth",
                "captured_text": "Sign in via Login.gov and enter your 2FA code to continue.",
                "eligibility_0_100": 95.0,
                "days_since_verified": 0,
                "days_to_deadline": 30,
                "source_refs": ["a", "b"],
            },
        ]

        receipt = verify_portal_funding_signals(captures)
        self.assertEqual(receipt["regime"], "default")
        self.assertEqual(receipt["usable_confidence_floor_0_100"], 70.0)
        self.assertEqual(receipt["usable_primary_ids"], ["NSF-SBIR-2026"])
        self.assertEqual(receipt["retained_manifold_ids"], ["CLOUD-CREDITS-STALE", "EXPIRED-NOFO"])
        self.assertEqual(receipt["operator_handoff_ids"], ["SAM-LOGIN-GATE"])
        self.assertEqual(len(receipt["receipt_sha256"]), 64)
        self.assertTrue(verify_portal_signal_receipt(receipt))

        dumped = json.dumps(receipt)
        self.assertNotIn("grants@example.com", dumped)
        self.assertNotIn("secret_token_99887766", dumped)
        self.assertIn("[REDACTED_EMAIL]", dumped)
        self.assertIn("Bearer [REDACTED_TOKEN]", dumped)

    def test_regimes_shift_usable_floor_and_freshness_window(self) -> None:
        cap = [{
            "opp_id": "MID-NOFO",
            "title": "Mid Confidence NOFO",
            "portal_url": "https://grants.example.test/mid",
            "captured_text": "Eligible AI solicitation.",
            "eligibility_0_100": 80.0,
            "days_since_verified": 7,
            "days_to_deadline": 20,
            "source_refs": ["ref1", "ref2"],
        }]
        r_def = verify_portal_funding_signals(cap, regime="default")
        r_strict = verify_portal_funding_signals(cap, regime="strict_nofo")
        self.assertEqual(r_def["usable_primary_ids"], ["MID-NOFO"])
        self.assertEqual(r_strict["usable_confidence_floor_0_100"], 80.0)
        self.assertEqual(r_strict["usable_primary_ids"], [])
        self.assertEqual(r_strict["retained_manifold_ids"], ["MID-NOFO"])

    def test_unknown_regime_raises(self) -> None:
        with self.assertRaises(PortalSignalVerifierError):
            verify_portal_funding_signals([], regime="unknown_regime")

    def test_jcs_and_tamper_detection(self) -> None:
        self.assertEqual(jcs_canonicalize({"b": -0.0, "a": 1.0}), '{"a":1,"b":0}')
        self.assertEqual(jcs_sha256({"k": 1, "m": 2}), jcs_sha256({"m": 2, "k": 1}))
        receipt = verify_portal_funding_signals([{"opp_id": "x1", "title": "Grant", "captured_text": "Open"}])
        self.assertTrue(verify_portal_signal_receipt(receipt))
        tampered = dict(receipt)
        tampered["usable_primary_count"] = 99
        self.assertFalse(verify_portal_signal_receipt(tampered))

    def test_cli_portal_verify_and_receipt_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cap_file = Path(td) / "captures.json"
            cap_file.write_text(
                json.dumps({
                    "captures": [
                        {
                            "opp_id": "CLI-NOFO",
                            "title": "CLI Grant",
                            "portal_url": "https://grants.example.test/cli",
                            "captured_text": "Open research NOFO",
                            "eligibility_0_100": 90.0,
                            "days_since_verified": 1,
                            "days_to_deadline": 18,
                            "source_refs": ["r1", "r2"],
                        }
                    ]
                }),
                encoding="utf-8",
            )
            buf = io.StringIO()
            with patch.object(sys, "argv", ["grant-and-funding-radar", "--verify-portal-json", str(cap_file)]), redirect_stdout(buf):
                rc = cli.main()
            self.assertEqual(rc, 0)
            rcpt_file = Path(td) / "receipt.json"
            rcpt_file.write_text(buf.getvalue(), encoding="utf-8")

            buf_v = io.StringIO()
            with patch.object(sys, "argv", ["grant-and-funding-radar", "--verify-receipt", str(rcpt_file)]), redirect_stdout(buf_v):
                rc_v = cli.main()
            self.assertEqual(rc_v, 0)
            self.assertTrue(json.loads(buf_v.getvalue())["valid"])

            tampered = json.loads(buf.getvalue())
            tampered["regime"] = "tampered"
            rcpt_file.write_text(json.dumps(tampered), encoding="utf-8")
            buf_bad = io.StringIO()
            with patch.object(sys, "argv", ["grant-and-funding-radar", "--verify-receipt", str(rcpt_file)]), redirect_stdout(buf_bad):
                rc_bad = cli.main()
            self.assertEqual(rc_bad, 1)
            self.assertFalse(json.loads(buf_bad.getvalue())["valid"])

    def test_zero_hardcoded_magic_literals_ast_gate(self) -> None:
        grid = load_radar_grid()
        allowed = set(grid["portal_signal_verifier"]["allowed_numeric_literals"])
        src_dir = REPO_ROOT / "src" / "grant_funding_radar"
        violations = []
        for path in (src_dir / "jcs.py", src_dir / "portal_verifier.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                    if node.value not in allowed:
                        violations.append(f"{path.name}:{node.lineno}: {node.value!r}")
        self.assertEqual(violations, [], f"Hardcoded numeric literals found: {violations}")


if __name__ == "__main__":
    unittest.main()
