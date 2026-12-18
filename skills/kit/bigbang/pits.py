"""Compatibility import for the Pits implementation promoted to the fix skill."""
from pathlib import Path
import runpy

_impl = runpy.run_path(str(Path(__file__).absolute().parent.parent.parent / "fix/scripts/pits.py"))
main, measure, report, trigger, session_id = (_impl[name] for name in ("main", "measure", "report", "trigger", "session_id"))
LEDGER = _impl["LEDGER"]
spend, contracts = _impl["spend"], _impl["contracts"]  # the ledger and the contract list
