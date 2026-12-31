"""Write docs/functions.md from the code, so the list can't fall out of date.

    python scripts/make_function_list.py
"""
from __future__ import annotations

import inspect
from pathlib import Path

import kuration
import kuration.gameplay  # noqa: F401  registers the gameplay methods
from kuration import list_components
from kuration.core.pipeline import Pipeline

PAGE = Path(__file__).parents[1] / "docs" / "functions.md"
EVERYDAY = [
    "input", "read_text", "import_dataset", "iter_shards", "inspect_dataset", "compare_datasets",
    "record_stream", "SchemaSpec", "Tick", "CuratedDatasetAdapter", "HuggingFaceAdapter",
    "OutputSpec", "list_components", "register_operator", "register_metric", "register_scorer",
    "register_batch_transform", "register_method", "register_filter", "register_analyzer",
    "register_adapter", "register_container", "register_encoder", "register_publish_hook",
]

# Everyday functions that have no description in the code.
MISSING = {
    ".as_angular()": "Mark a column as an angle in degrees.",
    ".as_bitmask()": "Mark a column as several on/off buttons in one number.",
    ".as_position()": "Join columns into one position.",
    ".at_rate()": "Set how many rows there are per second.",
    "SchemaSpec": "The columns of a dataset and what each one means.",
    "Tick": "One moment of a recording. Your own reader produces these.",
    "HuggingFaceAdapter": "Read a Hugging Face dataset by name.",
    "OutputSpec": "Exactly what to save, and how.",
}


def first_line(thing) -> str:
    # A class without its own docstring would otherwise show the one from its parent.
    text = thing.__dict__.get("__doc__") if inspect.isclass(thing) else thing.__doc__
    line = (text or "").strip().split("\n\n")[0].replace("\n", " ")
    if inspect.isclass(thing) and line.startswith(f"{thing.__name__}("):
        return ""  # dataclasses get their signature as a docstring
    for old, new in [("::", ":"), ("|", "\\|"), ("``", "`"), (":class:", ""), (":func:", ""),
                     (":meth:", ""), (":mod:", "")]:
        line = line.replace(old, new)
    line = " ".join(line.split())
    return line if len(line) <= 160 else line[:157].rsplit(" ", 1)[0] + " ..."


def settings(thing) -> str:
    try:
        names = [
            {"VAR_POSITIONAL": "*", "VAR_KEYWORD": "**"}.get(p.kind.name, "") + name
            for name, p in inspect.signature(thing).parameters.items() if name != "self"
        ]
    except (TypeError, ValueError):
        return ""
    return ", ".join(names)


def table(rows) -> str:
    lines = ["| Name | Settings | What the code says about it |", "|---|---|---|"]
    for name, takes, words in rows:
        lines.append(f"| `{name}` | {f'`{takes}`' if takes else ''} | {words or MISSING.get(name, '')} |")
    return "\n".join(lines)


def page() -> str:
    methods = [(f".{name}()", settings(value), first_line(value))
               for name, value in sorted(vars(Pipeline).items())
               if not name.startswith("_") and inspect.isfunction(value)]
    added = [("." + item["name"].rsplit("/", 1)[-1].replace("-", "_") + "()",
              ", ".join(item["parameters"].get("properties", {})),
              item["description"].replace("|", "\\|"))
             for item in list_components("operator")]
    public = {name: getattr(kuration, name) for name in kuration.__all__ if name != "__version__"}
    row = lambda name: (name, settings(public[name]) if callable(public[name]) else "",  # noqa: E731
                        first_line(public[name]) if callable(public[name]) else "")
    others = sorted((name for name in public if name not in EVERYDAY), key=str.lower)
    return f"""# Function list

Every function in the code, with its settings. The descriptions come straight from the code, so some are technical, and some are missing.

This page is made by `scripts/make_function_list.py`. For plain explanations, see [Features](features.md) and [Options](options.md).

## Steps of a job

These follow `input()`, joined by dots.

{table(methods)}

## Steps from add-ons

These work the same way. They come with Kuration but are built as add-ons.

{table(sorted(added))}

## Everyday functions

Import these with `from kuration import ...`.

{table(map(row, EVERYDAY))}

## Advanced

Most people never need these. They are for building tools on top of Kuration.

{table(map(row, others))}
"""


if __name__ == "__main__":
    PAGE.write_text(page())
