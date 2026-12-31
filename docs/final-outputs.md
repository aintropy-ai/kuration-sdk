# 5. Final outputs

## What happens

Kuration saves the windows you kept as data files, plus a record of how they were made.

## The code

```python
saved = plan.output("training_data", shard_length=40)
print(dict(saved["results"]))
```

`shard_length=40` puts 40 rows in each file. That is one full window here: 4 seconds at 10 rows a second.

```text
{'shards': 4, 'selected': 4, 'segments_total': 11, 'sources_skipped': 0, 'n_train': 2, 'n_test': 0}
```

There were 11 windows. 4 were kept and saved as 4 files. `n_train` and `n_test` count recordings: the files came from 2 of them, flights C and D.

## Sample run

The folder looks like this:

```
training_data/
  train/                  the data files, one for each kept window
  config.json             the settings used, so you can repeat the run
  dataset_manifest.json   the list of data files, with a checksum for each
  dataset.commit.json     shows that saving finished
  .kuration/              Kuration's own working files
```

A checksum is a short code that changes if the file changes. Kuration uses it to spot damaged files.

Read the files back:

```python
for data, info in iter_shards("training_data", with_meta=True):
    name = names[info["source_id"].split(".csv")[0]]
    position = data["position"]
    print(f"flight {name}  {position.shape}  {position.dtype}  starts at {[round(float(n), 1) for n in position[0]]}")
```

```text
flight C  (40, 3)  float32  starts at [-18.6, 2.9, 17.4]
flight D  (40, 3)  float32  starts at [15.4, 32.2, 7.0]
flight D  (40, 3)  float32  starts at [17.1, 30.8, 6.6]
flight D  (40, 3)  float32  starts at [17.5, 26.4, 6.5]
```

`(40, 3)` means 40 rows with 3 numbers each: `tx`, `ty` and `tz`. Each file also has `_present`, as described in [Conversion](conversion.md).

Your measurements, such as speed, decide what is kept. They are not saved in the data files.

Check the folder from the command line:

```bash
kur-inspect training_data
```

```text
dataset: training_data
container: npz
shards: 4
split train: 4 shards, 160 steps, 16.000s, padding=0 steps
modalities: _present()/bool, position(3,)/float32
skipped sources: 0 (0 recorded errors)
provenance: ...
execution: ...
verification: metadata only; run with --verify to decode every shard
```

### Choose another file type

Files are saved as NumPy `.npz` unless you choose otherwise. Add `container=` to `.output()`:

| `container=` | Good for | Extra install |
|---|---|---|
| `"npz"` | Python and model training | None |
| `"json"` | Reading by eye | None |
| `"parquet"` | Data tools and tables | `kuration-sdk[parquet]` |
| `"hdf5"` | Tools that already use HDF5 | `kuration-sdk[array]` |

### Save video frames

Ask for the frames by name, and give their size and number type:

```python
frames = {"frame": {"dtype": "uint8", "shape": [64, 64, 3], "source": "media:frame"}}
```

Then pass `modalities=frames` to `.output()`. The shape is height, width and 3 colors.

### Load into PyTorch

With `kuration-sdk[torch]` installed, `ShardDataset("training_data", split="train")` from `kuration.core.torch` works with a PyTorch `DataLoader`.

## Common problems

**A text column is missing.** Text is left out by default, because a model can't train on it directly.

**The folder already exists.** Kuration won't write over an earlier run. Use a new folder, or pass `force=True` to replace the old one.

**There is no test data.** Everything goes to `train` unless you ask for a split. Add `.split(test=0.2)` to set aside about 20%. A whole recording always stays on one side.

**The times are missing.** Data files hold evenly spaced rows without times. The sample rate is in `config.json`. See [Conversion](conversion.md#common-problems) for recordings with gaps.
