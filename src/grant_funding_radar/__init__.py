"""grant-and-funding-radar: EV/hr funding scorer + Computer-Use portal NOFO/credit verifier with RFC 8785 JCS receipts."""

from .engine import export_sqlite_and_csv, fetch_grants_gov, score_programs
from .jcs import (
    JcsCanonicalizationError,
    jcs_canonicalize,
    jcs_sha256,
    verify_jcs_receipt,
)
from .portal_verifier import (
    PortalSignalVerifierError,
    default_radar_grid_path,
    load_radar_grid,
    verify_portal_funding_signals,
    verify_portal_signal_receipt,
)

__all__ = [
    "JcsCanonicalizationError",
    "PortalSignalVerifierError",
    "default_radar_grid_path",
    "export_sqlite_and_csv",
    "fetch_grants_gov",
    "jcs_canonicalize",
    "jcs_sha256",
    "load_radar_grid",
    "score_programs",
    "verify_jcs_receipt",
    "verify_portal_funding_signals",
    "verify_portal_signal_receipt",
]
__version__ = "0.2.0"
