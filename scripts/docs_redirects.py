"""Send links to removed docs pages to the page that covers the topic now.

MkDocs runs this after each build (see `hooks` in mkdocs.yml). Links to the old pages are in
released versions of the README and the SDK, so keep an entry even when nothing here uses it.
The build warns, and a strict build fails, if a destination page or heading doesn't exist.
"""
from __future__ import annotations

import html
import json
import logging
from pathlib import Path

GITHUB = "https://github.com/aintropy-ai/kuration-sdk/blob"
# The last commit that had the old pages. Used where no new page covers the topic.
SAVED = f"{GITHUB}/ff40606f37c95e16b8daafb84a90108241097ddf/docs"

# Old page -> new page (with an optional heading), or a full link.
REDIRECTS = {
    "action-state-consistency": "gameplay/#key-presses-and-the-picture",
    "adapters": "sources/",
    "api": "functions/",
    "architecture": f"{SAVED}/architecture.md",
    "changelog": f"{GITHUB}/main/CHANGELOG.md",
    "collision": "gameplay/#wall-collisions",
    "community": "#get-help",
    "compatibility": "more/#upgrading",
    "contributing": f"{GITHUB}/main/CONTRIBUTING.md",
    "customization": "add-ons/",
    "documentation-contract": f"{SAVED}/documentation-contract.md",
    "domains": "gameplay/",
    "dsl": "options/#measure",
    "governance": f"{GITHUB}/main/GOVERNANCE.md",
    "jobs": "settings-files/",
    "operator-inventory": "functions/",
    "operators": "add-ons/",
    "output": "options/#save",
    "overview": "",
    "pipeline": "features/",
    "pixel-shift": "gameplay/#key-presses-and-the-picture",
    "quickstart": "electricity/",
    "releases": f"{GITHUB}/main/CHANGELOG.md",
    "releasing": f"{SAVED}/releasing.md",
    "roadmap": f"{GITHUB}/main/ROADMAP.md",
    "schema": "features/#say-what-the-columns-mean",
    "security": f"{GITHUB}/main/SECURITY.md",
    "selection": "options/#shortcuts",
    "slam": "gameplay/#camera-path",
    "strategies": "options/#ways-to-choose",
    "support": f"{GITHUB}/main/SUPPORT.md",
    "usage": "more/",
}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>This page has moved</title>
<meta name="robots" content="noindex">
<script>location.replace({script})</script>
<meta http-equiv="refresh" content="0; url={link}">
</head>
<body><p>This page has moved. <a href="{link}">Go to the new page</a>.</p></body>
</html>
"""

log = logging.getLogger("mkdocs.hooks.docs_redirects")


def problem(site: Path, old: str, new: str) -> str | None:
    """Say what is wrong with one redirect in a built site, or return None."""
    if (site / old / "index.html").exists():
        return f"{old}/ is a real page, so it can't also be a redirect"
    if new.startswith("https://"):
        return None
    page, _, heading = new.partition("#")
    target = site / page / "index.html"
    if not target.is_file():
        return f"{old}/ redirects to {new}, but that page doesn't exist"
    if heading and f'id="{heading}"' not in target.read_text(encoding="utf-8"):
        return f"{old}/ redirects to {new}, but that heading doesn't exist"
    return None


def on_post_build(config, **_) -> None:
    site = Path(config["site_dir"])
    # Check all of them first, so one redirect can't count as another one's destination.
    problems = {old: problem(site, old, new) for old, new in REDIRECTS.items()}
    for old, new in REDIRECTS.items():
        if problems[old]:
            log.warning(problems[old])
            continue
        link = new if new.startswith("https://") else f"../{new}"
        (site / old).mkdir(exist_ok=True)
        (site / old / "index.html").write_text(
            PAGE.format(link=html.escape(link), script=json.dumps(link)), encoding="utf-8")
