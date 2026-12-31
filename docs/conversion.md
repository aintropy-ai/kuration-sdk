# 2. Conversion

## What happens

Recordings arrive in many formats. Kuration converts them all to one common format, so every later step works the same way.

There are two ways to convert:

- **`input()`** converts data as it reads it, so you can measure and select footage. The rest of this guide uses it.
- **`import_dataset()`**, or `kur-import` on the command line, saves a converted copy of everything and rejects nothing. This page uses it so you can see the result.

### Supported formats

| Format | `input()` | `kur-import` | Extra install |
|---|---|---|---|
| CSV (`.csv`) | Yes | Yes | None |
| JSON Lines (`.jsonl`) | Yes | Yes | None |
| JSON (`.json`) | Yes | No, see [issue 143](https://github.com/aintropy-ai/kuration-sdk/issues/143) | None |
| Parquet (`.parquet`) | Yes | Yes | `kuration-sdk[parquet]` |
| NumPy (`.npz`) | Yes | Yes | None |
| HDF5 (`.h5`, `.hdf5`) | Yes | Yes | `kuration-sdk[array]` |
| Zarr (`.zarr`) | Yes | Yes | `kuration-sdk[zarr]` |
| Video (`.mp4`, `.m4v`, `.mov`) | Yes | No | `kuration-sdk[video]` |
| TSV (`.tsv`), NumPy (`.npy`) | No | No | |

## The code

To compare formats fairly, take one flight and save the same numbers in six formats:

```python
import csv
import json
import h5py
import numpy as np
import pyarrow
import pyarrow.parquet
from kuration import read_text

text = read_text(flights["C"])
rows = [{name: float(value) for name, value in row.items()}
        for row in csv.DictReader(text.splitlines())]
columns = {name: np.array([row[name] for row in rows]) for name in rows[0]}

Path("flight.csv").write_text(text)
Path("flight.jsonl").write_text("\n".join(json.dumps(row) for row in rows))
Path("flight.json").write_text(json.dumps(rows))
pyarrow.parquet.write_table(pyarrow.table(columns), "flight.parquet")
np.savez("flight.npz", **columns)
with h5py.File("flight.h5", "w") as file:
    file.update(columns)

print(*text.splitlines()[:3], sep="\n")
```

This is the flight before conversion:

```text
timestamp,tx,ty,tz
1700250023.491519,-20.110498428344727,2.792424201965332,17.071516036987305
1700250023.5915189,-20.027746967492657,2.7810072595107513,17.10497029512708
```

## Sample run

Convert each file and look at what comes out:

```python
from kuration import import_dataset, iter_shards

for ending in ["csv", "jsonl", "parquet", "npz", "h5"]:
    import_dataset(f"flight.{ending}", f"converted/{ending}")
    data = next(iter(iter_shards(f"converted/{ending}")))
    same = np.array_equal(data["tx"], columns["tx"])
    print(f"{ending:<8}{len(data['tx'])} rows  positions unchanged: {same}  columns: {sorted(data)}")
```

```text
csv     111 rows  positions unchanged: True  columns: ['_present', 'tx', 'ty', 'tz']
jsonl   111 rows  positions unchanged: True  columns: ['_present', 'tx', 'ty', 'tz']
parquet 111 rows  positions unchanged: True  columns: ['_present', 'tx', 'ty', 'tz']
npz     111 rows  positions unchanged: True  columns: ['timestamp', 'tx', 'ty', 'tz']
h5      111 rows  positions unchanged: True  columns: ['timestamp', 'tx', 'ty', 'tz']
```

Every format gives the same 111 positions. The other columns depend on the kind of file:

| | Tables: CSV, JSON Lines, Parquet | Arrays: NPZ, HDF5, Zarr |
|---|---|---|
| Positions | Kept exactly | Kept exactly |
| Time column | **Removed** | Kept |
| Sample rate | Worked out from the times | **Not worked out.** You must supply it |
| `_present` | Added | Not added |
| Text, such as `grass` | Changed to number codes, with the key in `config.json` | Not covered here |

`_present` says whether the drone was in the recording at that moment.

### Before and after

The converted file holds one list for each column:

```python
data = next(iter(iter_shards("converted/csv")))
for name in ["tx", "ty", "tz", "_present"]:
    print(name, data[name].dtype, data[name][:2].tolist())
```

```text
tx float64 [-20.110498428344727, -20.027746967492657]
ty float64 [2.792424201965332, 2.7810072595107513]
tz float64 [17.071516036987305, 17.10497029512708]
_present bool [True, True]
```

`float64` means a number with decimals. `bool` means true or false.

### The same formats with `input()`

`input()` also reads the JSON file. It shows the same split between tables and arrays:

```python
for ending in ["csv", "jsonl", "json", "parquet", "npz", "h5"]:
    schema = input(f"flight.{ending}").describe()["schema"]
    rate = schema.get("sample_hz")
    print(f"{ending:<8}samples per second: {round(rate, 2) if rate else 'unknown'}")
```

```text
csv     samples per second: 10.0
jsonl   samples per second: 10.0
json    samples per second: 10.0
parquet samples per second: 10.0
npz     samples per second: unknown
h5      samples per second: unknown
```

For NPZ, HDF5 and Zarr, supply the rate yourself: `input("flight.npz", hz=10)`.

### Video

A video becomes a block of pixels. Ten frames of a 64 by 64 video have the shape `(10, 64, 64, 3)`: 10 frames, 64 rows, 64 columns and 3 colors. Frames are saved only if you ask for them; see [Final outputs](final-outputs.md#save-video-frames).

## Common problems

**The times are gone.** Converting a table removes the time column without a warning. Uneven gaps are lost: rows at 0, 1, 5 and 6 seconds come out as four rows with no sign of the gap. If your recording has gaps, copy the times into a second column with another name, such as `recorded_at`.

**`no registered input adapter recognized`.** `kur-import` can't read this format. Check the table above. For `.json`, use `input()` or save the file as `.jsonl`.

**A folder of CSV files is refused.** Pass the files instead of the folder: `kur-import clips/*.csv --out converted_all`.

Next: [Measured criteria](measured-criteria.md)
