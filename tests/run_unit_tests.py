#!/usr/bin/env python3

from __future__ import annotations

import importlib.util
import inspect
import sys
import traceback
from pathlib import Path


ROOT = Path(__file__).resolve().parent
UNIT_DIR = ROOT / "unit"


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def iter_test_functions(module):
    for name, obj in inspect.getmembers(module):
        if name.startswith("test_") and inspect.isfunction(obj):
            yield name, obj


def main() -> int:
    failures = []
    executed = 0

    for path in sorted(UNIT_DIR.glob("test_*.py")):
        module = load_module(path)
        for name, test_func in iter_test_functions(module):
            executed += 1
            try:
                test_func()
                print(f"PASS {path.name}::{name}")
            except Exception:
                failures.append((path.name, name, traceback.format_exc()))
                print(f"FAIL {path.name}::{name}")

    print(f"\nExecuted {executed} tests")
    if failures:
        print(f"Failures: {len(failures)}\n")
        for file_name, test_name, tb in failures:
            print(f"--- {file_name}::{test_name} ---")
            print(tb)
        return 1

    print("All tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
