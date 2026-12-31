# Kuration SDK guide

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

- **[Features](features.md)** lists everything Kuration can do.
- **[Sources and formats](sources.md)** lists the websites and file types it can read.

Then follow a walkthrough. Each one uses real, public data and shows the real output:

| Walkthrough | The data | What you learn |
|---|---|---|
| [1. Electricity](electricity.md) | Two years of hourly readings in one table | The basics, and the same table in six file formats |
| [2. People](people.md) | 25 recordings of people walking, sitting and falling | Many files, labels, rare events, and training and test sets |
| [3. Counter-Strike](counter-strike.md) | One minute of gameplay video with position and key presses | Video, speed, your own file format, and checking that the data agrees with itself |

New to Kuration? Start with Electricity. It is the simplest.

## Look something up

- **[Everything else](more.md):** bigger jobs, live cameras and ready-made examples.
- **[Options](options.md):** every setting for measuring, choosing and saving.
- **[Settings files and commands](settings-files.md):** run a job without writing Python.
- **[Gameplay checks](gameplay.md):** key presses, camera paths and walls.
- **[Write your own add-ons](add-ons.md):** add a step, a measurement or a file format.
- **[Error messages](problems.md):** what went wrong and how to fix it.
- **[Function list](functions.md):** every function in the code.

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
