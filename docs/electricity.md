# Walkthrough 1: Electricity

A power transformer heats up and cools down every day. A model that predicts its temperature learns little from days when nothing changes.

**Goal:** keep the days when the temperature really moved, with an even mix of quiet and busy days.

This is the simplest walkthrough: one table, one row per hour. The code runs from top to bottom.

```bash
pip install "kuration-sdk[cloud,parquet,array]" aiohttp
```

The names in brackets are optional parts. `cloud` reads web links, `parquet` reads Parquet files, and `array` reads HDF5 files.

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

link = "https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/ETTh1.csv"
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
print(row.time, {name: round(value, 1) for name, value in row.entities[0].items()})
```

```text
recordings: 1
columns: ['HUFL', 'HULL', 'MUFL', 'MULL', 'LUFL', 'LULL', 'OT']
2016-07-01 00:00:00 {'HUFL': 5.8, 'HULL': 2.0, 'MUFL': 1.6, 'MULL': 0.5, 'LUFL': 4.2, 'LULL': 1.3, 'OT': 30.5}
```

`.preview()` shows more, such as missing values.

The walkthrough uses two columns. `HUFL` is one of the transformer's load readings, which show how hard it is working. `OT` is the oil temperature, which shows how hot it is.

### Common problems

**A GitHub link fails.** The link to a file's normal page doesn't work. Open the file on GitHub, click **Raw**, and use that link.

**`cannot infer an adapter`.** Kuration doesn't know this file ending. See [Supported formats](sources.md#file-formats).

## 2. Conversion

### What happens

Recordings arrive in many formats. Kuration converts them all to one common format, so every later step works the same way.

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
    row.update({name: float(value) for name, value in row.items() if name != "date"})
table = {name: [row[name] for row in rows] for name in rows[0]}
numbers = {name: np.array(values) for name, values in table.items() if name != "date"}

Path("power.csv").write_text(text)
Path("power.jsonl").write_text("\n".join(json.dumps(row) for row in rows))
Path("power.json").write_text(json.dumps(rows))
pyarrow.parquet.write_table(pyarrow.table(table), "power.parquet")
np.savez("power.npz", **numbers)
with h5py.File("power.h5", "w") as file:
    file.update(numbers)

print(*text.splitlines()[:3], sep="\n")
```

This is the table before conversion:

```text
date,HUFL,HULL,MUFL,MULL,LUFL,LULL,OT
2016-07-01 00:00:00,5.827000141143799,2.009000062942505,1.5989999771118164,0.4620000123977661,4.203000068664552,1.3400000333786009,30.5310001373291
2016-07-01 01:00:00,5.692999839782715,2.075999975204468,1.4919999837875366,0.4259999990463257,4.142000198364259,1.371000051498413,27.78700065612793
```

### Sample run

Convert each file and look at what comes out:

```python
from kuration import import_dataset, iter_shards

for ending in ["csv", "jsonl", "parquet", "npz", "h5"]:
    time = {"time": "date"} if ending in ["csv", "jsonl", "parquet"] else {}
    import_dataset(f"power.{ending}", f"converted/{ending}", hz=1/3600, **time)
    data = next(iter(iter_shards(f"converted/{ending}")))
    same = np.array_equal(data["OT"], numbers["OT"])
    print(f"{ending:<8}{len(data['OT'])} rows  temperatures unchanged: {same}"
          f"  columns: {len(data)}")
```

```text
csv     17420 rows  temperatures unchanged: True  columns: 8
jsonl   17420 rows  temperatures unchanged: True  columns: 8
parquet 17420 rows  temperatures unchanged: True  columns: 8
npz     17420 rows  temperatures unchanged: True  columns: 8
h5      17420 rows  temperatures unchanged: True  columns: 8
```

Every format gives the same temperatures. This is what the converted file holds:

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

Each column is now a list of numbers. `float64` means a number with decimals, and `bool` means true or false. `_present` says whether there was a reading at that moment.

What changes depends on the kind of file:

| | Tables: CSV, JSON, JSON Lines, Parquet | Arrays: NPZ, HDF5, Zarr |
|---|---|---|
| Number columns | Kept | Kept |
| Time column | **Removed** | Kept, if it is a number |
| Sample rate | Worked out from times written as numbers, or you supply it | You supply it with `hz=` |
| `_present` | Added | Added if you supply `hz=` |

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

**The times are gone.** Converting a table removes the time column without a warning. If hours are missing from your recording, nothing shows where. To keep the times, copy them into a second column with another name, such as `recorded_at`.

**`no registered input adapter recognized`.** `kur-import` can't read this format. For `.json`, use `input()` or save the file as `.jsonl`.

## 3. Measured criteria

### What happens

Kuration cuts the recording into pieces called windows and measures each one. Here, one window is one day.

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

### Sample run

```python
every_day = days.sample("top-k", n=1000, weights={"swing": 1.0}).collect().all_segments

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

`.collect()` does the work. Nothing is calculated before that.

Get the average, lowest and highest value of a measurement:

```python
print({name: round(value, 1) for name, value in days.report()["metrics"]["swing"].items()
       if name in ["mean", "min", "max"]})
```

```text
{'mean': 1.5, 'min': 0.0, 'max': 5.6}
```

`.stats()` gives a longer summary, with every column and how its values are spread.

### More ways to measure

You can prepare the numbers first with `map=`, then sum up the day with one word:

```python
extra = (
    days
    .measure("hourly_change", "mean", of="OT", map="delta")
    .measure("biggest_load", "max", of="HUFL", map="abs")
    .measure("hot_hours", "p95", of="OT")
    .sample("top-k", n=1, weights={
        "hourly_change": 1.0, "biggest_load": 0.0, "hot_hours": 0.0})
    .collect()
)
print({name: round(value, 2) for name, value in extra.selected[0].features.items()})
```

```text
{'load': 0.32, 'swing': 3.57, 'hourly_change': 0.46, 'biggest_load': 2.34, 'hot_hours': 5.93}
```

- `map="delta"` looks at the change from each hour to the next.
- `map="abs"` drops the minus sign, so -5 counts as 5.
- `"p95"` is the value that 95% of the day is at or below. It ignores a single odd spike.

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

The kept days aren't spread evenly between quiet and busy. Picking the best ones, or picking at random, would copy that imbalance. Instead, `.bin()` splits all 725 days into four equal groups, from the lowest load to the highest. Then `"equal"` takes the same number from each group:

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
| Random days, but favor high swing | `.sample("weighted", n=60, weights={"swing": 1.0})` |
| Drop days unlike all the others | `.filter("anomaly")`, after `.bin()` |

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

**`review()` doesn't count the days your limit rejected.** Its total is only the days that passed. To see every rejected day, compare `all_segments` with `selected`, as in the code above.

### Common problems

**`selection is empty`.** Every day was rejected. Print the measurements, then lower the limit.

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

```text
{'shards': 60, 'selected': 60, 'segments_total': 725, 'sources_skipped': 0, 'n_train': 1, 'n_test': 0}
```

### Sample run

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

**The measurements are missing.** `load` and `swing` decide which days are kept. They are not saved in the data files.

**The times are missing.** Data files hold evenly spaced rows without times. The sample rate is in `config.json`.

## About the data

[ETDataset](https://github.com/zhouhaoyi/ETDataset) by Zhou and others, from the paper [Informer](https://arxiv.org/abs/2012.07436). Its licence, CC BY-ND 4.0, lets you use the data but not share a changed copy. Keep the converted files to yourself.

The SDK includes a ready-made script for this dataset: [`examples/public_data/ett.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/public_data/ett.py).

Next: [Walkthrough 2: People](people.md)
