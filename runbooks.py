#!/usr/bin/env python3
"""runbooks: the root shortcut to the runbook editor on http://127.0.0.1:8766/ (--port N, --root DIR)."""
import runpy
import sys
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "skills/suite/determdinistic/editor.py"), run_name="__main__")
