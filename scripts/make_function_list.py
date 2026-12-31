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

from make_page_index import with_index

PAGE = Path(__file__).parents[1] / "docs" / "functions.md"
EVERYDAY = [
    "input", "read_text", "import_dataset", "iter_shards", "inspect_dataset", "compare_datasets",
    "record_stream", "SchemaSpec", "Tick", "CuratedDatasetAdapter", "HuggingFaceAdapter",
    "OutputSpec", "list_components", "register_operator", "register_metric", "register_scorer",
    "register_batch_transform", "register_method", "register_filter", "register_analyzer",
    "register_adapter", "register_container", "register_encoder", "register_publish_hook",
]

# Plain descriptions for names that have none in the code.
MISSING = {
    ".as_angular()": "Mark a column as an angle in degrees.",
    ".as_bitmask()": "Mark a column as several on/off buttons in one number.",
    ".as_position()": "Join columns into one position.",
    ".at_rate()": "Set how many rows there are per second.",
    "SchemaSpec": "The columns of a dataset and what each one means.",
    "Tick": "One moment of a recording. Your own reader produces these.",
    "HuggingFaceAdapter": "Read a Hugging Face dataset by name.",
    "OutputSpec": "Exactly what to save, and how.",
    "CurateResult": (
        "What `.collect()` gives you: the windows it chose, all the windows it measured, and "
        "any recordings it skipped."),
    "DatasetReport": (
        "What `.report()` gives you: a summary of each measurement, with nothing chosen."),
    "DatasetWriteResult": "What `.output()` gives you: what was saved and how much.",
    "ExperimentResult": "What `.experiment()` gives you: how each way of choosing compares.",
    "ExecutionPlan": "What `.explain()` gives you: what the job will do, with warnings.",
    "ValidationResult": "The result of checking a settings file.",
    "Segment": (
        "One window: which recording it came from, where it starts and ends, its measurements "
        "and its labels."),
    "FieldSpec": (
        "One column in a schema: its name, whether it holds a number, several numbers or "
        "text, and any special meaning, such as a position."),
    "Modality": "One thing to save: its name, number type, shape and where it comes from.",
    "Strategy": (
        "The full set of choices for a job: what to measure, what limits to apply and how to "
        "choose."),
    "Arm": "One of the ways of choosing in a comparison: a name and its strategy.",
    "Track": (
        "The readings for one person or object, in time order. It covers a whole recording, "
        "or only the part being saved."),
    "WindowBuffer": (
        "The data inside one window. This is what your own measurement function receives."),
    "FrameRef": (
        "Points to one video frame: which file, which frame and what time. It doesn't hold "
        "the picture itself."),
    "VideoMetadata": "Facts about a video, such as its width, height, length and frame rate.",
    "MediaProvider": "What a video reader must be able to do. For replacing the built-in one.",
    "JsonlAdapter": "Reads JSON Lines files.",
    "ParquetDatasetAdapter": "Reads a folder of Parquet files.",
    "InputAdapter": (
        "What a file reader must have: a schema, and a `ticks()` function that hands over one "
        "moment at a time."),
    "SegmentScorer": "What an add-on must have to score all the windows at once.",
    "BatchTransform": (
        "What an add-on must have to measure many windows together, such as with an AI model."),
    "OutputEncoder": "What an add-on must have to make new values for the saved files.",
    "ComponentDescriptor": (
        "The details of one built-in part or add-on, such as its name, description, settings "
        "and version."),
    "default_registry": "The list where Kuration keeps its built-in parts and your add-ons.",
    "ProgressCallback": (
        "A function of yours that Kuration calls with progress updates, or `None` for no "
        "updates."),
    "ProgressSpec": (
        "What you can give as `progress=`: your own function, a display style such as "
        "`\"auto\"`, or `True` or `False`."),
    "ExecutionBackend": (
        "What a tool for running work must be able to do. The built-in choices are this "
        "computer and Ray."),
    "ResourceSpec": (
        "How many processors, how many graphics cards and how much memory to ask Ray for, for "
        "each piece of work. It has no effect when the work runs on this computer without Ray."),
    "PhysicalOperator": "One step in the detailed plan of how a job will run.",
    "PhysicalStage": "A group of steps in that plan that run together.",
    "FeatureStageResult": (
        "What the measuring step reports when it saves its results to disk piece by piece, "
        "instead of holding them all in memory."),
    "CheckpointIdentity": (
        "A fingerprint of a job. Kuration uses it to make sure it only continues the same "
        "job."),
    "PartitionCommit": (
        "A record that one piece of saved progress was finished, with a checksum to detect "
        "damage."),
    "IDENTITY_COLUMNS": (
        "The names of the columns that say which window a row describes, such as its "
        "recording, start and end."),
    "ARTIFACT_FORMAT_VERSION": "The version number of the saved-dataset format.",
    "JOB_SCHEMA_VERSION": "The version number of the settings-file format.",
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


SIMPLE = (bool, int, float, str, type(None))  # defaults short enough to show


def settings(thing) -> str:
    try:
        names = [
            {"VAR_POSITIONAL": "*", "VAR_KEYWORD": "**"}.get(p.kind.name, "") + name
            + ("" if p.default is p.empty else f"={p.default!r}" if isinstance(p.default, SIMPLE)
               else "=...")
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
    # Some names stand for a type of value. Python versions disagree on what settings those have.
    takes = lambda thing: inspect.isclass(thing) or inspect.isroutine(thing)  # noqa: E731
    row = lambda name: (name, settings(public[name]) if takes(public[name]) else "",  # noqa: E731
                        first_line(public[name]) if callable(public[name]) else "")
    others = sorted((name for name in public if name not in EVERYDAY), key=str.lower)
    return with_index(f"""# Function list

Most people don't need this page. It lists every function in the code, with its settings. A setting with `=` is optional, and shows what is used if you leave it out. `=...` means that value is too long to show. Most descriptions come straight from the code, so some are technical.

This page is made by `scripts/make_function_list.py`. For plain explanations, see [Features](features.md) and [Options](options.md).

## Steps of a job

These follow `input()`, joined by dots.

{table(methods)}

## Steps from add-ons

These work the same way. They come with Kuration but are built as add-ons. This table doesn't say which settings are optional.

{table(sorted(added))}

## Everyday functions

Import these with `from kuration import ...`.

{table(map(row, EVERYDAY))}

## Advanced

Most people never need these. They are for building tools on top of Kuration. Many aren't functions you call: they are what Kuration hands back to you, or outlines for writing your own parts.

{table(map(row, others))}
""", PAGE.name)


if __name__ == "__main__":
    PAGE.write_text(page())
