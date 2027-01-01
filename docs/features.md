# Features

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), **Features**, [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), [Gameplay checks](gameplay.md), [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

This is everything Kuration can do, grouped by when you use it. This page is only a list. **The last column of each table links to the part of the guide that explains the feature.**

## Bring data in

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Read files | Opens CSV, JSON, JSON Lines, Parquet, NPZ, HDF5, Zarr and MP4 files | `input()` | [Sources](sources.md#file-formats) |
| Read online data | Opens files from Hugging Face, S3, Google Cloud, Azure or a web link | `input()` | [Sources](sources.md#code-for-each-source) |
| Read a Hugging Face dataset by name | Opens a whole dataset instead of one file | `HuggingFaceAdapter` | [Sources](sources.md#hugging-face-datasets) |
| Read data already in Python | Takes lists of rows or pandas tables | `input(rows)` | [Sources](sources.md#data-already-in-python) |
| Start again from saved datasets | Combines datasets you made earlier and chooses again | `CuratedDatasetAdapter` | [Options](options.md#read-saved-data) |
| Record a live camera | Records a camera for a set time, then reads the video | `input("rtsp://...", duration=60)` | [Everything else](more.md#live-cameras) |
| Convert without choosing | Saves a converted copy of everything | `import_dataset()`, `kur-import` | [Electricity](electricity.md#2-conversion) |
| Attach video | Matches video frames to the rows of a table | `.join_video()` | [Counter-Strike](counter-strike.md#add-the-video) |
| Read your own format | Lets you write a reader for a format Kuration doesn't know | `input(adapter=...)` | [Counter-Strike](counter-strike.md#2-conversion) |
| Look before you run | Shows the columns, missing values and a few examples | `.preview()`, `.head()`, `.describe()` | [Electricity](electricity.md#1-sources) |
| Check the plan | Says what a job will do, with warnings, and saves nothing | `.explain()`, `.output(dry_run=True)` | [Electricity](electricity.md#check-before-you-save) |

## Say what the columns mean

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Position | Treats columns such as `x`, `y`, `z` as one position | `.as_position()` | [Counter-Strike](counter-strike.md#2-conversion) |
| Angle | Treats a column as an angle, so 359° and 1° count as close | `.as_angular()` | [Counter-Strike](counter-strike.md#2-conversion) |
| Buttons | Reads several on/off buttons stored in one number | `.as_bitmask()` | [Counter-Strike](counter-strike.md#2-conversion) |
| Sample rate | Sets how many rows there are per second | `input(hz=...)` | [Sources](sources.md#how-kuration-reads-a-table) |
| Several people or objects | Tells them apart within a recording | `input(entity=...)` | [People](people.md#2-conversion) |
| Ignore impossible jumps | Leaves out any step faster than a limit you set | `max_rate` | [Options](options.md#measure) |

Kuration doesn't find objects in a video and follow them. Your data must already contain the positions. The one exception is the path of the camera itself, under [Video and gameplay](#video-and-gameplay).

## Measure

Kuration cuts each recording into short pieces called windows with `.window()`, then measures each one with `.measure()`.

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Overlapping windows | Starts a new window before the last one ends | `.window(24, stride=12)` | [Electricity](electricity.md#overlapping-windows) |
| Speed | How fast a position changes | `map="speed"` | [Counter-Strike](counter-strike.md#3-measured-criteria) |
| Turning | How much an angle changes at each step | `map="angle_delta"` | [Counter-Strike](counter-strike.md#3-measured-criteria) |
| Change | How much any number changes at each step | `map="delta"` | [Electricity](electricity.md#more-ways-to-measure) |
| Size | The number without its minus sign | `map="abs"` | [Electricity](electricity.md#more-ways-to-measure) |
| Button use | Whether one button is pressed | `map="bit:NAME"` | [Counter-Strike](counter-strike.md#3-measured-criteria) |
| Average, lowest, highest, total | One number for the window | `"mean"`, `"min"`, `"max"`, `"sum"` | [Options](options.md#measure) |
| Spread | How much the values vary | `"std"`, `"var"` | [Electricity](electricity.md#3-measured-criteria) |
| Each person or object separately | Measures each one, then takes the average | `scope="per_entity_mean"` | [People](people.md#3-measured-criteria) |
| Only some rows | Measures only the rows that pass a test | `.measure(..., filter="HUFL>10")` | [Electricity](electricity.md#more-ways-to-measure) |
| Distance between people or objects | How spread out a group is | `"dispersion"`, `"min_pair_dist"`, `"hull_area"` | [Options](options.md#measure) |
| Percentile | The value that, for example, 95% of the window is at or below | `"p95"` | [Electricity](electricity.md#more-ways-to-measure) |
| How often | The share of values that aren't zero | `"rate"` | [Counter-Strike](counter-strike.md#3-measured-criteria) |
| Jerkiness | The average size of the change from one value to the next | `"jerk"` | [Electricity](electricity.md#more-ways-to-measure) |
| Variety of values | How many values, how many different labels, how mixed | `"count"`, `"nunique"`, `"entropy"` | [Options](options.md#measure) |
| Your own measurement | Runs your Python function on each window. It runs only if something uses it | `.measure("name", function)` | [People](people.md#your-own-measurement) |
| An AI model's result | Runs a model on many windows together | `.transform()` | [Add-ons](add-ons.md) |
| Surprising results | Scores how unusual the outcome of an action is | `.action_residual()` | [Options](options.md#measure) |

## Choose what to keep

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Set a limit | Keeps only windows that pass, such as speed of at least 1.5 | `.filter()` | [Electricity](electricity.md#4-rejected-footage) |
| Highest first | Keeps the windows with the highest scores | `.sample("top-k")` | [Electricity](electricity.md#pick-an-even-mix) |
| Even spread | Picks equally from low, middle and high values | `.bin()`, `.sample("equal")`, `.balanced_selector()` | [Electricity](electricity.md#pick-an-even-mix) |
| Random, with a preference | Picks at random, but favors higher scores | `.sample("weighted")` | [People](people.md#other-ways-to-choose) |
| Rare events | Favors windows where a number column, such as an alarm, is often not zero | `.rare_event_coverage()` | [Options](options.md#shortcuts) |
| Keep every label | Tries to give every label, such as "falling", a minimum share | `.tag(min_frac=...)` | [People](people.md#4-rejected-footage) |
| Variety | Avoids keeping many windows that are alike | `.diverse_subset()` | [Options](options.md#shortcuts) |
| Unusual, or typical | Picks windows unlike the others, or most like them | `.sample("rare")`, `.sample("typical")` | [Options](options.md#ways-to-choose) |
| By similarity | Picks windows that cover every kind there is | `.sample("k-center")`, `"facility-location"`, `"cluster-balanced"` | [Options](options.md#ways-to-choose) |
| Limit one group | Stops one person or recording from filling the result | `.group()` with `group_cap=` | [Options](options.md#share-the-picks-between-groups) |
| The same picks every time | Random picks are the same on every run. Change the seed for a different set | `.options(seed=7)` | [Options](options.md#settings-for-the-whole-run) |
| Remove near-copies | Drops windows that are almost the same | `.filter("dedup")` | [Options](options.md#remove-near-copies-and-oddities) |
| Remove oddities | Drops windows that look unlike the rest | `.filter("anomaly")` | [Options](options.md#remove-near-copies-and-oddities) |
| A number of windows | Stops at a count | `.sample(n=...)` | [Options](options.md#ways-to-choose) |
| A number of hours | Stops once it has enough recording time. Saves whole recordings, or short stretches if you add `span_seconds=` | `.sample(hours=..., test_hours=...)` | [People](people.md#ask-for-hours-instead) |
| Training and test sets | Sets some whole recordings aside for testing | `.split()`, `.group()` | [People](people.md#5-final-outputs) |

## Check the result

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Review | Compares what was kept with what passed your limits | `.review()` | [Electricity](electricity.md#see-what-changed) |
| Statistics | Summarizes the data before or after choosing | `.stats()`, `.report()` | [Electricity](electricity.md#3-measured-criteria) |
| Charts and web pages | Draws charts, or saves a summary you can send to someone | `.stats().plot()`, `.stats().save()` | [Options](options.md#charts-and-examples) |
| See examples | Shows real windows that were kept and rejected | `.stats().examples()` | [Options](options.md#charts-and-examples) |
| Quality rules | Stops with an error if the result breaks a rule you set. Checked by `.review()`, **not** by `.output()` | `.expect()`, `.review()`, `kur-check` | [Options](options.md#rules-for-the-result) |
| Compare methods | Tries several ways of choosing on the same data | `.experiment()` | [People](people.md#compare-two-ways) |
| Leaks between sets | Checks that training and test recordings don't overlap | `kuration/split-leakage` | [People](people.md#5-final-outputs) |

## Save and load

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Save | Writes NPZ, JSON, Parquet or HDF5 files | `.output()` | [Electricity](electricity.md#5-final-outputs) |
| Save labels as numbers | Turns words such as "falling" into numbers a model can use | `.output(spec=...)` | [People](people.md#save-the-labels-too) |
| Save your measurements | Adds a measurement to the saved files | `"source": "segment:NAME"` | [Electricity](electricity.md#5-final-outputs) |
| Equal lengths | Fills or drops files that are too short | `short_policy=` | [Electricity](electricity.md#files-of-equal-length) |
| Ready-made settings | Picks sensible settings for you | `preset=` | [Options](options.md#save) |
| Read back | Opens the saved files in Python | `iter_shards()` | [Options](options.md#read-saved-data) |
| Load into PyTorch | Feeds the saved files to a PyTorch model | `ShardDataset` | [Counter-Strike](counter-strike.md#load-into-pytorch) |
| Inspect and compare | Shows what a saved dataset holds, or how two differ | `kur-inspect`, `kur-diff` | [Settings files](settings-files.md#commands) |
| Copy out as plain files | Makes ordinary NPZ, NPY or Parquet files | `kur-export` | [Settings files](settings-files.md#commands) |

## Video and gameplay

The first three were built for Counter-Strike recordings. **We haven't run the wall checks on real data, or the AI model that finds a camera's path.**

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Movement between frames | Measures how far the picture moves after each key press or mouse move | `.pixel_shift()` | [Counter-Strike](counter-strike.md#4-rejected-footage) |
| Key presses match the picture | Counts moments when the picture doesn't move the way the key press should make it move | `.score()` | [Counter-Strike](counter-strike.md#4-rejected-footage) |
| The same check on a saved dataset | Gives each recording a verdict | `.action_state_consistency()` | [Gameplay checks](gameplay.md#find-mismatches) |
| Wall collisions | Finds when the player runs into a wall. Needs the game's map file | `.collision_directional()`, `.collision()` | [Gameplay checks](gameplay.md#wall-collisions) |
| Variety of camera movement | Groups clips from steady to busy, so you can pick evenly | `.slam_motion_diversity()` | [Counter-Strike](counter-strike.md#camera-path) |
| Camera path | Works out where the camera went, using only the video. Needs an AI model download | `slam_reconstruct()`, `kur-slam` | [Gameplay checks](gameplay.md#camera-path) |
| Camera path quality | Finds clips where the camera's path was lost or jumps | `.slam_quality()` | [Gameplay checks](gameplay.md#camera-path) |
| Two videos side by side | Plays them together in a notebook | `compare_videos()` | [Gameplay checks](gameplay.md#camera-path) |
| Thin out a point cloud | Keeps fewer points from a set of points in 3D | `curate_point_cloud()` | [Gameplay checks](gameplay.md#camera-path) |

## Run bigger jobs

| Feature | What it does | Name in the code | Read about it in |
|---|---|---|---|
| Settings file | Runs a job saved in a JSON or YAML file | `kur-curate`, `kur-init`, `kur-validate` | [Settings files](settings-files.md) |
| Settings file for a robot dataset | Prepares a job for a LeRobot dataset on Hugging Face | `kur-hub-export` | [Sources](sources.md#hugging-face-datasets) |
| Update an old settings file | Rewrites it for this version | `kur-migrate` | [Settings files](settings-files.md#commands) |
| Several workers | Uses more of your computer, or many computers through a tool called Ray | `.options(workers=...)`, `.options(executor="ray")` | [Everything else](more.md#use-more-of-your-computer) |
| Continue after a stop | Picks up a stopped run where it left off. Only for jobs that pick a number of hours | `.options(resume=True)`, `kur-checkpoint` | [Everything else](more.md#continue-after-a-stop) |
| Recordings too big for memory | Reads them a little at a time | `.options(streaming=True)` | [Everything else](more.md#recordings-too-big-for-memory) |
| Broken recordings | Skips them, or stops at the first one | `.options(on_error=...)`, `mode="strict"` | [People](people.md#recordings-that-cant-be-read) |
| Your own add-ons | Adds your own steps, readers and measurements for others to reuse | `register_operator`, `kur-plugin-check` | [Add-ons](add-ons.md) |
| List what's installed | Shows the available parts. Built-in calculations such as speed are not listed yet | `kur-list`, `kur-describe` | [Settings files](settings-files.md#commands) |
