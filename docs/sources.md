# 1. Sources

## What happens

You give `input()` the location of your data. Kuration then:

1. **Finds the files.** You can pass one file, a list, or a pattern such as `clips/*.csv`.
2. **Picks a reader** from the file ending, such as `.csv` or `.mp4`.
3. **Reads a small sample**, up to 200 rows of a table, to learn the columns and how often the data was recorded.
4. **Waits.** It reads the rest only when you ask for results.

Each file counts as one recording. Kuration never changes your original files.

### Supported sources

| Source | What you pass in | Extra install |
|---|---|---|
| Files on your computer | `input("clips/*.csv")` | None for CSV, JSON and NPZ |
| Hugging Face files | `input("hf://datasets/owner/name/file.csv")` | `kuration-sdk[hf]` |
| Amazon S3 | `input("s3://bucket/clips/*.csv")` | `kuration-sdk[s3]` |
| Google Cloud Storage | `input("gs://bucket/clips/*.csv")` | `kuration-sdk[gcs]` |
| Azure Blob Storage | `input("az://container/clips/*.csv")` | `kuration-sdk[azure]` |
| A direct web link to one file | `input("https://example.com/run.csv")` | `kuration-sdk[cloud]` and `aiohttp` |
| A live camera | `input("rtsp://camera/stream", duration=60)` | `kuration-sdk[video]` |
| Data already in Python | `input(rows)`, with a list of rows or a pandas table | None |
| A dataset Kuration made earlier | `CuratedDatasetAdapter("training_data")` | None for NPZ and JSON |

[Conversion](conversion.md) lists the file formats.

### How each source is pulled in

- **Cloud storage, Hugging Face and web links:** Kuration reads the files over the internet each time you run it. For formats that need a real file, such as Parquet, it downloads a temporary copy and deletes it afterward.
- **Private cloud storage:** it uses the sign-in already set up on your computer for that service.
- **Live cameras:** it first records the camera to a video file for the number of seconds you choose. It then treats that file like any other video.
- **Kaggle, Zenodo and similar sites:** there is no built-in connection. Download the files first, or use a direct web link if the site gives you one.

## The code

Pull in four flights from Hugging Face:

```python
from pathlib import Path
from kuration import input

folder = "hf://datasets/riotu-lab/Synthetic-UAV-Flight-Trajectories@fc9ca0a62a8b6d8960e65267a166b3b415a9306d/"
flights = {
    "A": folder + "gazebo_trajectory3D_283.csv",
    "B": folder + "gazebo_trajectory2D-2_1215.csv",
    "C": folder + "gazebo_trajectory2D-2_100.csv",
    "D": folder + "gazebo_trajectory2D-2_1227.csv",
}
recordings = input(list(flights.values()))
```

The long code after `@` picks one exact version of the dataset, so you get the same data every time. Leave out the `@` and the code to get the latest version.

## Sample run

See what Kuration found:

```python
found = recordings.describe()
print("recordings:", len(found["sources"]))
print("columns:", list(found["schema"]["fields"]))
print("samples per second:", round(found["schema"]["sample_hz"], 2))
```

```text
recordings: 4
columns: ['tx', 'ty', 'tz']
samples per second: 10.0
```

`tx`, `ty` and `tz` are the drone's position. The files also have a `timestamp` column. Kuration recognized it as the time and used it to work out the sample rate.

## Common problems

**`cannot infer an adapter`.** Kuration doesn't know this file ending. See the list in [Conversion](conversion.md#supported-formats).

**`contain '.'`.** Column names can't have a dot in them. Many robot datasets on Hugging Face use names such as `observation.state`. Rename those columns first.

**`remote import source ... cannot be generation-pinned`.** The `kur-import` command works only with files on your computer. Download the file first, or use `input()`.

Next: [Conversion](conversion.md)
