"""Shared test helpers for workspace-local test data."""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory


_WORKSPACE_ROOT = Path(__file__).resolve().parents[1]
_TEST_TEMP_ROOT = _WORKSPACE_ROOT / ".tmp" / "tests"


def temporary_directory() -> TemporaryDirectory[str]:
    _TEST_TEMP_ROOT.mkdir(parents=True, exist_ok=True)
    return TemporaryDirectory(dir=_TEST_TEMP_ROOT)
