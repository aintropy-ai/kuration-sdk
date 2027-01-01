# Write your own add-ons

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), **Add-ons**, [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

If Kuration doesn't have what you need, write a small piece of Python and register it under a name. You can then use it like a built-in part. In the table, `segments` means a list of windows.

| You want | Register it with | You write |
|---|---|---|
| A set of steps you often repeat | `@register_operator(name)` | A function that takes a job and returns a job |
| A measurement | `@register_metric(name)` | A function that takes a window and returns a number |
| A score that needs all windows at once | `register_scorer(name, Class)` | `score(self, segments, ctx)`, returning one number per window |
| An AI model's result as a measurement | `register_batch_transform(name, function, inputs=("field:OT",), outputs=("score",))` | `f(batch, ctx)`, returning `{"score": one number per window}`. Use it with `.transform(name)` |
| A way to choose | `register_method(name, function)` | `f(segments, features, *, seed=0, workers=1, **options)`, returning one number per window. The highest are picked first |
| A way to drop windows | `register_filter(name, function)` | The same inputs, returning the windows to keep |
| A check over a whole dataset | `register_analyzer(name, Class, inputs=("field:OT",))` | `add_batch(batch, ctx)`, then `summary()`. Run it with `.analyze(name)`. For `kur-check`, also write `check_dataset(self, dataset, **options)`, returning `{"passed": True}` or `{"passed": False}` |
| A reader for a file format | `register_adapter(name, Class)` | A class with `ticks(path)`, as in [Walkthrough 3](counter-strike.md#2-conversion) |
| A new kind of saved file | `register_container(name, extension=, writer=, reader=)` | One function to write it and one to read it |
| Something new in the saved files | `register_encoder(name, Class)` | `timestep(record, ctx)` or `encode_batch(records, ctx)` |
| Something to do after saving | `@register_publish_hook(name)` | A function that takes the finished save |

## Examples

### A set of steps

This makes a new method called `.lively_days()`:

```python
from pathlib import Path
from kuration import input, read_text, register_operator

link = ("https://raw.githubusercontent.com/zhouhaoyi/ETDataset/"
        "main/ETT-small/ETTh1.csv")
Path("power.csv").write_text(read_text(link))

@register_operator("mine/lively-days", parameters={
    "type": "object",
    "properties": {"at_least": {"type": "number"}},
    "required": ["at_least"],
    "additionalProperties": False,
}, description="Keep days when the temperature moved")
def lively_days(pipeline, *, at_least):
    return (
        pipeline
        .window(24)
        .measure("swing", "std", of="OT")
        .filter("swing", ">=", at_least)
    )

power = input("power.csv", time="date", hz=1/3600)
lively = power.lively_days(at_least=2.0)
kept = lively.sample("top-k", n=1000, weights={"swing": 1.0}).collect().selected
print(len(kept), "days kept")
```

```text
146 days kept
```

That is the same 146 days as in [Walkthrough 1](electricity.md). `parameters=` lists the settings your add-on takes. `"additionalProperties": False` makes Kuration refuse any setting that isn't listed.

### A measurement

```python
import numpy as np
from kuration import register_metric

@register_metric("mine/hottest-hour")
def hottest_hour(window):
    return float(np.nanmax(window.numeric_field("OT")))

hot = (
    power.window(24)
    .measure("mine/hottest-hour")
    .sample("top-k", n=1, weights={"mine/hottest-hour": 1.0})
    .collect()
)
print(hot.selected[0].features)
```

```text
{'mine/hottest-hour': 46.00699996948242}
```

This finds the highest `OT` value in each day, ignoring missing values. Then it picks the day with the highest one.

### Something to do after saving

```python
from kuration import register_publish_hook

@register_publish_hook("mine/tell-me", fatal=False)
def tell_me(event):
    print("saved", event.manifest["count"], "files in", Path(event.out_dir).name)

lively.sample("top-k", n=5, weights={"swing": 1.0}).output("five_days", shard_length=24)
```

```text
saved 5 files in five_days
```

It runs after every finished `.output()`, but not after `kur-import`. `fatal=False` means that if your function fails, you get a warning. Otherwise you get an error, though the data is already saved.

To pass a note along, add `.with_metadata("mine", "note", {"why": "test"})` before saving. It arrives in `event.context` and is stored in `config.json`.

The SDK's [`05_custom_operators.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/05_custom_operators.py) has a longer example.

## Share them as a package

Tell Python where your add-ons are, in your package's `pyproject.toml`:

```toml
[project.entry-points."kuration.plugins"]
acme = "acme_kuration.operators"
```

Anyone who installs your package can then use your add-ons. Kuration loads them when it needs them. **We haven't tested building such a package.**

Run `kur-plugin-check acme_kuration.operators` first. It checks that each add-on has a name like `acme/thing`, plus `description`, `package`, `version`, and `install_hint`. It also checks that `parameters` includes `"additionalProperties": False`.

## Common problems

**`has unknown parameter(s)`.** List the setting in `parameters=`.

**`collide with existing Pipeline attribute(s)`.** Your name is already used by a built-in method, such as `report`. Choose another.

**Two add-ons have the same short name.** Use the long one: `acme/lively-days` is also `.acme__lively_days()`.

**With `workers=` above 1, you get `BrokenProcessPool`.** Register your add-on above the `if __name__ == "__main__":` line, or in its own file that you import.

**Warning: add-ons are ordinary Python code.** They can do anything your own programs can. Install only those you trust.
