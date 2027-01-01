# Sources and formats

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), **Sources and formats**
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

What Kuration can read, and from where. For a worked example, see [Walkthrough 1](electricity.md).

## Places

| Source | What you pass in | Extra install |
|---|---|---|
| Files on your computer | `input("clips/*.csv")` | None for CSV, JSON and NPZ |
| Hugging Face files | `input("hf://datasets/owner/name/file.csv")` | `kuration-sdk[hf]` |
| Amazon S3 | `input("s3://bucket/clips/*.csv")` | `kuration-sdk[s3]` |
| Google Cloud Storage | `input("gs://bucket/clips/*.csv")` | `kuration-sdk[gcs]` |
| Azure Blob Storage | `input("az://container/clips/*.csv")` | `kuration-sdk[azure]` |
| A direct web link to one file | `input("https://example.com/run.csv")` | `kuration-sdk[cloud]` and `aiohttp` |
| A Hugging Face dataset by name | [`HuggingFaceAdapter`](#hugging-face-datasets) | `kuration-sdk[hf]` |
| A live camera | `input("rtsp://camera/stream", duration=60)` | `kuration-sdk[video]` |
| Data already in Python | `input(rows)`, with a list of rows or a pandas table | None |
| A dataset Kuration made earlier | [`CuratedDatasetAdapter`](options.md#read-saved-data) | None for NPZ and JSON |

How each one is pulled in:

- **Files stored online:** Kuration reads them over the internet each time you run it. For formats that need a real file, such as Parquet, it downloads a temporary copy and deletes it afterward.
- **Private cloud storage:** it uses the sign-in already set up on your computer for that service.
- **Live cameras:** it first records the camera to a video file for the number of seconds you choose, then treats that file like any other video. See [Live cameras](more.md#live-cameras).
- **Web links:** the link must end in a file ending Kuration knows, such as `.csv`.

## Code for each source

Every source goes through `input()`. What changes is what you put inside it. After that, the steps are the same wherever the data came from.

To run these examples, install `kuration-sdk[cloud,hf]`, `aiohttp` and `pandas`. The Amazon, Google, Azure and camera examples need the extra part shown in the table above.

### Files on your computer

```py
from kuration import input

runs = input("clips/*.csv")
```

The `*` means "every file". Each file counts as one recording. For one file, write its name: `input("clips/run1.csv")`.

### A web link

This works for GitHub, Kaggle, Zenodo and any other site that gives you a direct link to a file:

```python
from kuration import input

link = ("https://raw.githubusercontent.com/zhouhaoyi/ETDataset/"
        "main/ETT-small/ETTh1.csv")
power = input(link, time="date", hz=1/3600)
print(power.head(1)[0].time)
```

```text
2016-07-01 00:00:00
```

Rows must be in time order. If they aren't, sort them first. This Zenodo file lists one vehicle after another, so we open it with pandas and sort it:

```python
import pandas as pd

link = "https://zenodo.org/records/12568873/files/D1_NOON6_A.csv"
rows = pd.read_csv(link).sort_values("time")
traffic = input(rows, entity="track_id")
print(len(traffic.head(1)[0].entities), "vehicles in the first moment")
```

```text
2 vehicles in the first moment
```

### Hugging Face files

```python
from kuration import SchemaSpec

prices = SchemaSpec.from_dict({"name": "prices", "fields": {
    "close": {"kind": "scalar"}}})
stock = input("hf://datasets/Ammok/apple_stock_price_from_1980-2021/AAPL.csv",
              schema=prices, fields={"close": "Close"}, time="Date")
print(stock.head(1)[0].time)
```

```text
1980-12-12
```

Often the link and `time=` are enough. This file has a column called `Adj Close`, and Kuration can't read names with spaces. So we list the columns we want in a **schema**, which is a description of your columns. `"scalar"` means plain numbers, and `fields=` says which column in the file each one comes from.

### Hugging Face datasets

An `hf://` link opens one file. To open a whole dataset by name, use `HuggingFaceAdapter`. It always needs a schema:

```python
from kuration import HuggingFaceAdapter

reader = HuggingFaceAdapter(
    prices, dataset="Ammok/apple_stock_price_from_1980-2021", split="train",
    fields={"close": "Close"}, time_column="Date")
stock = input(adapter=reader, schema=prices, sources=reader.sources())
print(stock.head(1)[0].time)
```

```text
1980-12-12
```

If the dataset holds many recordings, add `source_column="episode"`, using the name of the column that says which recording a row belongs to. **Without it, the whole dataset counts as one recording**, so you can't split it into training and test data.

For datasets that need permission, set `HF_TOKEN` to your Hugging Face access key first.

**Robot datasets** in the LeRobot format (versions 2 and 3) have their own command. `kur-hub-export` writes the settings file, and `kur-curate` runs it:

```sh
kur-hub-export owner/name --out request
kur-curate request/job.json
```

It reads only the dataset's description, and refuses datasets it can't handle. **Many will be refused.** We tried `lerobot/pusht`, and it was refused because some of its columns hold lists of numbers. We haven't tested a dataset that it accepts.

### Amazon, Google and Azure

```py
runs = input("s3://bucket/clips/*.csv")   # Amazon S3
runs = input("gs://bucket/clips/*.csv")   # Google Cloud Storage
runs = input("az://container/clips/*.csv")   # Azure Blob Storage
```

Kuration uses the sign-in already set up on your computer, such as the one from the company's own command-line tool. **We haven't run these**, because they need an account.

### A live camera

```py
door = input("rtsp://camera/stream", duration=60)
```

This records for 60 seconds, then reads the video. **We haven't run this**, because it needs a camera. See [Live cameras](more.md#live-cameras).

### Data already in Python

```python
rows = [{"time": 0.0, "speed": 1.5},
        {"time": 0.1, "speed": 1.7},
        {"time": 0.2, "speed": 1.6}]
runs = input({"run1": rows, "run2": rows})
print(len(runs.sources), "recordings")
```

```text
2 recordings
```

For a single recording, write `input(rows)`. A pandas table or a dictionary of columns works too. For several pandas tables, turn each one into rows first: `input({"run1": table.to_dict("records")})`.

**Several machines in one table.** Split the table so that each machine is its own recording. Then you can limit each machine, or keep some for testing:

```python
table = [{"machine": "drill", "time": 0, "speed": 1.5},
         {"machine": "press", "time": 0, "speed": 4.0},
         {"machine": "drill", "time": 1, "speed": 1.7},
         {"machine": "press", "time": 1, "speed": 4.2}]
machines = {}
for row in table:
    machines.setdefault(row.pop("machine"), []).append(row)
runs = input(machines, hz=1)
print(runs.sources)
```

```text
['drill', 'press']
```

Use `entity="machine"` only when the machines belong together, such as sensors on one person. It keeps them all in the same recording and the same windows.

### A dataset Kuration made earlier

```py
from kuration import CuratedDatasetAdapter

saved = CuratedDatasetAdapter("saved_folder")
again = input(adapter=saved, schema=saved.schema, sources=saved.sources())
```

You can also combine several saved folders. See [Read saved data](options.md#read-saved-data).

## Websites

These are common places to find public datasets:

| Website | Can Kuration read from it? | What you pass in |
|---|---|---|
| [Hugging Face](https://huggingface.co/datasets) | Yes, built in | `hf://datasets/owner/name/file.csv` |
| [Zenodo](https://zenodo.org) | Yes, one file at a time | `https://zenodo.org/records/NUMBER/files/file.csv` |
| [Kaggle](https://www.kaggle.com/datasets) | Yes, one file at a time | `https://www.kaggle.com/api/v1/datasets/download/owner/name/file.csv` |
| [GitHub](https://github.com) | Yes, one file at a time | `https://raw.githubusercontent.com/owner/name/main/file.csv` |
| [UCI Machine Learning Repository](https://archive.ics.uci.edu) | Its downloads are usually `.zip` files | Unzip first, as in [Walkthrough 2](people.md#1-sources) |
| [Open X-Embodiment](https://robotics-transformer-x.github.io) | **No.** Its files are in the TFRecord format, which Kuration can't read | Convert the files to a supported format first |
| [arXiv](https://arxiv.org) and [Semantic Scholar](https://www.semanticscholar.org) | **No.** They hold papers, not data files | Follow the paper's link to its dataset |

- The file itself must also be in a supported format. A site being listed here doesn't mean every dataset on it will work.
- Zenodo limits how many requests you can make. For many files, download them first.
- Some datasets need you to sign in or accept terms on the website. Download those first.

## File formats

There are two ways to convert. `input()` converts data as it reads it. `kur-import` saves a converted copy of everything.

| Format | `input()` | `kur-import` | Extra install |
|---|---|---|---|
| CSV (`.csv`) | Yes | Yes | None |
| JSON Lines (`.jsonl`) | Yes | Yes | None |
| JSON (`.json`) | Yes | No | None |
| Parquet (`.parquet`) | Yes | Yes | `kuration-sdk[parquet]` |
| NumPy (`.npz`) | Yes | Yes | None |
| HDF5 (`.h5`, `.hdf5`) | Yes | Yes | `kuration-sdk[array]` |
| Zarr (`.zarr`) | Yes | Yes | `kuration-sdk[zarr]` |
| Video (`.mp4`, `.m4v`, `.mov`) | Yes | No | `kuration-sdk[video]` |
| TSV (`.tsv`), NumPy (`.npy`) | No | No | |
| Zip (`.zip`) | No | No | Unzip it first |

If you open several videos directly with `input()`, they must all have the same frame rate and picture size.

For any other format, [write a small reader](counter-strike.md#2-conversion).

## Clean up your files

Two things in ordinary exported files stop Kuration from reading them:

- **Column names** can use only English letters, numbers and underscores, and can't start with a number. `Heart Rate (bpm)` fails, and `heart_rate` works.
- **Blank cells in a number column** aren't allowed, and neither are words such as `N/A`. Write `nan` instead, which marks a missing number. The error suggests `kinds=`, but that doesn't fix blanks.

This fixes both, and saves clean copies in a new folder. It needs `pip install pandas`:

```py
from pathlib import Path
import pandas as pd

Path("my_recordings").mkdir(exist_ok=True)
for file in Path("exported").glob("*.csv"):
    table = pd.read_csv(file).rename(columns={
        "Time (s)": "time", "Heart Rate (bpm)": "heart_rate"})
    labels = table.select_dtypes(exclude="number").columns
    table[labels] = table[labels].fillna("unknown")
    table.to_csv(Path("my_recordings") / file.name, index=False, na_rep="nan")
```

List every name that has a space or symbol. Any you miss stay as they are.

Blank labels become `unknown`, because `nan` is only for numbers. If a number column contains a word pandas doesn't recognize as missing, such as `error`, replace that word yourself.

Kuration leaves `nan` cells out of its measurements, but saves them as they are. `.preview()` doesn't count them as missing.

## How Kuration reads a table

Kuration looks at the first 200 rows and works out what each column is:

- **Numbers** stay numbers.
- **Text**, `True` and `False` become labels.
- **A list of numbers in one cell** becomes one column with several parts.
- **The time column** is one named `t`, `time`, `timestamp`, `ts`, `step`, `frame` or `tick`.
- **The column that tells people or objects apart** is one named `entity`, `entity_id`, `id`, `agent`, `player`, `device` or `object`.
- **The sample rate** (how many rows there are per second) comes from the usual gap between times, if the times are numbers.

If it guesses wrong, pass these settings to `input()`:

| Setting | Example |
|---|---|
| `time` | `time="date"` |
| `entity` | `entity="sensor"` |
| `hz` | `hz=20` |
| `kinds` | `kinds={"zone": "categorical"}` treats a number column as labels. `"scalar"` treats `True` and `False` as numbers |
| `sample` | `sample=5000` looks at more rows |

Each file is one recording. That is also true for a folder of Parquet files, unless you add `source_per="dataset"` to treat the whole folder as one recording.

## Common problems

**`cannot infer an adapter`.** Kuration doesn't know this file ending. Check the table above.

**A Zenodo link is refused.** The site's download button adds `?download=1` to the link. Remove it, so the link ends in the file name.

**`field name must be a non-empty DSL identifier`.** A column name has a space or symbol in it. Rename it, or list the columns you want, as in [Hugging Face files](#hugging-face-files).

**`rows are not ordered by`.** Sort the rows by time first, as in [A web link](#a-web-link).

**`contain '.'`.** Column names can't have a dot in them. Many robot datasets on Hugging Face use names such as `observation.state`. Rename those columns, or list the ones you want with a schema and `fields=`, as in [Hugging Face files](#hugging-face-files).

**`remote import source ... cannot be generation-pinned`.** `kur-import` works only with files on your computer. Download the file first, or use `input()`.

For other messages, see [Error messages](problems.md).

Next: [Walkthrough 1: Electricity](electricity.md)
