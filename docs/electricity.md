# Walkthrough 1: Electricity

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: **1. Electricity** (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

A power transformer heats up and cools down every day. A model that predicts its temperature learns little from days when nothing changes.

**Goal:** keep the days when the temperature really moved, with an even mix of low-load and high-load days. Load is how hard the transformer is working.

This is the simplest walkthrough: one table, one row per hour. The code runs from top to bottom.

```bash
pip install "kuration-sdk[cloud,parquet,array]" aiohttp
```

The names in brackets are optional parts. `cloud` reads web links, `parquet` reads Parquet files, and `array` reads HDF5 files. Web links also need `aiohttp`.

## 1. Sources

### What happens

You give `input()` the location of your data. Kuration then:

1. **Finds the files.** You can pass one file, a list, or a pattern such as `clips/*.csv`.
2. **Picks a reader** from the file ending, such as `.csv` or `.mp4`.
3. **Reads a small sample** to learn the columns.
4. **Waits.** It reads the rest only when you ask for results.

Each file counts as one recording. Kuration never changes your original files.

[Sources and websites](sources.md) lists everywhere it can read from.

### The code

The data is on GitHub, so we pass a web link:

```python
from kuration import input

link = ("https://raw.githubusercontent.com/zhouhaoyi/ETDataset/"
        "main/ETT-small/ETTh1.csv")
power = input(link, time="date", hz=1/3600)
```

- `time="date"` says which column holds the time.
- `hz=1/3600` is the sample rate: one row every 3,600 seconds, which is one hour.

### Sample run

See what Kuration found:

```python
found = power.describe()
print("recordings:", len(found["sources"]))
print("columns:", list(found["schema"]["fields"]))

row = power.head(1)[0]
print(row.time)
print({name: round(value, 1) for name, value in row.entities[0].items()})
```

```text
recordings: 1
columns: ['HUFL', 'HULL', 'MUFL', 'MULL', 'LUFL', 'LULL', 'OT']
2016-07-01 00:00:00
{'HUFL': 5.8, 'HULL': 2.0, 'MUFL': 1.6, 'MULL': 0.5, 'LUFL': 4.2, 'LULL': 1.3, 'OT': 30.5}
```

`.describe()` checks how many recordings Kuration found and lists their columns. `.head(1)` shows the first row, so you can check its time and values. For a CSV file, it still reads the whole file to do that.

`.preview()` shows more, such as missing values. It doesn't count cells that hold `nan`. To stay quick, it reads only the first 10,000 rows of up to 3 recordings.

The walkthrough uses two columns. `HUFL` is one of the transformer's load readings, which show how hard it is working. `OT` is the oil temperature, which shows how hot it is.

### Common problems

**A GitHub link fails.** The link to a file's normal page doesn't work. Open the file on GitHub, click **Raw**, and use that link.

**`cannot infer an adapter`.** Kuration doesn't know this file ending. See [Supported formats](sources.md#file-formats).

## 2. Conversion

### What happens

Recordings arrive in many formats. Kuration converts them all to one common format, so every later step works the same way.

**`input()` already does this for you**, so your own jobs can skip this step. It is here to show what conversion does to the data. In this walkthrough, still run the code, because later steps use it.

There are two ways to convert:

- **`input()`** converts data as it reads it, so you can measure and choose. The rest of this page uses it.
- **`import_dataset()`**, or `kur-import` on the command line, saves a converted copy of everything and rejects nothing. We use it here so you can see the result.

### The code

To compare formats fairly, save the same table in six formats:

```python
import csv
import json
from pathlib import Path

import h5py
import numpy as np
import pyarrow
import pyarrow.parquet
from kuration import read_text

text = read_text(link)
rows = list(csv.DictReader(text.splitlines()))
for row in rows:
    row.update({name: float(value) for name, value in row.items()
                if name != "date"})
table = {name: [row[name] for row in rows] for name in rows[0]}
numbers = {name: np.array(values) for name, values in table.items()
           if name != "date"}

Path("power.csv").write_text(text)
Path("power.jsonl").write_text("\n".join(json.dumps(row) for row in rows))
Path("power.json").write_text(json.dumps(rows))
pyarrow.parquet.write_table(pyarrow.table(table), "power.parquet")
np.savez("power.npz", **numbers)
with h5py.File("power.h5", "w") as file:
    file.update(numbers)

print("CSV:       ", text.splitlines()[1][:50])
print("JSON Lines:", Path("power.jsonl").read_text()[:50])
print("JSON:      ", Path("power.json").read_text()[:50])
```

These three are text, so you can see how each one writes the same first hour:

```text
CSV:        2016-07-01 00:00:00,5.827000141143799,2.0090000629
JSON Lines: {"date": "2016-07-01 00:00:00", "HUFL": 5.82700014
JSON:       [{"date": "2016-07-01 00:00:00", "HUFL": 5.8270001
```

Parquet, NPZ and HDF5 files can't be read as text. They store each column as a list of numbers.

![Six file formats go in. Kuration gives them all the same layout: one list per column.](pictures/conversion.svg)

### Sample run

Convert each file and look at what comes out:

```python
from kuration import import_dataset, iter_shards

for ending in ["csv", "jsonl", "parquet", "npz", "h5"]:
    time = {"time": "date"} if ending in ["csv", "jsonl", "parquet"] else {}
    import_dataset(f"power.{ending}", f"converted/{ending}", hz=1/3600, **time)
    data = next(iter(iter_shards(f"converted/{ending}")))
    same = np.array_equal(data["OT"], numbers["OT"])
    first = data["OT"][:2].round(2).tolist()
    print(f"{ending:<8}{len(data['OT'])} rows  OT starts {first}  all the same: {same}")
print("columns:", sorted(data))
```

```text
csv     17420 rows  OT starts [30.53, 27.79]  all the same: True
jsonl   17420 rows  OT starts [30.53, 27.79]  all the same: True
parquet 17420 rows  OT starts [30.53, 27.79]  all the same: True
npz     17420 rows  OT starts [30.53, 27.79]  all the same: True
h5      17420 rows  OT starts [30.53, 27.79]  all the same: True
columns: ['HUFL', 'HULL', 'LUFL', 'LULL', 'MUFL', 'MULL', 'OT', '_present']
```

Every format gives the same result. The `date` column is gone, and there is a new one called `_present`. It says whether there was a reading at that moment.

`iter_shards()` opens the saved files. Kuration calls each saved data file a **shard**.

This is what one holds:

```python
data = next(iter(iter_shards("converted/csv")))
for name in ["HUFL", "OT", "_present"]:
    print(f"{name:<9}{data[name].dtype}  {data[name][:3].tolist()}")
```

```text
HUFL     float64  [5.827000141143799, 5.692999839782715, 5.1570000648498535]
OT       float64  [30.5310001373291, 27.78700065612793, 27.78700065612793]
_present bool  [True, True, True]
```

Each column is now a list of numbers. `float64` means a number with decimals, and `bool` means true or false.

What changes depends on the kind of file:

| | Tables: CSV, JSON, JSON Lines, Parquet | Arrays: NPZ, HDF5, Zarr |
|---|---|---|
| Number columns | Kept | Kept |
| Text columns | Saved as number codes. The key is in `config.json` | The same |
| Time column | **Removed** | Kept, as an ordinary column |
| Sample rate | Worked out from times written as numbers, or you supply it | You supply it with `hz=` |
| `_present` | Added | Added if you supply `hz=` |

Kuration recognizes a time column by its name: `t`, `time`, `timestamp`, `ts`, `step`, `frame` or `tick`. For any other name, use `time=` as we did here. In the same way, a column named `id`, `player`, `agent` or `device` is used to tell people or objects apart, not saved as data.

`kur-import` can't read `.json` files, but `input()` can:

```python
for ending in ["csv", "json"]:
    first = input(f"power.{ending}", time="date", hz=1/3600).head(1)[0]
    print(ending, first.entities[0]["OT"])
```

```text
csv 30.5310001373291
json 30.5310001373291
```

### Common problems

**The times are gone.** Converting a table removes the time column without a warning. If hours are missing from your recording, nothing shows where. To keep the times, add a number column with another name, such as `hours_since_start`. Don't copy text dates: they are saved as number codes, not as dates.

**`no registered input adapter recognized`.** `kur-import` can't read this format. For `.json`, use `input()` or save the file as `.jsonl`.

## 3. Measured criteria

### What happens

Kuration cuts the recording into pieces called **windows** and measures each one. Here, one window is one day.

### The code

```python
days = (
    input("power.csv", time="date", hz=1/3600)
    .window(24)
    .measure("load", "mean", of="HUFL")
    .measure("swing", "std", of="OT")
)
```

1. `.window(24)` cuts the table into pieces of 24 rows, so one day each.
2. `.measure("load", "mean", of="HUFL")` works out the average load of each day.
3. `.measure("swing", "std", of="OT")` works out how much the temperature varied that day. `"std"` is the usual measure of spread: 0 means it never moved.

The first name in each `.measure()` is yours to choose.

A day is a natural window here. For your own data, choose a window long enough to hold one thing you care about.

### Sample run

Kuration doesn't measure anything until you ask for a result. To see every day, we ask for the top 1,000, which is more than there are:

```python
result = days.sample("top-k", n=1000, weights={"swing": 1.0}).collect()
every_day = result.all_segments

for day in every_day[:4]:
    print(f"day {day.start_idx // 24 + 1}  load {day.features['load']:.1f}"
          f"  swing {day.features['swing']:.1f}")
print(len(every_day), "days")
```

```text
day 1  load 5.3  swing 3.5
day 2  load 8.0  swing 2.6
day 3  load 10.5  swing 3.7
day 4  load 10.5  swing 3.3
725 days
```

- **`.sample("top-k", n=1000, weights={"swing": 1.0})`** asks for the 1,000 days with the highest swing. `"top-k"` means the highest scores, and `weights` says which measurement to rank by.
- **`.collect()`** does the work. Nothing is calculated before that.
- **`all_segments`** is every day it measured, and **`selected`** is the days it chose. "Segment" is the code's word for a window.

Get the average, lowest and highest value of a measurement:

```python
swing = days.report()["metrics"]["swing"]
print({name: round(swing[name], 1) for name in ["mean", "min", "max"]})
```

```text
{'mean': 1.5, 'min': 0.0, 'max': 5.6}
```

`.report()` summarizes each measurement across all 725 days.

`.stats()` gives a longer summary, with every column and how its values are spread. Like `.preview()`, it looks at only the first 10,000 rows of each recording.

To send someone a summary, save it as a web page: `days.stats().save("summary.html")`.

### More ways to measure

You can prepare the numbers first with `map=`, then sum up the day with one word:

```python
extra = (
    days
    .measure("drift", "mean", of="OT", map="delta")
    .measure("hourly_change", "jerk", of="OT")
    .measure("biggest_load", "max", of="HUFL", map="abs")
    .measure("hot_hours", "p95", of="OT")
    .measure("busy_heat", "mean", of="OT", filter="HUFL>10")
    .sample("top-k", n=1, weights={"hourly_change": 1.0})
    .collect()
)
print({name: round(value, 2) for name, value in extra.selected[0].features.items()})
```

```text
{'load': 10.5, 'swing': 3.29, 'drift': 0.17, 'hourly_change': 2.12, 'biggest_load': 12.73, 'hot_hours': 31.73, 'busy_heat': 27.2}
```

- `map="delta"` is the change from each hour to the next. Rises and falls cancel out, so the average shows which way the day drifted.
- `"jerk"` is the average *size* of those changes, so they don't cancel out.
- `map="abs"` drops the minus sign, so -5 counts as 5.
- `"p95"` is the value that 95% of the day is at or below. It ignores a single odd spike.
- `filter="HUFL>10"` measures only some rows. Here, it is the average temperature in hours when the load was above 10.

### Overlapping windows

`.window(24, stride=12)` starts a new window every 12 hours, so each one shares half its rows with the next. That gives you about twice as many windows from the same data.

[Features](features.md#measure) lists every calculation.

### Common problems

**`unknown map`.** That name isn't built in. Use one from [Features](features.md#measure), or write your own function as in [Walkthrough 2](people.md#your-own-measurement).

## 4. Rejected footage

### What happens

A limit rejects every day that fails it. Then `.sample()` picks from the days that are left.

### The code

Keep days with a temperature spread of 2 degrees or more:

```python
moving = days.filter("swing", ">=", 2.0)
kept = moving.sample("top-k", n=1000, weights={"swing": 1.0}).collect().selected

rejected = len(every_day) - len(kept)
print(f"{len(kept)} of {len(every_day)} days kept, {rejected} rejected")
```

### Sample run

```text
146 of 725 days kept, 579 rejected
```

![Each dot is one day. Days above the limit line are kept and days below it are rejected.](pictures/electricity-limit.svg)

You can use `>`, `>=`, `<`, `<=`, `==` and `!=`. With several limits, a day must pass all of them.

### Pick an even mix

The kept days aren't spread evenly between low and high load. Picking the best ones, or picking at random, would copy that imbalance. Instead, `.bin()` splits all 725 days into four equal groups, from the lowest load to the highest. Then `"equal"` takes the same number from each group:

```python
even = moving.bin("load", bins=4).sample("equal", n=60)
picked = even.collect().selected
print(len(picked), "days picked")
```

```text
60 days picked
```

![Days in each load group, before and after picking evenly.](pictures/electricity-mix.svg)

Other ways to pick:

| What you want | What to write |
|---|---|
| The days with the highest swing | `.sample("top-k", n=60, weights={"swing": 1.0})` |
| Random days, but favor high swing. You get the same days every time. Add `.options(seed=7)` for a different set | `.sample("weighted", n=60, weights={"swing": 1.0})` |
| Drop days unlike all the others | `.filter("anomaly")`, after `.bin()`. Needs `kuration-sdk[methods]` |

### See what changed

```python
print(even.review().render())
```

```text
selection: 60/146 (41.1%)
method: uniform-bins
coverage: 1 sources; 4 occupied bins
metric load: mean 7.3 -> 7.05 (delta -0.255)
metric swing: mean 2.57 -> 2.56 (delta -0.0152)
```

- `uniform-bins` is the full name of `"equal"`, and a bin is one of the four groups.
- The last two lines show the average before and after picking.

**`review()` doesn't count the days your limit rejected.** Its total is only the days that passed. To see every rejected day, compare `all_segments` with `selected`, as in the code above.

### Common problems

**`selection is empty`.** Every day was rejected, so there is nothing to save. Print the measurements, then lower the limit.

**The last day is missing.** Leftover rows that don't fill a window are dropped without a message. This table has 17,420 rows, so 725 full days fit and the last 20 hours are lost.

**`needs 'feature_space' or binning.axes`.** `.filter("anomaly")` compares days using their groups. Add `.bin()` first.

## 5. Final outputs

### What happens

Kuration saves the days you kept as data files, plus a record of how they were made.

### The code

```python
saved = even.output("electricity_data", shard_length=24)
print(dict(saved["results"]))
```

`shard_length=24` puts 24 rows in each file, so one day per file.

### Sample run

```text
{'shards': 60, 'selected': 60, 'segments_total': 725, 'sources_skipped': 0, 'n_train': 1, 'n_test': 0}
```

- `shards` is the number of files, and `segments_total` is all the days measured.
- `n_train` and `n_test` count recordings, not files. We have one recording.
- `sources_skipped` is how many recordings couldn't be read. If it isn't 0, look at `even.collect().errors`.

The folder looks like this:

```
electricity_data/
  train/                  the data files, one for each day
  config.json             the settings used, so you can repeat the run
  dataset_manifest.json   the list of data files, with a checksum for each
  dataset.commit.json     shows that saving finished
  .kuration/              Kuration's own working files
```

A checksum is a short code that changes if the file changes. Kuration uses it to spot damaged files.

Read the files back:

```python
day = next(iter(iter_shards("electricity_data")))
print(sorted(day))
print(day["OT"].shape, day["OT"].dtype)
```

```text
['HUFL', 'HULL', 'LUFL', 'LULL', 'MUFL', 'MULL', 'OT', '_present']
(24,) float32
```

`(24,)` means 24 hourly rows (one day), and `float32` means decimal numbers.

Check the folder from the command line:

```bash
kur-inspect electricity_data
```

```text
dataset: electricity_data
container: npz
shards: 60
split train: 60 shards, 1440 steps, 5184000.000s, padding=0 steps
modalities: HUFL()/float32, HULL()/float32, LUFL()/float32, LULL()/float32, MUFL()/float32, MULL()/float32, OT()/float32, _present()/bool
skipped sources: 0 (0 recorded errors)
provenance: ...
execution: bounded; backend=local
verification: metadata only; run with --verify to decode every shard
```

The lines to look at are `shards`, `modalities` (the saved columns and their number types) and `skipped sources` (recordings that couldn't be read).

### Check before you save

`dry_run=True` plans the job without writing anything:

```python
plan = even.output("not_written", shard_length=24, dry_run=True)
print(sorted(plan["output"]["modalities"]))
print("folder made:", Path("not_written").exists())
```

```text
['HUFL', 'HULL', 'LUFL', 'LULL', 'MUFL', 'MULL', 'OT']
folder made: False
```

`even.explain()` describes the whole job and lists warnings, such as how broken recordings are handled.

### Files of equal length

If your windows don't divide evenly by `shard_length`, the last file is shorter. Choose what happens with `short_policy=`:

| `short_policy=` | What happens to a short file |
|---|---|
| `"keep"` | It is saved as it is. This is the normal setting |
| `"pad"` | It is filled up to full length, and marked as filled |
| `"drop"` | It is left out |

### Choose another file type

Files are saved as `.npz` unless you add `container=` to `.output()`:

| `container=` | Good for | Extra install |
|---|---|---|
| `"npz"` | Python and model training | None |
| `"json"` | Reading by eye | None |
| `"parquet"` | Data tools and tables | `kuration-sdk[parquet]` |
| `"hdf5"` | Tools that already use HDF5 | `kuration-sdk[array]` |

To see how two saved datasets differ, run `kur-diff first_folder second_folder`.

### Common problems

**The folder already exists.** Kuration won't write over an earlier run. Use a new folder, or pass `force=True` to replace the old one.

**The measurements are missing.** `load` and `swing` decide which days are kept. They aren't saved unless you ask with `modalities=`. **It saves only what you list**, so list the columns you want too:

```py
number = {"dtype": "float32", "shape": []}
even.output("with_load", shard_length=24, modalities={
    "OT": {**number, "source": "field:OT"},
    "load": {**number, "source": "segment:load"},
})
```

Here `dtype` is the number type (`float32` for decimal numbers). `field:OT` pulls the `OT` column from your data, and `segment:load` saves the `load` measurement you calculated for each day.

**The times are missing.** Data files hold evenly spaced rows without times. The sample rate is in `config.json`.

## About the data

[ETDataset](https://github.com/zhouhaoyi/ETDataset) by Zhou and others, from the paper [Informer](https://arxiv.org/abs/2012.07436). Its licence, CC BY-ND 4.0, lets you use the data but not share a changed copy. Keep the converted files to yourself.

The SDK includes a ready-made script for this dataset: [`examples/public_data/ett.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/public_data/ett.py).

Next: [Walkthrough 2: People](people.md)
