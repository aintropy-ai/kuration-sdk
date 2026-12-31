# Sources and formats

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

## Websites

These are common places to find public datasets:

| Website | Can Kuration read from it? | What you pass in |
|---|---|---|
| [Hugging Face](https://huggingface.co/datasets) | Yes, built in | `hf://datasets/owner/name/file.csv` |
| [Zenodo](https://zenodo.org) | Yes, one file at a time | `https://zenodo.org/records/12568873/files/D1_NOON6_A.csv` |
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

If you open several videos directly with `input()`, they must all have the same frame rate and picture size.

For any other format, [write a small reader](counter-strike.md#2-conversion).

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

From Python, pass a list of rows, a dictionary of columns or a pandas table. For several recordings, name each one: `input({"run1": rows, "run2": more_rows})`.

## Hugging Face datasets

`hf://` links open one file at a time. To open a whole dataset by name, use `HuggingFaceAdapter`. You must describe its columns first, and Kuration calls that description a schema. **We haven't run this example:**

```py
from kuration import HuggingFaceAdapter, SchemaSpec, input

schema = SchemaSpec.from_dict({"name": "robot", "sample_hz": 10, "fields": {
    "speed": {"kind": "scalar"}}})
reader = HuggingFaceAdapter(schema, dataset="owner/name", split="train",
                            fields={"speed": "speed"}, time_column="timestamp",
                            source_column="episode")
robot = input(adapter=reader, schema=schema, sources=reader.sources())
```

`sample_hz` is how many rows there are per second. `kind: "scalar"` means a column of plain numbers. `source_column` names the column that says which recording a row belongs to. **Without it, the whole dataset counts as one recording**, so you can't split it into training and test data.

For robot datasets in the **LeRobot** format (versions 2 and 3), `kur-hub-export` writes the whole settings file, and `kur-curate` runs it. `kur-hub-export` reads only the dataset's description, and refuses datasets it can't handle:

```text
kur-hub-export owner/name --out request
kur-curate request/job.json
```

**We haven't tested either command for these docs.** For datasets that need permission, set `HF_TOKEN` to your Hugging Face access key first.

## Common problems

**`cannot infer an adapter`.** Kuration doesn't know this file ending. Check the table above.

**A Zenodo link is refused.** The site's download button adds `?download=1` to the link. Remove it, so the link ends in the file name.

**`contain '.'`.** Column names can't have a dot in them. Many robot datasets on Hugging Face use names such as `observation.state`. Rename those columns first.

**`remote import source ... cannot be generation-pinned`.** `kur-import` works only with files on your computer. Download the file first, or use `input()`.

For other messages, see [Error messages](problems.md).

Next: [Walkthrough 1: Electricity](electricity.md)
