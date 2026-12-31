# Everything else

These features don't belong to one dataset. The examples reuse the table from [Walkthrough 1](electricity.md).

## Bigger jobs

### Use more of your computer

```python
from kuration import input, read_text
from pathlib import Path

link = ("https://raw.githubusercontent.com/zhouhaoyi/ETDataset/"
        "main/ETT-small/ETTh1.csv")
Path("power.csv").write_text(read_text(link))

days = (
    input("power.csv", time="date", hz=1/3600)
    .window(24)
    .measure("swing", "std", of="OT")
    .bin("swing", bins=4)
)
picked = days.sample("equal", n=60).options(workers=4)
print(picked.output("sixty_days", shard_length=24)["results"]["shards"], "files saved")
```

```text
60 files saved
```

`workers=4` lets Kuration work on four recordings at once. It helps when you have many recordings. With one file, as here, nothing gets faster.

To spread the work over many computers, install `kuration-sdk[ray]` and use `.options(executor="ray")`. Ray is a separate tool that runs Python across machines.

### Continue after a stop

Jobs that ask for `hours=` can be continued. If one stops halfway, run it again with `resume=True`. Kuration checks the files already saved and makes only the missing ones:

```python
long_job = days.sample("equal", hours=240)
long_job.output("long_job", shard_length=24)

again = long_job.options(resume=True).output("long_job", shard_length=24)
print(again["results"]["shards"], "files saved")
```

```text
726 files saved
```

`hours=` saves whole recordings. This table is a single recording, so all of it is saved: 725 full days and one part day.

You can only continue the same job. If you change a setting, Kuration refuses. Use a new folder instead.

`kur-checkpoint` lists, checks and clears saved progress.

### Recordings too big for memory

Add `.options(streaming=True)`. Kuration then reads each recording a little at a time. It works with CSV, JSON Lines, Parquet, HDF5 and Zarr files, but not NPZ.

## Live cameras

```py
input("rtsp://camera/stream", duration=60)
```

This records the camera for 60 seconds to a video file, then reads the file. It needs `kuration-sdk[video]`. **We haven't run this example**, because it needs a camera.

## Your own add-ons

If you repeat the same steps often, give them a name. This makes a new method called `.lively_days()`:

```python
from kuration import register_operator

@register_operator("mine/lively-days", parameters={
    "type": "object",
    "properties": {"at_least": {"type": "number"}},
    "required": ["at_least"],
}, description="Keep days when the temperature moved")
def lively_days(pipeline, *, at_least):
    return (
        pipeline
        .window(24)
        .measure("swing", "std", of="OT")
        .filter("swing", ">=", at_least)
    )

lively = input("power.csv", time="date", hz=1/3600).lively_days(at_least=2.0)
kept = lively.sample("top-k", n=1000, weights={"swing": 1.0}).collect().selected
print(len(kept), "days kept")
```

```text
146 days kept
```

That is the same 146 days as in Walkthrough 1. The SDK's [`05_custom_operators.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/05_custom_operators.py) shows an add-on that calculates something new. If you share add-ons as a package, `kur-plugin-check` tests that Kuration can load them.

## Commands

You can do most jobs from the command line. Add `--help` to any command to see its options.

| Command | What it does |
|---|---|
| `kur-infer` | Shows what Kuration works out about a file |
| `kur-init` | Writes a starting settings file |
| `kur-validate` | Checks a settings file |
| `kur-explain` | Describes what a settings file will do, without reading the data |
| `kur-preview` | Tries a settings file on a small sample |
| `kur-curate` | Runs a settings file |
| `kur-experiment` | Compares several ways of choosing |
| `kur-import` | Converts everything and rejects nothing |
| `kur-inspect` | Shows what a saved dataset holds |
| `kur-stats`, `kur-report` | Summarize a dataset |
| `kur-check` | Tests a saved dataset against your rules |
| `kur-diff` | Compares two saved datasets |
| `kur-export` | Copies a saved dataset out as plain files |
| `kur-hub-export` | Prepares a job for a Hugging Face dataset |
| `kur-list`, `kur-describe` | Show the installed parts, and explain one |
| `kur-checkpoint` | Lists, checks and clears saved progress |
| `kur-migrate` | Updates an old settings file |
| `kur-plugin-check` | Tests your add-ons |
| `kur-slam` | Works out a camera's path from video |

For example, list the ways of choosing pieces:

```bash
kur-list methods
```

```text
cluster-balanced             
dsir                         
facility-location            
filter                       
k-center                     
rare                         
target-distribution          
top-k                        
typical                      
uniform-bins                 
weighted                     
```

| Method | What it picks |
|---|---|
| `top-k` | The highest scores |
| `weighted` | Random pieces, favoring high scores |
| `uniform-bins` | The same number from each group. `"equal"` is a shorter name for it |
| `target-distribution` | A share from each group, which you choose |
| `rare` | Pieces unlike most others |
| `typical` | Pieces most like the others |
| `cluster-balanced` | An even number from each set of similar pieces |
| `k-center` | Pieces as different from each other as possible |
| `facility-location` | A small set that represents everything |
| `dsir` | A random mix, balanced across several measurements at once |
| `filter` | Everything that passes your limits |

Some of these need `kuration-sdk[methods]`.
