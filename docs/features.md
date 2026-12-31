# Features

This is everything Kuration can do, grouped by when you use it. The last column shows which walkthrough uses the feature:

- **1:** [Electricity](electricity.md), two years of hourly readings in one table.
- **2:** [People](people.md), 25 recordings of people walking, sitting and falling.
- **3:** [Counter-Strike](counter-strike.md), gameplay video with position and key presses.
- **More:** [Everything else](more.md).

## Bring data in

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Read files | Opens CSV, JSON, JSON Lines, Parquet, NPZ, HDF5, Zarr and MP4 files | `input()` | 1, 2, 3 |
| Read online data | Opens files from Hugging Face, S3, Google Cloud, Azure or a web link | `input()` | 1, 3 |
| Record a live camera | Saves a camera's video for a set time, then reads it | `input("rtsp://...", duration=60)` | More |
| Convert without choosing | Saves a converted copy of everything | `import_dataset()`, `kur-import` | 1 |
| Attach video | Matches video frames to the rows of a table | `.join_video()` | 3 |
| Read your own format | Lets you write a reader for a format Kuration doesn't know | `input(adapter=...)` | 3 |
| Look before you run | Shows the columns, missing values and a few examples | `.preview()`, `.head()`, `.describe()` | 1 |

## Say what the columns mean

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Position | Treats columns such as `x`, `y`, `z` as one position | `.as_position()` | 3 |
| Angle | Treats a column as an angle, so 359° and 1° count as close | `.as_angular()` | 3 |
| Buttons | Reads several on/off buttons stored in one number | `.as_bitmask()` | 3 |
| Sample rate | Sets how many rows there are per second | `.at_rate()`, `input(hz=...)` | 1, 2 |
| Several people or objects | Keeps each one separate within a recording | `input(entity=...)` | 2 |

Kuration doesn't find objects in a video and follow them. Your data must already contain the positions. The one exception is the path of the camera itself, under [Video and gameplay](#video-and-gameplay).

## Measure

Kuration cuts each recording into short pieces called windows with `.window()`, then measures each one with `.measure()`.

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Speed | How fast a position changes | `map="speed"` | 3 |
| Turning | How much an angle changes at each step | `map="angle_delta"` | 3 |
| Change | How much any number changes at each step | `map="delta"` | 1 |
| Size | The number without its minus sign | `map="abs"` | 1 |
| Button use | Whether one button is pressed | `map="bit:NAME"` | 3 |
| Average, lowest, highest, total | One number for the window | `"mean"`, `"min"`, `"max"`, `"sum"` | 1, 2 |
| Spread | How much the values vary | `"std"`, `"var"` | 1, 2 |
| Percentile | The value that, for example, 95% of the window is at or below | `"p95"` | 1 |
| How often | The share of values that aren't zero | `"rate"` | 3 |
| Jerkiness | The average size of the change from one value to the next | `"jerk"` | 3 |
| Variety of values | How many values, how many different ones, how mixed | `"count"`, `"nunique"`, `"entropy"` | 2 |
| Your own measurement | Runs your Python function on each window. It runs only if a limit or ranking uses it | `.measure("name", function)` | 2 |

## Choose what to keep

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Set a limit | Keeps only windows that pass, such as speed of at least 1.5 | `.filter()` | 1 |
| Highest first | Keeps the windows with the highest scores | `.sample("top-k")` | 1 |
| Even spread | Picks equally from low, middle and high values | `.bin()`, `.sample("equal")`, `.balanced_selector()` | 1, 2 |
| Random, with a preference | Picks at random, but favors higher scores | `.sample("weighted")` | 2 |
| Rare events | Favors windows where a number column, such as an alarm, is often not zero | `.rare_event_coverage()` | 2 |
| Keep every label | Makes sure no label, such as "falling", is left out | `.tag(min_frac=...)` | 2 |
| Variety | Avoids keeping many windows that are alike | `.diverse_subset()` | 2 |
| Other ways to pick | Picks by similarity, or to match a mix you describe | `kur-list methods` | More |
| Remove near-copies | Drops windows that are almost the same | `.filter("dedup")` | 2 |
| Remove oddities | Drops windows that look unlike the rest | `.filter("anomaly")` | 1 |
| A number of windows | Stops at a count | `.sample(n=...)` | 1 |
| A number of hours | Stops once it has enough recording time. Saves whole recordings, not windows | `.sample(hours=...)` | 2 |
| Training and test sets | Sets some whole recordings aside for testing | `.split()`, `.group()` | 2 |

## Check the result

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Review | Compares what was kept with what passed your limits | `.review()` | 1 |
| Statistics | Summarizes the data before or after choosing | `.stats()`, `.report()` | 1 |
| Quality rules | Fails the check if the result breaks a rule you set | `.expect()`, `.check()` | 2 |
| Compare methods | Tries several ways of choosing on the same data | `.experiment()` | 2 |
| Leaks between sets | Checks that training and test recordings don't overlap | `kuration/split-leakage` | 2 |

## Save and load

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Save | Writes NPZ, JSON, Parquet or HDF5 files | `.output()` | 1, 2, 3 |
| Read back | Opens the saved files in Python | `iter_shards()` | 1 |
| Load into PyTorch | Feeds the saved files to a PyTorch model | `ShardDataset` | 3 |
| Inspect and compare | Shows what a saved dataset holds, or how two differ | `kur-inspect`, `kur-diff` | 1 |

## Video and gameplay

These need `import kuration.gameplay`. The first three were built for Counter-Strike recordings.

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Movement between frames | Measures how far the picture moves after each key press or mouse move | `.pixel_shift()` | 3 |
| Key presses match the picture | Flags moments when the picture doesn't move the way the key press should make it move | `.score()`, `.action_state_consistency()` | 3 |
| Wall collisions | Finds when the player runs into a wall. Needs the game's map file | `.collision()`, `.collision_directional()` | 3 |
| Camera path | Works out where the camera went, using only the video. Needs an AI model download | `slam_reconstruct()`, `kur-slam` | 3 |

## Run bigger jobs

| Feature | What it does | Name in the code | Walkthrough |
|---|---|---|---|
| Settings file | Runs a job saved in a JSON or YAML file | `kur-curate`, `kur-init`, `kur-validate` | 2 |
| Several workers | Uses more of your computer, or many computers through a tool called Ray | `.options(workers=...)`, `.options(executor="ray")` | More |
| Continue after a stop | Picks up a stopped run where it left off. For jobs that ask for hours | `.options(resume=True)`, `kur-checkpoint` | More |
| Your own add-ons | Adds your own steps, readers and measurements for others to reuse | `register_operator`, `kur-plugin-check` | More |
| List what's installed | Shows the available parts. Built-in calculations such as speed are not listed yet | `kur-list`, `kur-describe` | More |
