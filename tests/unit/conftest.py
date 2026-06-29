import importlib.util
import sys
import types
from pathlib import Path


ROOT = Path("/Users/rkrishn2/Documents/New project 7")


def _ensure_package(name):
    if name not in sys.modules:
        module = types.ModuleType(name)
        module.__path__ = []
        sys.modules[name] = module
    return sys.modules[name]


def _load_module(fullname, file_path):
    spec = importlib.util.spec_from_file_location(fullname, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.modules[fullname] = module
    return module


def pytest_configure():
    _ensure_package("ansible_collections")
    _ensure_package("ansible_collections.cisco")
    _ensure_package("ansible_collections.cisco.cimc")
    _ensure_package("ansible_collections.cisco.cimc.plugins")
    _ensure_package("ansible_collections.cisco.cimc.plugins.module_utils")

    _load_module(
        "ansible_collections.cisco.cimc.plugins.module_utils.cimc",
        ROOT / "plugins/module_utils/cimc.py",
    )
    _load_module(
        "ansible_collections.cisco.cimc.plugins.module_utils.cimc_tasks",
        ROOT / "plugins/module_utils/cimc_tasks.py",
    )
