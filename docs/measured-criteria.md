# 3. Measured criteria

## What happens

Kuration cuts each recording into short pieces called windows. It measures each window, and you set limits on those measurements.

Our four flights last 11 to 15 seconds. Cutting them into 4-second windows gives 11 full windows.

## The code

```python
measured = (
    recordings
    .as_position("position", dims=["tx", "ty", "tz"])
    .window(4, unit="seconds")
    .measure("speed", "mean", of="position", map="speed")
)
rule = measured.filter("speed", ">=", 1.5)
```

Line by line:

1. `recordings` is the four flights from [Sources](sources.md).
2. `.as_position(...)` says that `tx`, `ty` and `tz` together are a position. Kuration can't guess this, and speed needs it.
3. `.window(...)` cuts the flights into 4-second windows.
4. `.measure(...)` works out the average speed in each window. The first `"speed"` is a name you choose. `map="speed"` is the built-in calculation.
5. `.filter(...)` sets the limit: keep windows with a speed of 1.5 or more.

## Sample run

Nothing has run yet. `.sample()` says how many windows you want at most, and `.collect()` does the work.

```python
plan = rule.sample("top-k", n=100, weights={"speed": 1.0})
result = plan.collect()

names = {Path(location).stem: name for name, location in flights.items()}

def flight(window):
    return names[Path(window.source_id).stem]

windows = sorted(result.all_segments, key=lambda window: (flight(window), window.start_idx))
for window in windows:
    seconds = f"{window.start_idx // 10}-{window.end_idx // 10} s"
    print(f"flight {flight(window)}  {seconds:<7} speed {window.features['speed']:.1f}")
```

```text
flight A  0-4 s   speed 0.6
flight A  4-8 s   speed 0.8
flight A  8-12 s  speed 0.9
flight B  0-4 s   speed 1.2
flight B  4-8 s   speed 1.1
flight B  8-12 s  speed 1.0
flight C  0-4 s   speed 1.3
flight C  4-8 s   speed 1.9
flight D  0-4 s   speed 3.7
flight D  4-8 s   speed 4.5
flight D  8-12 s  speed 4.6
```

`"top-k"` puts the windows with the highest speed first. `n=100` is more than we have, so only the speed limit removes anything here.

### What you can measure

A measurement has two parts. First, an optional calculation turns the raw values into something useful:

| `map=` | What it gives you | What it needs |
|---|---|---|
| `"speed"` | How fast a position changes | A position and a sample rate |
| `"angle_delta"` | How much an angle turns at each step | An angle, set with `.as_angular()` |
| `"delta"` | The change at each step | Numbers |
| `"abs"` | The size of the number, ignoring minus signs | Numbers |
| `"bit:NAME"` | Whether one button or flag is on | A set of flags, set with `.as_bitmask()` |

Then one summary turns the whole window into a single number:

| Summary | What it gives you |
|---|---|
| `"mean"`, `"min"`, `"max"`, `"sum"` | Average, lowest, highest, total |
| `"p95"` | The value that 95% of the window is at or below. Any number works, such as `"p50"` |
| `"std"`, `"var"` | How much the values spread out |
| `"rate"` | The share of values that aren't zero |
| `"jerk"` | The average change from one value to the next |
| `"count"`, `"nunique"`, `"entropy"` | How many values, how many different values, how mixed they are |

Text columns work only with `"count"`, `"nunique"` and `"entropy"`.

If nothing fits, pass your own Python function. It receives one window and returns one number:

```python
custom = measured.measure("rows", lambda window: float(window.T))
```

Limits can use `>`, `>=`, `<`, `<=`, `==` and `!=`. If you add several, a window must pass all of them.

## Common problems

**`map 'speed' requires a 'position' vector source`.** Add `.as_position(...)` before measuring.

**`map 'speed' requires schema.sample_hz`.** Kuration couldn't work out how often the data was recorded. Pass it yourself, for example `input("flight.npz", hz=10)`.

**`unknown map 'velocity'`.** The name isn't built in. Use one from the table above. `kur-list` does not show these names yet.

Next: [Rejected footage](rejected-footage.md)
