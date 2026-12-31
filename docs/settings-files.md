# Settings files and commands

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), **Settings files and commands**, [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

You can write a job in a file and run it from the command line. That is handy for repeating a job, or running it on another computer.

## The quick way

If your files are [clean](sources.md#clean-up-your-files), you don't need Python. `kur-init` looks at them and writes a starting job:

```sh
kur-init my_recordings/*.csv --out job.json --window 50 --time time --hz 10 \
    --dataset-out training_data --train-hours 0.02
```

- `--window` is in rows, so 50 rows at 10 per second is 5 seconds.
- `--train-hours` is how much to keep. 0.02 hours is 72 seconds.

**Now open `job.json` and check what it measures.** `kur-init` picks the average of your first number column, which may not be what you want. Under `define`, change `source` to your column, and `reduce` to the measurement, such as `std`. Leave the measurement's name alone, because `binning` uses it too.

`kur-init` sets up an even mix from low to high. To keep the highest scores instead, remove `binning`, and change `selection` to `{"method": "top-k", "weights": {"speed_mean": 1.0}}`. Use your own measurement's name, which is under `define`.

Then check the job, run it, and look at what was saved:

```sh
kur-validate job.json --check-sources
kur-curate job.json --quiet
kur-inspect training_data
```

## A complete example

This one is written by hand, so you can see every part. First, a table to use:

```python
from pathlib import Path
from kuration import read_text

link = ("https://raw.githubusercontent.com/zhouhaoyi/ETDataset/"
        "main/ETT-small/ETTh1.csv")
Path("power.csv").write_text(read_text(link))
```

This job keeps the days with the biggest temperature swings, about 240 hours (10 days) in all:

```python
Path("job.json").write_text("""{
  "schema": {"name": "power", "entity_axis": "entity",
             "sample_hz": 0.0002777777777777778,
             "fields": {"HUFL": {"kind": "scalar"}, "OT": {"kind": "scalar"}}},
  "adapter": {"type": "timeseries", "time_column": "date",
              "fields": {"HUFL": "HUFL", "OT": "OT"}},
  "sources": ["power.csv"],
  "segmenter": {"window": 24, "stride": 24},
  "strategy": {
    "define": {"swing": {"source": "entity.OT", "reduce": "std"}},
    "selection": {"method": "top-k", "weights": {"swing": 1.0},
                  "predicates": [{"metric": "swing", "op": ">=", "value": 2.0}]}},
  "output_preset": {"name": "numpy-timeseries", "shard_length": 24},
  "train_hours": 240, "span_steps": 24, "out": "from_a_file"
}""")
```

`sample_hz` is 1/3600, one row an hour. A settings file can't hold a fraction, so write the number out in full.

Check the file, then run it:

```bash
kur-validate job.json --check-sources
```

```text
OK: kind=curate  schema=power  sources=1✓ (exist + column maps)
```

`OK` confirms the settings file is valid, `power.csv` exists, and its columns match.

```bash
kur-curate job.json --quiet
```

```python
from kuration import iter_shards
print(len(list(iter_shards("from_a_file"))), "days saved")
```

```text
10 days saved
```

**A settings file can ask for hours, but not for a number of windows.** For a number of windows, use Python.

## What goes in the file

### Every job

| Field | Meaning | Normally |
|---|---|---|
| `schema` | The columns and what they mean, or the name of a file that says so. `kur-infer` can write it | Required |
| `adapter` | How to read the files. `type` is `timeseries` (CSV or Parquet), `jsonl`, `npz`, `hdf5`, `zarr`, `parquet-dataset`, `huggingface` or `curated` (a saved Kuration dataset) | Required |
| `sources` | A list of files. **Write out each name. `*` doesn't work here** | Required for most types |
| `segmenter` | `window`, `stride`, and `unit` (`steps` or `seconds`) | `window` and `stride` are required |
| `strategy` | What to measure and choose. See below | Required |
| `seed` | The same number gives the same random picks | 0 |
| `workers`, `executor`, `on_error`, `mode`, `streaming` | The same as in [`.options()`](options.md#settings-for-the-whole-run) | The same |
| `plugins` | Your own [add-ons](add-ons.md) to load first, as a list of Python modules | None |

### Jobs that save data

| Field | Meaning | Normally |
|---|---|---|
| `train_hours` | How many hours to keep | Required |
| `test_hours` | How many hours for testing | 0 |
| `out` | The folder to save in | Required |
| `output` or `output_preset` | What to save. `output` takes the same settings as `spec=` in [`.output()`](options.md#save). `output_preset` is a ready-made choice | One is required |
| `span_steps` or `span_seconds` | Save stretches of this length instead of whole recordings | Whole recordings |
| `clip_aggregate` | How the scores of several windows become one score for a longer stretch: `max`, `min` or `mean` | `max` |
| `resume`, `force` | Continue a stopped job, or replace an old one. Not both | `false` |
| `memory_budget`, `batch_size`, `max_in_flight`, `checkpoint_dir`, `spill_dir` | The same as in `.options()` | The same |
| `context`, `on_hook_error` | A note to pass to your [after-save function](add-ons.md#something-to-do-after-saving), and whether to `raise` an error or `warn` if it fails | None, and as you set it |

### Inside `strategy`

| Field | Same as in Python |
|---|---|
| `define` | `.measure()`. Each name has a `source`, a `reduce`, and optionally `map`, `filter` and `scope` |
| `binning` | `.bin()`: `{"axes": [{"metric": "swing", "bins": 4}]}` |
| `selection` | `.sample()`: `method`, `weights`, `normalize` and `target`. `predicates` are your limits. `group_cap` is accepted but **doesn't limit any group**, because a settings file can't name the groups. Use Python for that |
| `feature_space` | The measurements to compare windows by |
| `filters` | `.filter("dedup")` or `.filter("anomaly")`: `[{"type": "dedup"}]` |
| `tags` | `.tag()` |
| `scorers` | `.score()`: `[{"name": "...", "as": "the name of the result"}]` |

In `source`, put the entity column's name before the column, such as `sensor.z`. If there is no entity column, write `entity.OT`, and put `"entity_axis": "entity"` in the schema.

`kur-validate --print-schema` prints the full list of fields in a form that code editors can use to suggest and check them.

### Comparing several ways of choosing

Use `arms` instead of `strategy`, and `target_size` for how many windows each one picks. `baseline` is the one the others are compared with:

```json
"arms": [{"name": "even", "strategy": {...}}, {"name": "top", "strategy": {...}}],
"baseline": "even",
"target_size": 100
```

Run it with `kur-experiment job.json`. For each measurement, you see how far it moved from the baseline: 0 is identical and 1 is completely different.

### YAML instead of JSON

YAML is another way to write the same file, with less punctuation. Name the file `.yaml` or `.yml` and install `kuration-sdk[yaml]`. Shortcuts such as `*name`, repeated fields, `.inf` and `.nan` aren't allowed.

**Warning: settings files can load code.** The `plugins` field runs Python code. Read a settings file from someone else before you run it.

## Commands

Add `--help` to any command to see everything it can do. `kur curate` is the same as `kur-curate`.

| Command | What it does | Useful options |
|---|---|---|
| `kur-infer FILE` | Shows what Kuration works out about a file | `--out`, `--time`, `--entity`, `--hz`, `--kinds` |
| `kur-init FILES --out job.json` | Writes a starting settings file. It groups by the first number column, so change that to something useful | `--window` (64), `--train-hours` (1), `--dataset-out` (`curated`) |
| `kur-validate job.json` | Checks a settings file | `--check-sources` also checks the data files |
| `kur-explain job.json` | Describes what will happen, with warnings, and saves nothing | `--json` |
| `kur-preview job.json` | Shows a small sample of the input data: columns, ranges and missing values | `--max-sources` (3), `--max-ticks` (10,000) |
| `kur-curate job.json` | Runs it | `--force`, `--quiet`, `--review` |
| `kur-experiment job.json` | Compares several ways of choosing | `--out result.json` |
| `kur-report job.json` | Measures everything and chooses nothing | |
| `kur-import FILES --out DIR` | Converts everything and rejects nothing | `--time`, `--entity`, `--hz`, `--container` (`npz`), `--shard-length` (one file per recording) |
| `kur-inspect DIR` | Shows what a saved dataset holds | `--verify` opens every file |
| `kur-stats DIR` | Summarizes the values | `--html FILE`, `--no-content` is quicker |
| `kur-check DIR` | Tests a saved dataset | `--policy rules.json`, `--analyzer NAME`, `--analyzer-config FILE`, `--analyzer-options FILE` |
| `kur-diff A B` | Compares two saved datasets | `--verify` |
| `kur-export DIR --out DIR2` | Copies a saved dataset out as plain files | `--format` `npz`, `npy` or `parquet`; `--split`; `--modalities a,b` |
| `kur-hub-export owner/name --out DIR` | Prepares a job for a [robot dataset on Hugging Face](sources.md#hugging-face-datasets) | `--window` (64), `--train-hours` (1) |
| `kur-list KIND` | Lists installed parts: `adapters`, `analyzers`, `containers`, `encoders`, `filters`, `methods`, `metrics`, `operators`, `presets`, `publish-hooks`, `scorers` or `transforms` | |
| `kur-describe KIND NAME` | Explains one part. Use its full name, such as `aintropy/pixel-shift` | |
| `kur-checkpoint list DIR` | Shows saved progress. Point it at `.kuration/checkpoints` inside your saved folder | `verify`, or `clear --yes` |
| `kur-migrate job.json` | Updates an old settings file. JSON only | |
| `kur-plugin-check MODULE` | Tests your add-ons | |
| `kur-slam` | Works out a [camera's path](gameplay.md#camera-path) from video | |

- `--html FILE` on `kur-preview`, `kur-inspect`, `kur-stats`, `kur-diff` and `kur-check` saves the result as a web page. `--json` gives a form that other programs can read.
- `--debug` shows the full error.
- If you call these from a script: 0 means it worked, 1 means an error, and 2 means a check failed.
- To complete commands with the Tab key, run `eval "$(kur completion zsh)"`. `bash` and `fish` work too.
