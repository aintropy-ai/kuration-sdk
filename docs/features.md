# Features

This is everything Kuration can do, grouped by when you use it. The last column shows where to read about it:

- **1:** [Electricity](electricity.md), two years of hourly readings in one table.
- **2:** [People](people.md), 25 recordings of people walking, sitting and falling.
- **3:** [Counter-Strike](counter-strike.md), gameplay video with position and key presses.
- **More:** [Everything else](more.md).
- **Options:** [Options](options.md), with every setting for measuring, choosing and saving.
- **Files:** [Settings files and commands](settings-files.md).
- **Game:** [Gameplay checks](gameplay.md).
- **Add-ons:** [Write your own add-ons](add-ons.md).
- **Sources:** [Sources and formats](sources.md).

## Bring data in

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Read files | Opens CSV, JSON, JSON Lines, Parquet, NPZ, HDF5, Zarr and MP4 files | `input()` | 1, 2, 3, Sources |
| Read online data | Opens files from Hugging Face, S3, Google Cloud, Azure or a web link | `input()` | 1, Sources |
| Read a Hugging Face dataset by name | Opens a whole dataset instead of one file | `HuggingFaceAdapter` | Sources |
| Read data already in Python | Takes lists of rows or pandas tables | `input(rows)` | Sources |
| Start again from saved datasets | Combines datasets you made earlier and chooses again | `CuratedDatasetAdapter` | Options |
| Record a live camera | Records a camera for a set time, then reads the video | `input("rtsp://...", duration=60)` | More |
| Convert without choosing | Saves a converted copy of everything | `import_dataset()`, `kur-import` | 1 |
| Attach video | Matches video frames to the rows of a table | `.join_video()` | 3 |
| Read your own format | Lets you write a reader for a format Kuration doesn't know | `input(adapter=...)` | 3 |
| Look before you run | Shows the columns, missing values and a few examples | `.preview()`, `.head()`, `.describe()` | 1 |
| Check the plan | Says what a job will do, with warnings, and saves nothing | `.explain()`, `.output(dry_run=True)` | 1 |

## Say what the columns mean

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Position | Treats columns such as `x`, `y`, `z` as one position | `.as_position()` | 3 |
| Angle | Treats a column as an angle, so 359° and 1° count as close | `.as_angular()` | 3 |
| Buttons | Reads several on/off buttons stored in one number | `.as_bitmask()` | 3 |
| Sample rate | Sets how many rows there are per second | `input(hz=...)`, `.at_rate()` | 1, 2 |
| Several people or objects | Tells them apart within a recording | `input(entity=...)` | 2 |
| Ignore impossible jumps | Leaves out any step faster than a limit you set | `max_rate` | Options |

Kuration doesn't find objects in a video and follow them. Your data must already contain the positions. The one exception is the path of the camera itself, under [Video and gameplay](#video-and-gameplay).

## Measure

Kuration cuts each recording into short pieces called windows with `.window()`, then measures each one with `.measure()`.

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Overlapping windows | Starts a new window before the last one ends | `.window(24, stride=12)` | 1 |
| Speed | How fast a position changes | `map="speed"` | 3 |
| Turning | How much an angle changes at each step | `map="angle_delta"` | 3 |
| Change | How much any number changes at each step | `map="delta"` | 1 |
| Size | The number without its minus sign | `map="abs"` | 1 |
| Button use | Whether one button is pressed | `map="bit:NAME"` | 3 |
| Average, lowest, highest, total | One number for the window | `"mean"`, `"min"`, `"max"`, `"sum"` | 1, Options |
| Spread | How much the values vary | `"std"`, `"var"` | 1, 2 |
| Each person or object separately | Measures each one, then takes the average | `scope="per_entity_mean"` | 2 |
| Only some rows | Measures only the rows that pass a test | `.measure(..., filter="HUFL>10")` | 1 |
| Distance between people or objects | How spread out a group is | `"dispersion"`, `"min_pair_dist"`, `"hull_area"` | Options |
| Percentile | The value that, for example, 95% of the window is at or below | `"p95"` | 1 |
| How often | The share of values that aren't zero | `"rate"` | 3 |
| Jerkiness | The average size of the change from one value to the next | `"jerk"` | 1 |
| Variety of values | How many values, how many different labels, how mixed | `"count"`, `"nunique"`, `"entropy"` | 2, Options |
| Your own measurement | Runs your Python function on each window. It runs only if something uses it | `.measure("name", function)` | 2 |
| An AI model's result | Runs a model on many windows together | `.transform()` | Add-ons |
| Surprising results | Scores how unusual the outcome of an action is | `.action_residual()` | Options |

## Choose what to keep

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Set a limit | Keeps only windows that pass, such as speed of at least 1.5 | `.filter()` | 1 |
| Highest first | Keeps the windows with the highest scores | `.sample("top-k")` | 1 |
| Even spread | Picks equally from low, middle and high values | `.bin()`, `.sample("equal")`, `.balanced_selector()` | 1, 2 |
| Random, with a preference | Picks at random, but favors higher scores | `.sample("weighted")` | 2 |
| Rare events | Favors windows where a number column, such as an alarm, is often not zero | `.rare_event_coverage()` | Options |
| Keep every label | Tries to give every label, such as "falling", a minimum share | `.tag(min_frac=...)` | 2 |
| Variety | Avoids keeping many windows that are alike | `.diverse_subset()` | 2 |
| Unusual, or typical | Picks windows unlike the others, or most like them | `.sample("rare")`, `.sample("typical")` | Options |
| By similarity | Picks windows that cover every kind there is | `.sample("k-center")`, `"facility-location"`, `"cluster-balanced"` | Options |
| Limit one group | Stops one person or recording from filling the result | `.group()` with `group_cap=` | Options |
| The same picks every time | Random picks are the same on every run. Change the seed for a different set | `.options(seed=7)` | 1 |
| Remove near-copies | Drops windows that are almost the same | `.filter("dedup")` | 2 |
| Remove oddities | Drops windows that look unlike the rest | `.filter("anomaly")` | 1 |
| A number of windows | Stops at a count | `.sample(n=...)` | 1 |
| A number of hours | Stops once it has enough recording time. Saves whole recordings, or short stretches if you add `span_seconds=` | `.sample(hours=..., test_hours=...)` | 2 |
| Training and test sets | Sets some whole recordings aside for testing | `.split()`, `.group()` | 2 |

## Check the result

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Review | Compares what was kept with what passed your limits | `.review()` | 1 |
| Statistics | Summarizes the data before or after choosing | `.stats()`, `.report()` | 1 |
| Charts and web pages | Draws charts, or saves a summary you can send to someone | `.stats().plot()`, `.stats().save()` | 1, Options |
| See examples | Shows real windows that were kept and rejected | `.stats().examples()` | Options |
| Quality rules | Stops with an error if the result breaks a rule you set. Checked by `.review()`, **not** by `.output()` | `.expect()`, `.review()`, `kur-check` | 2, Options |
| Compare methods | Tries several ways of choosing on the same data | `.experiment()` | 2 |
| Leaks between sets | Checks that training and test recordings don't overlap | `kuration/split-leakage` | 2 |

## Save and load

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Save | Writes NPZ, JSON, Parquet or HDF5 files | `.output()` | 1, 2, 3 |
| Save labels as numbers | Turns words such as "falling" into numbers a model can use | `.output(spec=...)` | 2 |
| Save your measurements | Adds a measurement to the saved files | `"source": "segment:NAME"` | 1, Options |
| Equal lengths | Fills or drops files that are too short | `short_policy=` | 1 |
| Ready-made settings | Picks sensible settings for you | `preset=` | Options |
| Read back | Opens the saved files in Python | `iter_shards()` | 1 |
| Load into PyTorch | Feeds the saved files to a PyTorch model | `ShardDataset` | 3 |
| Inspect and compare | Shows what a saved dataset holds, or how two differ | `kur-inspect`, `kur-diff` | 1, Files |
| Copy out as plain files | Makes ordinary NPZ, NPY or Parquet files | `kur-export` | Files |

## Video and gameplay

The first three were built for Counter-Strike recordings. **We haven't run the wall checks on real data, or the AI model that finds a camera's path.**

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Movement between frames | Measures how far the picture moves after each key press or mouse move | `.pixel_shift()` | 3 |
| Key presses match the picture | Counts moments when the picture doesn't move the way the key press should make it move | `.score()` | 3 |
| The same check on a saved dataset | Gives each recording a verdict | `.action_state_consistency()` | Game |
| Wall collisions | Finds when the player runs into a wall. Needs the game's map file | `.collision_directional()`, `.collision()` | Game |
| Variety of camera movement | Groups clips from steady to busy, so you can pick evenly | `.slam_motion_diversity()` | 3 |
| Camera path | Works out where the camera went, using only the video. Needs an AI model download | `slam_reconstruct()`, `kur-slam` | Game |
| Camera path quality | Finds clips where the camera's path was lost or jumps | `.slam_quality()` | Game |
| Two videos side by side | Plays them together in a notebook | `compare_videos()` | Game |
| Thin out a point cloud | Keeps fewer points from a set of points in 3D | `curate_point_cloud()` | Game |

## Run bigger jobs

| Feature | What it does | Name in the code | Where |
|---|---|---|---|
| Settings file | Runs a job saved in a JSON or YAML file | `kur-curate`, `kur-init`, `kur-validate` | 2, Files |
| Settings file for a robot dataset | Prepares a job for a LeRobot dataset on Hugging Face | `kur-hub-export` | Sources |
| Update an old settings file | Rewrites it for this version | `kur-migrate` | Files |
| Several workers | Uses more of your computer, or many computers through a tool called Ray | `.options(workers=...)`, `.options(executor="ray")` | More |
| Continue after a stop | Picks up a stopped run where it left off. Only for jobs that pick a number of hours | `.options(resume=True)`, `kur-checkpoint` | More |
| Recordings too big for memory | Reads them a little at a time | `.options(streaming=True)` | More |
| Broken recordings | Skips them, or stops at the first one | `.options(on_error=...)`, `mode="strict"` | 2, Options |
| Your own add-ons | Adds your own steps, readers and measurements for others to reuse | `register_operator`, `kur-plugin-check` | Add-ons |
| List what's installed | Shows the available parts. Built-in calculations such as speed are not listed yet | `kur-list`, `kur-describe` | Files |
