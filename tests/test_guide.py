"""Check the guide in docs/.

The walkthroughs use real data that the SDK doesn't store: 2.6 MB of electricity readings, 2 MB
of activity recordings and a 128 MB game recording. Running them needs the internet, so it is off
by default. To run every example and compare its output with the page:

    KURATION_RUN_GUIDE=1 python -m pytest tests/test_guide.py
"""
from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).parents[1]
DOCS = ROOT / "docs"
EXAMPLES = ["sources", "electricity", "people", "counter-strike", "more", "options",
            "settings-files", "add-ons"]
FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.S | re.M)


def _blocks(page: str) -> list[tuple[str, str]]:
    return FENCE.findall((DOCS / f"{page}.md").read_text(encoding="utf-8"))


def _matches(expected: str, actual: str) -> bool:
    """Compare a page with real output; `...` stands for text that varies between runs."""
    pattern = re.escape(expected.strip()).replace(re.escape("..."), ".*")
    return re.fullmatch(pattern, actual.strip()) is not None


@pytest.mark.parametrize("page", EXAMPLES)
def test_examples_are_valid_python_and_every_output_is_filled_in(page):
    outputs = 0
    for language, code in _blocks(page):
        if language == "python":
            compile(code, f"docs/{page}.md", "exec")
        elif language == "text":
            assert code.strip(), f"docs/{page}.md has an empty output box"
            outputs += 1
    assert outputs


def test_commands_in_the_guide_exist():
    text = "".join(path.read_text(encoding="utf-8") for path in DOCS.glob("*.md"))
    scripts = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    for command in sorted(set(re.findall(r"\bkur-[a-z]+(?:-[a-z]+)*", text))):
        assert re.search(rf"^{command} = ", scripts, re.M), f"{command} is not a command"


def test_the_function_list_matches_the_code():
    done = subprocess.run([sys.executable, "-c", (
        "import sys; sys.path.insert(0, 'scripts'); import make_function_list as made;"
        "assert made.page() == made.PAGE.read_text(encoding='utf-8'), "
        "'run: python scripts/make_function_list.py'")],
        cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_every_page_has_the_same_index():
    done = subprocess.run([sys.executable, "-c", (
        "import sys; sys.path.insert(0, 'scripts'); import make_page_index as made;"
        "pages = {page: page.read_text(encoding='utf-8') for page in made.DOCS.glob('*.md')};"
        "assert all(made.with_index(text, page.name) == text for page, text in pages.items()), "
        "'run: python scripts/make_page_index.py'")],
        cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


@pytest.mark.skipif(not os.environ.get("KURATION_RUN_GUIDE"),
                    reason="downloads data; set KURATION_RUN_GUIDE=1 to run")
@pytest.mark.parametrize("page", EXAMPLES)
def test_examples_print_what_the_pages_show(page, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", str(Path(sys.executable).parent), prepend=os.pathsep)
    namespace: dict = {"__name__": "__main__"}  # as when you run a script
    printed = ""
    for language, code in _blocks(page):
        if language == "python":
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                exec(compile(code, f"docs/{page}.md", "exec"), namespace)
            printed = buffer.getvalue()
        elif language == "bash" and code.startswith("kur-"):
            assert shutil.which(code.split()[0]), f"{code.split()[0]} is not installed"
            done = subprocess.run(code, shell=True, capture_output=True, text=True,
                                  encoding="utf-8", timeout=60)
            assert done.returncode == 0, done.stderr
            printed = done.stdout
        elif language == "text":
            assert _matches(code, printed), (
                f"docs/{page}.md shows:\n{code}\nbut the example printed:\n{printed}")
