"""Run every example in the guide, in reading order, and compare its output with the page.

The guide reads four flights from Hugging Face. The test reads saved copies of the same files, so
it needs no network.
"""
from __future__ import annotations

import contextlib
import io
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).parents[1]
PAGES = ["index", "sources", "conversion", "measured-criteria", "rejected-footage",
         "final-outputs"]
FLIGHTS = ROOT / "tests" / "data" / "drone_flights"
FLIGHTS_ONLINE = re.compile(r"hf://datasets/riotu-lab/Synthetic-UAV-Flight-Trajectories@\w+/")
FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.S | re.M)


def _run_command(command: str) -> str:
    name, *arguments = command.split()
    executable = shutil.which(name, path=str(Path(sys.executable).parent)) or shutil.which(name)
    assert executable, f"{name} is not installed"
    done = subprocess.run([executable, *arguments], capture_output=True, text=True,
                          encoding="utf-8", timeout=60)
    assert done.returncode == 0, done.stderr
    return done.stdout


def _matches(expected: str, actual: str) -> bool:
    """Compare line by line; `...` in the page stands for text that varies between runs."""
    pattern = re.escape(expected.strip()).replace(re.escape("..."), ".*")
    return re.fullmatch(pattern, actual.strip()) is not None


def test_guide_examples_print_what_the_pages_show(tmp_path, monkeypatch):
    pytest.importorskip("h5py")
    pytest.importorskip("pyarrow")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    namespace: dict = {}
    compared = 0
    for page in PAGES:
        blocks = FENCE.findall((ROOT / "docs" / f"{page}.md").read_text(encoding="utf-8"))
        printed = ""
        for language, code in blocks:
            if language == "python":
                code = FLIGHTS_ONLINE.sub(FLIGHTS.as_posix() + "/", code)
                buffer = io.StringIO()
                with contextlib.redirect_stdout(buffer):
                    exec(compile(code, f"docs/{page}.md", "exec"), namespace)
                printed = buffer.getvalue()
            elif language == "bash" and code.startswith("kur-"):
                printed = _run_command(code)
            elif language == "text":
                assert _matches(code, printed), (
                    f"docs/{page}.md shows:\n{code}\nbut the example printed:\n{printed}")
                compared += 1
    assert compared == 12
