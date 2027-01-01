# Options

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: **Options**, [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

Every setting for measuring, choosing, checking and saving. To learn how the steps fit together, start with [Walkthrough 1](electricity.md).

The examples on this page use the same table:

```python
from pathlib import Path
from kuration import input, read_text

link = ("https://raw.githubusercontent.com/zhouhaoyi/ETDataset/"
        "main/ETT-small/ETTh1.csv")
Path("power.csv").write_text(read_text(link))

days = (
    input("power.csv", time="date", hz=1/3600)
    .window(24)
    .measure("load", "mean", of="HUFL")
    .measure("swing", "std", of="OT")
)
```

Each step gives you a **new** job and leaves the old one unchanged. `days.filter(...)` on its own line does nothing. Save the result: `days = days.filter(...)`.

## Windows

`.window(size, stride=None, unit="steps")`

| Setting | Meaning |
|---|---|
| `size` | How long each window is |
| `stride` | How far to move before starting the next window. Normally the same as `size`, so windows don't overlap |
| `unit` | `"steps"` counts rows. `"seconds"` needs a sample rate |

## Measure

`.measure(name, reduce, of=column, map=None, filter=None, scope="pooled")`

| Setting | Meaning |
|---|---|
| `reduce` | How to turn the window into one number. See the next table |
| `of` | Which column. For one part of a position, name the `entity=` column, the position and the part: `"player.position.x"`. With no `entity=` column, start with `entity` |
| `map` | What to do to each value first. `"delta"` is the change from the row before, and can be negative. `"angle_delta"` is how far an angle turned since the row before, going the short way around. It is never negative, so left and right turns don't cancel out. `"speed"` is how fast a position moves. `"abs"` removes minus signs. `"bit:NAME"` is whether one button is pressed. Name the buttons first with `.as_bitmask()`, using 1, 2, 4, 8 and so on |
| `filter` | Measure only some rows. For numbers, use `>`, `>=`, `<`, `<=` or `==`, such as `"HUFL>10"`. For text, use `"activity==walking"`. For a button, use `"buttons:bit:forward"` |
| `scope` | `"pooled"` mixes all people or objects together. `"per_entity_mean"` measures each one, then takes the average |

`.measure("load")` is short for the average of the column `load`.

| `reduce` | Meaning |
|---|---|
| `"mean"`, `"min"`, `"max"`, `"sum"` | Average, lowest, highest, total |
| `"std"`, `"var"` | How much the values vary |
| `"p0"` to `"p100"` | Percentiles. `"p95"` is the value that 95% of the window is at or below |
| `"rate"` | The share of values that aren't zero |
| `"jerk"` | The average size of the change from one value to the next. For an angle, use `map="angle_delta"` instead, because `"jerk"` counts 359° to 1° as a jump of 358° |
| `"count"` | How many values aren't missing |
| `"nunique"` | How many different values. Text columns only |
| `"entropy"` | How mixed the values are. 0 means all the same |
| `"dispersion"`, `"min_pair_dist"`, `"hull_area"` | For the positions of several people or objects: how spread out they are, how close the nearest two are, and how large an area they cover |

Text columns work only with `"count"`, `"nunique"` and `"entropy"`.

**Ignore impossible jumps.** Write `.as_position("position", dims=["x", "y"], max_rate=400)`, or add `"max_rate": 400` to a position in your own schema (the description of your columns). `map="speed"` then ignores any step faster than that.

**Surprising results.** `.action_residual(obs="position", action="action")` gives each window a score for how unusual the outcome of an action was, compared with similar moments elsewhere. It needs `kuration-sdk[methods]`.

### Your own function

`.measure("name", function)` calls your function with one window. These are the parts you can use:

| Part | What you get |
|---|---|
| `window.numeric_field("OT")` | The numbers, as rows × people or objects. Missing readings are `NaN` ("not a number") |
| `window.categorical_field("activity")` | Text, as a list of codes and the names they stand for. Missing is -1 |
| `window.valid` | Which readings exist |
| `window.T` | The number of rows |

Return one ordinary number. If a window has nothing to measure, return `0.0`, because `NaN` makes Kuration skip the whole recording.

## Ways to choose

`.sample(method, n=... or hours=..., ...)`. Give either a number of windows or a number of hours, not both.

| Method | What it picks | What it needs |
|---|---|---|
| `"top-k"` | The highest scores | `weights={"swing": 1.0}` |
| `"weighted"` | Random windows, favoring high scores | `weights=` |
| `"equal"` or `"uniform-bins"` | The same number from each group, at random. **It ignores `weights=`** | `.bin()` first |
| `"target-distribution"` | Groups in equal shares, or in proportion to a measurement | `.bin()` first, then `target="flat"` or `target={"metric": "swing"}` |
| `"rare"` | Windows unlike most others | `feature_space=` |
| `"typical"` | Windows most like the others | `feature_space=` |
| `"cluster-balanced"` | An even number from each set of similar windows | `feature_space=` |
| `"k-center"` | Windows as different from each other as possible | `feature_space=` |
| `"facility-location"` | A small set that represents everything | `feature_space=` |
| `"dsir"` | A random mix, balanced across several measurements at once | `feature_space=` |
| `"filter"` | Everything that passes your limits | `.filter()` first. `n=` is still required, but ignored |

`feature_space` lists the measurements to compare windows by:

```python
varied = days.sample("k-center", n=10, feature_space=["load", "swing"]).collect()
print(len(varied.selected), "days picked")
```

```text
10 days picked
```

`"rare"`, `"typical"`, `"cluster-balanced"`, `"k-center"` and `"facility-location"` need `kuration-sdk[methods]`.

If you leave out the method, Kuration uses `"equal"` when there is a `.bin()`, and `"top-k"` when there are `weights`.

### Extra settings

| Setting | Works with | Meaning | Normally |
|---|---|---|---|
| `normalize` | `weights=` | How to put measurements on the same scale: `"quantile"` uses the rank, `"minmax"` runs from 0 for the lowest to 1 for the highest, and `"zscore"` is how far a value is from the average | `"quantile"` |
| `feature_normalize` | `feature_space=` | The same, for comparing windows: `"zscore"`, `"quantile"` or `"none"` | `"zscore"`, or `"quantile"` for `"dsir"` |
| `clusters` | `"cluster-balanced"`, `"k-center"`, `"facility-location"` | How many sets of similar windows to make | 2048, or fewer if there aren't that many windows |
| `knn_k` | `"rare"`, `"typical"` | How many neighbors to compare each window with | 10 |
| `rare_sample` | `"rare"`, `"typical"` | The most windows to compare against | 20,000 |
| `target` | `"dsir"` | `{"metric": "swing"}` favors windows with more of that measurement. `{"anchor_metric": "swing", "anchor_quantile": 0.75}` picks windows like the top 25% | An even mix |
| `dsir_bins` | `"dsir"` | How many levels to split each measurement into | 8 |
| `group_cap` | Any method, after `.group()` | How far one group may go above an equal share. `1.0` means no more than an equal share, and `1.5` means up to half as much again. Without `.group()` it doesn't limit anyone. **Use it with `hours=`, not `n=`.** See [Share the picks between groups](#share-the-picks-between-groups) | No limit |
| `test_hours` | `hours=` | How many hours to set aside for testing | 0 |

## Remove near-copies and oddities

Both need `kuration-sdk[methods]`.

| Step | Setting | Meaning | Normally |
|---|---|---|---|
| `.filter("dedup")` | `threshold` | Drops a window this similar to one already kept, from -1 to 1. A lower number drops more | 0.98 |
| `.filter("anomaly")` | `contamination` | The share to drop, up to 0.5. **It always drops about this share, even if nothing is odd** | 0.02 |

Both also take `feature_space=[...]` and `normalize=`. With `per_group=True`, windows are compared only within their own `.group()`.

## Shortcuts

| Shortcut | What it does | Settings |
|---|---|---|
| `.balanced_selector()` | Measures one column, then picks evenly from low to high | `feature="motion"`, `of="z"`, `kind="std"`, `bins=8`, `count=100` |
| `.rare_event_coverage()` | Picks at random, favoring windows where the event happens more | `of="alarm"`, `feature="event_rate"`, `count=100`, `weight=1.0` |
| `.diverse_subset()` | Sorts windows into sets of similar ones, then picks evenly from the sets | `features=[...]`, `count=100`, `n_clusters=32`, `dedup_threshold=None` |

`.rare_event_coverage()` needs a column of numbers. If your alarm column says `True` and `False`, load it with `input(..., kinds={"alarm": "scalar"})`.

## Rules for the result

Set rules with `.expect()`. They are checked by `.preview()` and `.review()`, which stop with an error if a rule is broken. **`.output()` doesn't check them.**

| Rule | Meaning | Where it works |
|---|---|---|
| `min_sources=20` | At least this many recordings | Everywhere |
| `max_skipped_sources=0` | At most this many recordings that couldn't be read | `.review()`, `kur-check` |
| `max_missing={"OT": 0.01}` | The largest share of missing values, from 0 to 1. It doesn't count `nan` cells | `.preview()` |
| `require_modalities=["OT"]` | Columns that must exist | `.preview()`, `kur-check` |
| `min_tag_coverage={"activity:falling": 5}` | At least this many windows with a label | `.review()` with `n=` |
| `max_group_fraction=0.25` | The largest share from one group | `.review()` with `n=` and `.group()` |
| `min_budget_utilization=0.98` | The share of the hours you asked for that you must get | `.review()` with `hours=`, `kur-check` |
| `max_budget_underfill_seconds=60` | How many seconds short you may be | `.review()` with `hours=`, `kur-check` |
| `min_shards=100` | At least this many files | `kur-check` |
| `require_verified=True` | Every file was opened and checked | `kur-check --verify` |

**A rule used in the wrong place counts as broken.** It isn't skipped.

**With `hours=`, reviewing also saves.** Give it a folder: `.review(path="training_data")`. It saves the dataset there and then checks it.

`.check()` gives you the result instead of an error:

```python
print(days.check(min_sources=5).render())
```

```text
quality gates: FAIL
FAIL min_sources: source count is 1; minimum is 5
```

It fails because `days` has only one recording.

`.check()` looks at a small sample of the input, not at the windows you chose.

For a saved dataset, put the same names in a file such as `rules.json` and run `kur-check training_data --policy rules.json`.

## Save

`.output(folder, ...)`

| Setting | Meaning | Normally |
|---|---|---|
| `shard_length` | Rows per file | 64 |
| `container` | `"npz"`, `"json"`, `"parquet"` or `"hdf5"` | `"npz"`, or from the folder's ending, such as `data.parquet` |
| `include`, `exclude` | Which columns to save, or leave out | All number columns |
| `short_policy` | What to do with a file that isn't full: `"keep"`, `"pad"` or `"drop"` | `"keep"` |
| `preset` | Ready-made settings: `"numpy-timeseries"`, `"pytorch-sequences"` (pads short files) or `"tabular"` (Parquet) | None |
| `categorical` | With a preset, what to do with text columns: `"omit"`, `"integer-vocab"`, `"encoder"` or `"error"`. The middle two need more settings, so [`spec=`](people.md#save-the-labels-too) is simpler for saving labels | You must choose |
| `modalities` | Exactly what to save. Anything you don't list is left out. See below | Every number column |
| `spec` | All of these as one dictionary. Needed for [saving labels as numbers](people.md#save-the-labels-too) | None |
| `span_seconds`, `span_steps` | With `hours=`, save stretches of this length instead of whole recordings | Whole recordings |
| `dry_run` | Plan the job without writing anything | `False` |
| `force` | Replace what is already in the folder | `False` |

Each entry in `modalities=` has a number type, a shape and a `source`:

| `source` | Saves |
|---|---|
| `"field:OT"` | A column |
| `"media:frame"` | Video frames. They are never saved unless you list them |
| `"segment:swing"` | One of your measurements |
| `"vocab:activity"` | A text column as numbers. Works with `spec=` |
| `"encoder:NAME"` | Something your own [add-on](add-ons.md) makes |

You can save straight to cloud storage with `s3://`, `gs://` or `az://`. **We haven't tested this.** If a job crashes, it can leave a file called `.kuration-writer.lock` that blocks the next one. Delete it only when nothing is still saving.

**With `hours=`, windows that break a limit are never used to fill the time.** You get fewer hours instead. `saved["results"]["budget"]` shows what you asked for and what you got.

## Read saved data

`iter_shards(folder, split=None, modalities=None, trim=True, with_meta=False, verify=True)`

| Setting | Meaning |
|---|---|
| `split` | `"train"` or `"test"` |
| `modalities` | Load only these columns |
| `trim` | Remove the filler that `short_policy="pad"` added |
| `with_meta` | Also give the details of where each file came from |
| `verify` | Check each file for damage as it is read |

`ShardDataset` takes the same settings except `with_meta`. It adds `transform=function`, which runs on every item, and `include_meta=True`.

You can move or copy a saved folder and it will still load.

**Start again from a saved dataset.** `CuratedDatasetAdapter` reads one saved folder or several, and lets you choose from them again:

```python
from kuration import CuratedDatasetAdapter

days.sample("top-k", n=20, weights={"swing": 1.0}).output("wild", shard_length=24)
days.sample("top-k", n=20, weights={"swing": -1.0}).output("calm", shard_length=24)

both = CuratedDatasetAdapter(["wild", "calm"])
again = input(adapter=both, schema=both.schema, sources=both.sources())
print(len(again.sources), "saved days to choose from")
```

```text
40 saved days to choose from
```

A negative weight picks the lowest values, so `calm` holds the 20 days with the smallest `swing`.

`inspect_dataset(folder)` and `compare_datasets(a, b)` do the same as `kur-inspect` and `kur-diff`, from Python.

## Charts and examples

```python
summary = days.sample("top-k", n=20, weights={"swing": 1.0}).stats()
summary.save("summary.html")

examples = summary.examples(metric="swing", compare="selected-vs-rejected", n=1)
for kind, found in examples["groups"].items():
    print(kind, found[0]["time_range"][0], round(found[0]["features"]["swing"], 1))
```

```text
selected 2016-12-05 00:00:00 5.6
rejected 2017-04-24 00:00:00 3.1
```

Each line shows the group, the window's start time, and its rounded `swing` value.

- `.examples()` shows real windows from both sides. `compare=` can also be `"strongest-vs-weakest"`.
- `.plot(metric="swing")` draws a chart. It needs `kuration-sdk[stats]`.
- `.available()` lists what works for your data.

## What you get back

| You call | You get |
|---|---|
| `.collect()` | `.selected`, the windows it chose. `.all_segments`, every window it measured. `.errors`, the recordings it skipped. It works only with `n=`, not `hours=` |
| One window | `.source_id`, the recording. `.start_idx` and `.end_idx`, its first row and the row after its last. `.time_range`, its start and end time. `.features`, its measurements by name. `.tags`, its labels |
| `.report()` | A dictionary. `["metrics"]["swing"]` holds `mean`, `min`, `max` and more |
| `.output()` | A dictionary. `["results"]` holds the counts, such as `shards` and `sources_skipped` |
| `.output()` with `hours=` | The same, but `["results"]` also holds a very long `budget` entry. Print only what you need, such as `["results"]["shards"]` |
| `iter_shards()` | One saved file at a time, as a dictionary of NumPy arrays. With `with_meta=True`, the array dictionary and a dictionary of details. For a file, `source_id` is the file name with a short code added |

## Share the picks between groups

To keep the best windows but stop one machine or person from taking them all, use `.group()`, `group_cap=1.0` and `hours=`. This made-up example has three machines, and one moves far more than the others:

```python
import math
from kuration import iter_shards

machines = {
    name: [{"time": t, "movement": size * math.sin(t) * (1 + t / 600)}
           for t in range(600)]
    for name, size in {"drill": 1, "press": 5, "saw": 2}.items()}

fair = (
    input(machines, hz=1)
    .window(60)
    .measure("change", "std", of="movement")
    .group(lambda name: name)
    .sample("top-k", hours=6 * 60 / 3600, weights={"change": 1.0}, group_cap=1.0)
)
fair.output("fair", shard_length=60, span_steps=60)

counts = {}
for data, info in iter_shards("fair", with_meta=True):
    counts[info["source_id"]] = counts.get(info["source_id"], 0) + 1
print(counts)
```

```text
{'drill': 2, 'press': 2, 'saw': 2}
```

- `.group()` takes a function. It gets the recording's name and returns the group it belongs to. Here each machine is its own group.
- `hours=6 * 60 / 3600` asks for six windows of 60 seconds.
- `span_steps=60` saves single windows. Don't leave it out here. Without it, Kuration can only take whole recordings, and each one is longer than a machine's share, so you get an error and nothing is saved.
- Ask for a number that divides evenly between the groups. Seven windows can't be shared equally between three machines.

To keep one machine for testing, take its share out of `hours=`, put it in `test_hours=`, and add `.split()`:

```python
tested = (
    input(machines, hz=1)
    .window(60)
    .measure("change", "std", of="movement")
    .group(lambda name: name)
    .sample("top-k", hours=4 * 60 / 3600, test_hours=2 * 60 / 3600,
            weights={"change": 1.0}, group_cap=1.0)
    .split()
)
tested.output("tested", shard_length=60, span_steps=60)

counts = {"train": {}, "test": {}}
for data, info in iter_shards("tested", with_meta=True):
    group = counts[info["split"]]
    group[info["source_id"]] = group.get(info["source_id"], 0) + 1
print(counts)
```

```text
{'train': {'press': 2, 'saw': 2}, 'test': {'drill': 2}}
```

**Don't use `group_cap` with `n=` and `"top-k"`.** It has a fault: it drops the highest scores in the group that is over the limit, and it doesn't replace them. You get fewer windows than you asked for, and not the best ones. If one group took every pick, it does nothing at all.

## Settings for the whole run

`.options(...)`

| Setting | Meaning | Normally |
|---|---|---|
| `seed` | The same number gives the same random picks | 0 |
| `workers` | How many recordings to work on at once | 1 |
| `executor` | `"local"` for this computer, `"ray"` for many | `"local"` |
| `on_error` | `"skip"` a broken recording, or `"raise"` an error | `"skip"` |
| `mode` | `"strict"` stops at the first problem, and refuses to leave out text columns silently | `"explore"` |
| `streaming` | Read recordings a little at a time | `False` |
| `resume` | Continue a stopped job that uses `hours=` | `False` |
| `progress` | `"auto"` shows progress | Off |
| `memory_budget` | The most memory to use, in bytes. Needs `kuration-sdk[scale]` | No limit |
| `batch_size` | How many windows to handle at once | 1024 |
| `max_in_flight` | How many batches may wait their turn | 2 |
| `checkpoint_dir`, `spill_dir` | Where to keep progress and temporary files | Chosen for you |
