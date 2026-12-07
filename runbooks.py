#!/usr/bin/env python3
"""runbooks: the root shortcut to the runbook flow. No arguments serves it and saves edits to rail/runbooks.flow.csv;
any arguments go to skills/suite/determdinistic/runbooks.py (--write, --diff, --check, --bot-prompt, --serve --port N)."""
import runpy
import sys
from pathlib import Path

sys.argv = [sys.argv[0], *(sys.argv[1:] or ["--serve"])]
runpy.run_path(str(Path(__file__).resolve().parent / "skills/suite/determdinistic/runbooks.py"), run_name="__main__")
