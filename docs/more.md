# Everything else

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), **Everything else**, [Error messages](problems.md), [Function list](functions.md)

</div>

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

In a script, put your code under `if __name__ == "__main__":`. Each worker starts by opening your script again, and without that line you can get an error (`BrokenProcessPool`).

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

The first `.output()` saves everything, so here the second one has nothing left to make. `hours=` saves whole recordings, unless you add `span_seconds=`. This table is a single recording, so all of it is saved: 725 full days and one part day.

You can only continue the same job. If you change a setting, Kuration refuses. Use a new folder instead.

`kur-checkpoint list long_job/.kuration/checkpoints` shows saved progress.

### Recordings too big for memory

Add `.options(streaming=True)`. Kuration then reads each recording a little at a time. It works with CSV, JSON Lines, Parquet, HDF5 and Zarr files, but not NPZ.

## Live cameras

```py
input("rtsp://camera/stream", duration=60)
```

This records the camera for 60 seconds to a video file, then reads the file. It needs `kuration-sdk[video]`. **We haven't run this example**, because it needs a camera.

- **To keep the video,** add `record_to="recordings"`. Otherwise it is deleted when Python closes.
- **For several cameras at once,** give a list: `input([camera_1, camera_2], duration=60)`.
- **To record without choosing anything,** use `record_stream("rtsp://camera/stream", "door.mp4", duration=60)`.
- `record_stream()` also takes `transport="udp"`, which has less delay, and `timeout=10`, the seconds to wait for the camera.
- Sound isn't recorded.
- If a camera stops partway, you keep what was recorded, with a warning. If it never answers, you get an error.
- If a password in the link has a special character, write it as a code: `@` is `%40`, `#` is `%23` and `/` is `%2F`.

## Ready-made examples

The SDK comes with scripts you can run and change. Most of them make their own small data, so there is nothing to download:

| Script | What it shows |
|---|---|
| [`quickstart.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/quickstart.py) | The shortest complete job |
| [`03_compare_strategies.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/03_compare_strategies.py) | Comparing several ways of choosing |
| [`05_custom_operators.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/05_custom_operators.py) | Writing add-ons |
| [`07_action_state_consistency.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/07_action_state_consistency.py) | Checking key presses against the picture |
| [`public_data`](https://github.com/aintropy-ai/kuration-sdk/tree/main/examples/public_data) | The three datasets from the walkthroughs, and a fourth |

## Upgrading

Kuration is still before version 1.0, so some things change between versions. The [changelog](https://github.com/aintropy-ai/kuration-sdk/blob/main/CHANGELOG.md) lists what changed. `kur-migrate` updates old settings files.

Next: [Options](options.md)
