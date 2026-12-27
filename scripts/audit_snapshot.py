#!/usr/bin/env python3
"""Audit a CardioZFIN snapshot from a source checkout."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from cardiozfin.audit import main


if __name__ == "__main__":
    raise SystemExit(main())
