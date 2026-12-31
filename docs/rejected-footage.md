# 4. Rejected footage

## What happens

A window can be left out for four reasons:

| Reason | Example | Does Kuration tell you? |
|---|---|---|
| It fails a limit | Speed is 0.6 and the limit is 1.5 | Not by name in `review()` |
| You asked for fewer windows | `n=2` keeps only the best two | The count only |
| The recording can't be read | A cell says `oops` where a number should be | Yes, in `result.errors` |
| It is shorter than one window | A 2-second recording with 4-second windows | **No message** |

The original recordings are never changed or deleted.

## The code

Compare all the windows with the ones that were kept:

```python
kept = {(window.source_id, window.start_idx) for window in result.selected}

for window in windows:
    status = "kept" if (window.source_id, window.start_idx) in kept else "REJECTED"
    seconds = f"{window.start_idx // 10}-{window.end_idx // 10} s"
    print(f"flight {flight(window)}  {seconds:<7} speed {window.features['speed']:.1f}  {status}")

print(f"{len(result.selected)} of {len(result.all_segments)} windows kept")
```

## Sample run

```text
flight A  0-4 s   speed 0.6  REJECTED
flight A  4-8 s   speed 0.8  REJECTED
flight A  8-12 s  speed 0.9  REJECTED
flight B  0-4 s   speed 1.2  REJECTED
flight B  4-8 s   speed 1.1  REJECTED
flight B  8-12 s  speed 1.0  REJECTED
flight C  0-4 s   speed 1.3  REJECTED
flight C  4-8 s   speed 1.9  kept
flight D  0-4 s   speed 3.7  kept
flight D  4-8 s   speed 4.5  kept
flight D  8-12 s  speed 4.6  kept
4 of 11 windows kept
```

Flights A and B never reach 1.5, so they are rejected completely. Flight C starts too slowly and then speeds up, so only its second window is kept.

### Don't rely on `review()` for this

```python
print(plan.review().render())
```

```text
selection: 4/4 (100.0%)
method: top-k
coverage: 2 sources; 0 occupied bins
metric speed: mean 3.71 -> 3.71 (delta ...)
```

It says 100% because it counts only the windows that passed the limit. The seven rejected windows are not mentioned. Use the comparison above until this is fixed.

### Recordings that can't be read

By default, Kuration skips a broken recording and carries on. Here one file has a word where a number should be, and another is too short:

```python
Path("problems").mkdir(exist_ok=True)
good = read_text(flights["D"]).splitlines()
Path("problems/good.csv").write_text("\n".join(good))
Path("problems/short.csv").write_text("\n".join(good[:21]))
Path("problems/broken.csv").write_text("\n".join(good[:5] + ["1700272172.5,oops,0.0,0.0"] + good[6:]))

checked = (
    input(["problems/good.csv", "problems/short.csv", "problems/broken.csv"])
    .as_position("position", dims=["tx", "ty", "tz"])
    .window(4, unit="seconds")
    .measure("speed", "mean", of="position", map="speed")
    .sample("top-k", n=100, weights={"speed": 1.0})
    .collect()
)
print("windows from:", sorted({window.source_id for window in checked.all_segments}))
for error in checked.errors:
    print("skipped:", error["source"], "-", error["message"])
```

```text
windows from: ['problems/good.csv']
skipped: problems/broken.csv - could not convert string to float: 'oops'
```

`broken.csv` is reported. `short.csv` is missing from both lines, because it never produced a window.

To stop at the first broken file instead, add `.options(mode="strict")` before `.collect()`.

## Common problems

**A recording is missing from the results.** Check `result.errors` first. If it isn't there, the recording is probably shorter than one window.

**The end of a recording is missing.** Leftover time that doesn't fill a window is dropped. Flight C lasts 11 seconds, so two 4-second windows fit and the last 3 seconds are lost. Shorter windows lose less.

**`selection is empty`.** Every window was rejected, so there is nothing to save. Print the measurements as shown above, then lower the limit.

Next: [Final outputs](final-outputs.md)
