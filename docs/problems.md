# Error messages

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), **Error messages**, [Function list](functions.md)

</div>

Find part of your message here. When Kuration skips recordings, add `.options(on_error="raise")` to see the full error.

## Reading files

| Message contains | What went wrong | What to do |
|---|---|---|
| `matched no files` | Nothing has that name | Check the path |
| `cannot infer an adapter` | Kuration doesn't know this file ending | See [File formats](sources.md#file-formats) |
| `mixed source kinds` | One `input()` got several kinds of files | Use one kind at a time |
| `rows are not ordered by` | The rows aren't in time order | Sort by the time column first |
| `duplicate row for entity` | Two rows have the same time | Remove the copies. If the rows come from separate machines or people, [split them into recordings](sources.md#data-already-in-python). Use `entity=` only if they belong together, such as sensors on one person |
| `mixes types` | A column has both numbers and text | For a number column, replace blank cells and words with `nan` (a missing-number marker). For labels, use `kinds={"column": "categorical"}` |
| `could not convert string to float` | A number column has a blank cell or a word further down the file | Replace it with `nan`. See [Clean up your files](sources.md#clean-up-your-files) |
| `non-empty DSL identifier` | A column name has a space or symbol in it | Rename it. See [Clean up your files](sources.md#clean-up-your-files) |
| `ambiguous dict` | You gave a dictionary of pandas tables | Turn each one into rows: `table.to_dict("records")` |
| `not in sample columns` | That isn't the exact name of a column | Copy the name from the file, such as `time="timestamp"` |
| `is all-None in the sample` | The column is empty in the first 200 rows | Look at more rows: `input(..., sample=5000)` |
| `cannot provide bounded-memory streaming` | `streaming=True` doesn't work with NPZ | Use HDF5 or Zarr |

## Measuring

| Message contains | What went wrong | What to do |
|---|---|---|
| `segment pool is EMPTY` | Every recording was skipped, or is shorter than one window | Read the first error it shows, or use a smaller window |
| `unit='seconds' needs the schema's sample_hz` | Kuration doesn't know how often you recorded | Add `hz=` to `input()` |
| `schema already has sample_hz` | The rate was already set or worked out | Remove `.at_rate()`, and use only `input(hz=...)` |
| `needs a scalar stream` | You measured a whole position as if it were one number | Use `map="speed"`, or one part, such as `of="player.position.x"` |
| `requires a 'position' vector source` | The column isn't marked as a position | Add `.as_position()` |
| `not applicable to a numeric stream` | `"nunique"` works only on text | Use `"count"` or `"entropy"` |
| `use ['count', 'entropy', 'nunique']` | You asked for the average of text, or of `True` and `False` | For text, use `"count"`, `"entropy"`, or `"nunique"`. For `True` and `False`, load with `kinds={"column": "scalar"}` |
| `returned non-finite nan` | Your own function returned `NaN` (not a number) | Return `0.0` when there is nothing to measure |
| `already declared` | Two measurements have the same name | Rename one |

## Choosing

| Message contains | What went wrong | What to do |
|---|---|---|
| `is not a declared measure` | A limit or group uses a name you haven't measured | Add `.measure()` first |
| `no selection method resolvable` | You didn't say how to choose | Name a method, or add `weights=` |
| `needs 'feature_space' or binning.axes` | Kuration doesn't know what to compare windows by | Add `feature_space=[...]` |
| `quality gates failed` | The result broke a rule from `.expect()` | Change the rule or the data |
| `workers>1 is not supported for in-memory sources` | The data came from Python, not from files | Save it to files, or use `workers=1` |
| `BrokenProcessPool` | Your script starts itself again for each worker | Put the code under `if __name__ == "__main__":` |

## Video

| Message contains | What went wrong | What to do |
|---|---|---|
| `must be a {source: video} mapping` | `.join_video()` needs to know which video goes with which table | `.join_video({"moves.csv": "game.mp4"}, ...)` |
| `needs a finite non-negative tolerance` | Matching rows to video frames by time needs a maximum allowed time gap | Add `tolerance=0.05`, or use `on="frame_index"` |
| `beyond tolerance` | A row has no frame close enough | Raise `tolerance`, or add `mismatch="drop"` |
| `a live stream needs duration=` | A camera never ends | Say how many seconds to record |

## Saving and loading

| Message contains | What went wrong | What to do |
|---|---|---|
| `selection is empty` | Nothing passed your limits | Loosen them |
| `already contains a committed Kuration dataset` | The folder already holds a saved Kuration dataset | Use a new folder, or `force=True` to replace it |
| `would emit zero shards` | `short_policy="drop"` dropped every output file (called a shard), because all were too short | Lower `shard_length` (the length of each saved file) |
| `would be omitted` | In strict mode, a text column would be left out | [Save it as numbers](people.md#save-the-labels-too), or list the columns you want with `include=` |
| `checksum mismatch` | A saved file was changed or damaged | Save the dataset again |
| `stack expects each tensor to be equal size` | PyTorch got files of different lengths | Choose a `shard_length` that divides the window evenly |
| `source(s) do not exist` | A settings file uses `*` | Write out each file name |

## No message, but something is wrong

- **The best windows are missing.** `group_cap=` with `n=` drops the highest scores first. See [Share the picks between groups](options.md#share-the-picks-between-groups).
- **`group_cap` or `weights` doesn't do anything useful.** `group_cap` needs `.group()`, so it doesn't limit any group in a settings file. `"equal"` ignores `weights`.
- **Every speed is 0.** With your own reader, mark the position in its schema (your description of the columns). See [Walkthrough 3](counter-strike.md#common-problems_1).
- **The times are gone.** Conversion removes them. See [Walkthrough 1](electricity.md#common-problems_1).
- **Recordings are missing.** Broken ones are skipped and listed in `.collect().errors`. Ones shorter than a single window vanish without a message.
- **A rule wasn't checked.** `.output()` ignores `.expect()`. Call `.review()` first. With `hours=`, see [Rules for the result](options.md#rules-for-the-result).
