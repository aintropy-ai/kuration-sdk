"""Put the same index at the top of every docs page. Change it here, then run:

    python scripts/make_page_index.py
"""
from __future__ import annotations

import re
from pathlib import Path

DOCS = Path(__file__).parents[1] / "docs"
START = "**Index of this guide.** Each link opens another page. This page is in bold:"
BOX = '<div class="page-index" markdown>'
INDEX = f"""{BOX}

{START}

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>
"""


def with_index(text: str, page: str) -> str:
    """Return the page with the current index under its title, replacing any older one.

    The page's own name is bold instead of a link, so you can see where you are.
    """
    title, rest = text.split("\n", 1)
    rest = re.sub(rf"\A\n*{re.escape(BOX)}.*?^</div>\n", "", rest, flags=re.S | re.M)
    index = re.sub(rf"\[([^]]+)\]\({re.escape(page)}\)", r"**\1**", INDEX)
    return f"{title}\n\n{index}\n{rest.lstrip()}"


if __name__ == "__main__":
    for page in sorted(DOCS.glob("*.md")):
        page.write_text(with_index(page.read_text(encoding="utf-8"), page.name), encoding="utf-8")
