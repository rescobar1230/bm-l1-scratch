"""Shared fixtures for the tally test suite."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Protocol

import pytest

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
TALLY_SCRIPT = Path(sys.executable).with_name("tally")


class RunCli(Protocol):
    """Run the tally console script and capture its text output."""

    def __call__(
        self, args: list[str], *, input_text: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        """Run the script with arguments and optional standard input."""
        ...


def tally_environment(**extra: str) -> dict[str, str]:
    """Return the subprocess environment: the current one with ``LC_ALL=C.UTF-8`` and ``extra``."""
    environment = dict(os.environ)
    environment["LC_ALL"] = "C.UTF-8"
    environment.update(extra)
    return environment


def run_tally(
    args: list[str], *, input_text: str | None = None
) -> subprocess.CompletedProcess[str]:
    """Run the installed tally console script from the fixtures directory."""
    environment = tally_environment()
    return subprocess.run(
        [str(TALLY_SCRIPT), *args],
        input=input_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=FIXTURES_DIR,
        env=environment,
        check=False,
    )


@pytest.fixture(name="run_cli")
def fixture_run_cli() -> RunCli:
    """Return the console-script runner."""
    return run_tally
