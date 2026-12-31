# Kuration SDK guide

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: **Guide home**, [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

Kuration takes raw recordings, keeps the parts worth training on, and saves them as files a model can load.

It works on anything recorded over time: sensor readings, positions, key presses and video.

## The five steps

Every walkthrough follows the same steps:

1. **Sources:** pull in recordings from your computer or the internet.
2. **Conversion:** turn every file format into one common format.
3. **Measured criteria:** cut the recordings into short pieces, called windows, and measure each one.
4. **Rejected footage:** drop the pieces that fail your limits, and choose among the rest.
5. **Final outputs:** save the pieces you kept.

## Where to go

To see what Kuration can do, read [Features](features.md). To learn how to use it, follow a walkthrough. Each one uses real, public data and shows the real output:

| Walkthrough | The data | What you learn |
|---|---|---|
| [1. Electricity](electricity.md) | Two years of hourly readings in one table | The basics, and the same table in six file formats |
| [2. People](people.md) | 25 recordings of people walking, sitting and falling | Many files, labels, rare events, and training and test sets |
| [3. Counter-Strike](counter-strike.md) | One minute of gameplay video with position and key presses | Video, speed, your own file format, and checking that the data agrees with itself |

New to Kuration? Start with Electricity. It is the simplest.

## Use your own files

This example works on a folder of CSV files. It keeps the 5-second pieces where the speed changes most.

**1. Clean up your files.** Exported files often have names with spaces, or blank cells, and Kuration can't read either. [Fix those first](sources.md#clean-up-your-files).

**2. Measure.** Change the folder, the time column and the column to measure:

```py
from kuration import input

pieces = (
    input("my_recordings/*.csv", time="time")
    .window(5, unit="seconds")
    .measure("change", "std", of="speed")
)
change = pieces.report()["metrics"]["change"]
print(change["min"], change["mean"], change["max"])
```

This expects times in seconds. If yours are dates, add the number of rows per second, such as `hz=10`. Make the window long enough to hold one thing you care about, such as one fall or one turn.

**3. Choose and save.** Pick a limit between the lowest and highest values you saw, and put it in place of `0.5`:

```py
kept = (
    pieces
    .filter("change", ">=", 0.5)
    .split(test=0.2)
    .sample("top-k", n=20, weights={"change": 1.0})
)
print(kept.output("training_data", shard_length=50)["results"])
```

- `split(test=0.2)` sets a fifth of the recordings aside for testing.
- `n=20` is the most pieces to keep.
- `shard_length=50` is the number of rows in each saved file. Here that is 5 seconds at 10 rows per second.
- To run it again, use a new folder name, or add `force=True` to replace the old one.

**4. Check the result.** If `sources_skipped` isn't 0, some recordings [couldn't be read](people.md#recordings-that-cant-be-read). Recordings shorter than one window are left out too, but **they aren't counted there**.

## Words used in this guide

| Word | Meaning |
|---|---|
| Recording | One file, or one continuous run of data |
| Window | A short piece of a recording |
| Sample rate, `hz` | How many rows there are per second |
| Label or tag | A word that says what is happening, such as `walking` |
| `NaN` | "Not a number". It marks a missing reading |
| Schema | A description of your columns |
| Shard | One of the data files Kuration saves |

## Install

You need Python 3.11 or newer.

```bash
pip install kuration-sdk
```

Some features need an optional part, written in brackets, such as `pip install "kuration-sdk[video]"`. Each walkthrough lists what it needs.

| Optional part | What it adds |
|---|---|
| `parquet`, `array`, `zarr` | Parquet, HDF5 and Zarr files |
| `hf`, `s3`, `gcs`, `azure`, `cloud` | Files from Hugging Face, Amazon, Google, Azure and web links |
| `video` | Video files and live cameras |
| `methods` | Choosing by similarity, and removing near-copies and oddities |
| `torch` | Loading into PyTorch |
| `stats` | Charts |
| `yaml` | Settings files written in YAML |
| `cli` | A stricter check for settings files: `kur-validate --json-schema` |
| `scale` | A limit on memory use |
| `ray` | Spreading work over many computers |
| `pixel-shift`, `action-state`, `collision`, `slam`, `slam-viz` | One gameplay feature each |
| `gameplay` | All the gameplay features |
| `all` | Everything |

## Get help

[Ask a question or report a problem](https://github.com/aintropy-ai/kuration-sdk/issues) on GitHub. For a security problem, follow the [security page](https://github.com/aintropy-ai/kuration-sdk/blob/main/SECURITY.md) instead.
