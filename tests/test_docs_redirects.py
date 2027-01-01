"""Links to docs pages that were removed must keep working."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
SPEC = importlib.util.spec_from_file_location(
    "docs_redirects", ROOT / "scripts" / "docs_redirects.py")
docs_redirects = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(docs_redirects)


def _site(tmp_path, pages):
    for page, text in pages.items():
        (tmp_path / page).mkdir(parents=True, exist_ok=True)
        (tmp_path / page / "index.html").write_text(text, encoding="utf-8")
    return tmp_path


def test_every_redirect_leads_to_a_page_in_the_docs():
    for old, new in docs_redirects.REDIRECTS.items():
        assert not (ROOT / "docs" / f"{old}.md").exists(), f"{old} is a page again"
        if not new.startswith("https://"):
            page = new.partition("#")[0].strip("/") or "index"
            assert (ROOT / "docs" / f"{page}.md").is_file(), f"{old} leads to a missing page"


def test_the_docs_build_runs_the_redirects():
    assert "scripts/docs_redirects.py" in (ROOT / "mkdocs.yml").read_text(encoding="utf-8")


def test_a_redirect_page_is_written(tmp_path, monkeypatch):
    site = _site(tmp_path, {"new": '<h2 id="part">Part</h2>'})
    monkeypatch.setattr(docs_redirects, "REDIRECTS", {"old": "new/#part"})
    docs_redirects.on_post_build({"site_dir": str(site)})
    assert 'url=../new/#part"' in (site / "old" / "index.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("new, words", [
    ("gone/", "page doesn't exist"), ("new/#gone", "heading doesn't exist")])
def test_a_bad_destination_is_reported(tmp_path, monkeypatch, caplog, new, words):
    site = _site(tmp_path, {"new": '<h2 id="part">Part</h2>'})
    monkeypatch.setattr(docs_redirects, "REDIRECTS", {"old": new})
    docs_redirects.on_post_build({"site_dir": str(site)})
    assert words in caplog.text
    assert not (site / "old").exists()


def test_a_real_page_is_never_replaced(tmp_path, monkeypatch, caplog):
    site = _site(tmp_path, {"new": "", "old": "real page"})
    monkeypatch.setattr(docs_redirects, "REDIRECTS", {"old": "new/"})
    docs_redirects.on_post_build({"site_dir": str(site)})
    assert "real page" in caplog.text
    assert (site / "old" / "index.html").read_text(encoding="utf-8") == "real page"
