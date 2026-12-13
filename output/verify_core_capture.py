"""Compatibility entry point for the original Rev A check command."""

import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools" / "verify_core.py"), run_name="__main__")
