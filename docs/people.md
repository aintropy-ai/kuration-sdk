# Walkthrough 2: People

Five people wore four sensors each, on both ankles, the belt and the chest. They walked, sat, lay down and fell. Falls are what we care about most, and they are rare.

**Goal:** a small dataset that still contains every activity, with some recordings set aside for testing.

This walkthrough adds many recordings, several sensors in each, and text labels. The code runs from top to bottom.

```bash
pip install "kuration-sdk[methods]"
```

`methods` is an optional part that helps Kuration pick varied pieces.

## 1. Sources

### What happens

The data comes as a `.zip` file. Kuration can't open those, so we download it and save each recording as its own CSV file.

Keep recordings in separate files. Kuration treats each file as one recording, and it needs that later to split training from testing.

### The code

```python
import csv
import io
import zipfile
from pathlib import Path
from urllib.request import urlopen

page = ("https://archive.ics.uci.edu/static/public/196/"
        "localization+data+for+person+activity.zip")
archive = zipfile.ZipFile(io.BytesIO(urlopen(page).read()))
text = archive.read("ConfLongDemo_JSI.txt").decode()

columns = ["recording", "sensor", "timestamp", "date", "x", "y", "z", "activity"]
recordings = {}
for row in csv.reader(io.StringIO(text)):
    recordings.setdefault(row[0], []).append(row)

Path("people").mkdir(exist_ok=True)
for name, rows in recordings.items():
    rows.sort(key=lambda row: int(row[2]))
    with open(f"people/{name}.csv", "w", newline="") as file:
        csv.writer(file).writerows([columns, *rows])
```

Now read all of them at once. The `*` means "every file":

```python
from kuration import input

people = input("people/*.csv", time="timestamp", entity="sensor", hz=37)
```

- `entity="sensor"` says which column tells the four sensors apart. Kuration keeps each one separate.
- `hz=37` is the sample rate. The four sensors together give about 37 readings a second.

### Sample run

```python
found = people.describe()
print("recordings:", len(found["sources"]))
print("columns:", list(found["schema"]["fields"]))
```

```text
recordings: 25
columns: ['recording', 'date', 'x', 'y', 'z', 'activity']
```

`A01.csv` is the first recording of person A. `x`, `y` and `z` say where the sensor was, and `z` is its height.

### Common problems

**`CERTIFICATE_VERIFY_FAILED`.** Your Python can't check the website's identity. Download the file in your browser and open it with `zipfile.ZipFile("the-file.zip")`.

## 2. Conversion

### What happens

In the CSV file, readings from the four sensors are mixed together, one per row. Kuration sorts them into a grid: one row for each moment and one column for each sensor. Usually only one sensor reports at a time, so the rest of that row is marked as empty.

### The code

Look at the first three rows of the file, then at the same moments inside Kuration:

```python
for line in Path("people/A01.csv").read_text().splitlines()[1:4]:
    print(line)
print()
for moment in people.head(3)[:3]:
    for sensor, reading in moment.entities.items():
        print(sensor, "height", round(reading["z"], 2), reading["activity"])
```

### Sample run

```text
A01,010-000-024-033,633790226051280329,27.05.2009 14:03:25:127,4.062931060791016,1.8924342393875122,0.5074254274368286,walking
A01,020-000-033-111,633790226051820913,27.05.2009 14:03:25:183,4.2919535636901855,1.7811404466629028,1.3444952964782715,walking
A01,020-000-032-221,633790226052091205,27.05.2009 14:03:25:210,4.359101295471191,1.8264557123184204,0.9688209891319275,walking

010-000-024-033 height 0.51 walking
020-000-033-111 height 1.34 walking
020-000-032-221 height 0.97 walking
```

Labels such as `walking` stay as text while you measure and choose.

### Common problems

**Speeds look wrong.** The sensors in this dataset report at uneven times, and their positions jump around. Kuration's `"speed"` assumes even timing, so here it makes lying down look about as fast as walking. This walkthrough measures how much the height varies instead. [Walkthrough 3](counter-strike.md) has data where speed works.

## 3. Measured criteria

### What happens

We cut the recordings into 2-second pieces, measure how much each one moves, and note which activities it contains.

### The code

```python
pieces = (
    people
    .window(2, unit="seconds")
    .measure("motion", "std", of="z")
    .measure("sway", "std", of="x")
    .tag("activity")
)
```

- `"motion"` is how much the height varies. `"sway"` is the same for side-to-side position.
- `.tag("activity")` marks each piece with every activity label found inside it.

### Sample run

Count how many pieces contain each activity:

```python
from collections import Counter

def count_activities(chosen):
    return Counter(tag.removeprefix("activity:") for piece in chosen for tag in piece.tags)

everything = pieces.sample("top-k", n=5000, weights={"motion": 1.0}).collect().all_segments
print(len(everything), "pieces")
for activity, count in count_activities(everything).most_common():
    print(f"{count:>4}  {activity}")
```

```text
2215 pieces
 865  lying
 595  walking
 423  sitting
 378  standing up from lying
 181  sitting on the ground
 160  lying down
 112  falling
  92  on all fours
  68  sitting down
  64  standing up from sitting on the ground
  41  standing up from sitting
```

A piece can contain two activities, such as `walking` and then `falling`, so the counts add up to more than the total.

Text columns can also be measured with `"count"`, `"nunique"` (how many different labels) and `"entropy"` (how mixed they are).

### Your own measurement

If nothing built in fits, write a function. It receives one piece and returns one number. This one works out how much of a piece is falling:

```python
def share_falling(piece):
    codes, names = piece.categorical_field("activity")
    if "falling" not in names:
        return 0.0
    readings = codes[codes >= 0]
    return float((readings == names.index("falling")).mean())

falls = pieces.measure("falling", share_falling).filter("falling", ">", 0.5)
found = falls.sample("top-k", n=5000, weights={"falling": 1.0}).collect().selected
print(len(found), "pieces are more than half falling")
```

```text
28 pieces are more than half falling
```

Kuration stores labels as number codes, and -1 means that sensor had no reading at that moment. `names` turns a code back into its label.

### Common problems

**My function never runs.** Kuration works out your measurement only when a limit or a ranking uses it.

## 4. Rejected footage

### What happens

We can keep only a few pieces, so most get left out. The danger is losing a rare activity completely.

### The code

Pick 100 pieces with an even mix of low and high motion:

```python
plain = pieces.bin("motion", bins=6).sample("equal", n=100).collect().selected
missing = set(count_activities(everything)) - set(count_activities(plain))
print("lost completely:", sorted(missing))
```

```text
lost completely: ['on all fours', 'sitting down', 'standing up from sitting']
```

An even mix of motion isn't an even mix of activities. Now ask for at least 5% of every activity:

```python
balanced = (
    pieces
    .tag("activity", min_frac=0.05)
    .bin("motion", bins=6)
    .sample("equal", n=100)
)
chosen = balanced.collect().selected
missing = set(count_activities(everything)) - set(count_activities(chosen))
print("lost completely:", sorted(missing))
print("falling:", count_activities(chosen)["falling"], "of", len(chosen))
```

### Sample run

```text
lost completely: []
falling: 5 of 100
```

![Pieces per activity among 100 chosen, without and with the 5% minimum.](pictures/people-activities.svg)

### Other ways to choose

```python
import kuration.selection

choices = {
    "random, favoring motion": pieces.sample("weighted", n=100, weights={"motion": 1.0}),
    "as varied as possible": pieces.diverse_subset(features=["motion", "sway"], count=100),
    "no near-copies": pieces.bin("motion", bins=6).bin("sway", bins=6)
                            .filter("dedup").sample("equal", n=100),
}
for name, choice in choices.items():
    result = choice.collect().selected
    print(f"{name:<25}{len(result)} pieces, {len(count_activities(result))} of 11 activities")
```

```text
random, favoring motion  100 pieces, 11 of 11 activities
as varied as possible    100 pieces, 11 of 11 activities
no near-copies           100 pieces, 11 of 11 activities
```

All three happened to keep every activity here, but none of them promises to. Only `min_frac` does.

### Ask for hours instead

You can ask for an amount of recording time. **This works differently: it saves whole recordings, not the 2-second pieces.** The pieces only decide which recordings go first.

```python
timed = pieces.bin("motion", bins=6).sample("equal", hours=0.2)
saved = timed.output("twelve_minutes", include=["x", "y", "z"], shard_length=74)
budget = saved["results"]["budget"]

print("asked for:", budget["requested_seconds"]["train"], "seconds")
print("saved:", round(budget["admitted_seconds"]["train"]), "seconds")
print("made of:", budget["items_admitted"], "whole recordings of one sensor")
```

```text
asked for: 720.0 seconds
saved: 889 seconds
made of: 5 whole recordings of one sensor
```

It stops after the recording that passes the target, so you get a little more than you asked for. Each sensor's time is counted separately.

### Shortcuts

`import kuration.selection` adds `.diverse_subset()`, plus two ready-made shortcuts:

- **`.balanced_selector()`** measures, groups and picks evenly in one step.
- **`.rare_event_coverage()`** favors pieces where a number column is often not zero, such as an alarm that is 0 or 1. For text labels, use `.tag(min_frac=...)`.

### Compare two ways

`.experiment()` runs several choices on the same pieces and measures the results:

```python
compared = pieces.experiment({
    "most motion": pieces.sample("top-k", n=100, weights={"motion": 1.0}),
    "even motion": pieces.bin("motion", bins=6).sample("equal", n=100),
}, n=100)

for name, arm in compared["arms"].items():
    print(f"{name}: average motion {arm['metrics']['motion']['mean']:.2f}")
```

```text
most motion: average motion 0.60
even motion: average motion 0.31
```

### Recordings that can't be read

By default, Kuration skips a broken recording and carries on. Here we break a copy of one file and cut another down to 20 rows:

```python
Path("problems").mkdir(exist_ok=True)
lines = Path("people/A01.csv").read_text().splitlines()
Path("problems/good.csv").write_text("\n".join(lines))
Path("problems/short.csv").write_text("\n".join(lines[:21]))
broken = lines[5].split(",")
broken[4] = "oops"
lines[5] = ",".join(broken)
Path("problems/broken.csv").write_text("\n".join(lines))

checked = (
    input(["problems/good.csv", "problems/short.csv", "problems/broken.csv"],
          time="timestamp", entity="sensor", hz=37)
    .window(2, unit="seconds")
    .measure("motion", "std", of="z")
    .sample("top-k", n=1000, weights={"motion": 1.0})
    .collect()
)
print("pieces from:", sorted({piece.source_id for piece in checked.all_segments}))
for error in checked.errors:
    print("skipped:", error["source"], "-", error["message"])
```

```text
pieces from: ['problems/good.csv']
skipped: problems/broken.csv - could not convert string to float: 'oops'
```

`broken.csv` is reported. **`short.csv` is missing from both lists**, because it never filled one 2-second window. Kuration doesn't tell you about recordings that are too short.

To stop at the first broken file instead, add `.options(mode="strict")` before `.collect()`.

### Common problems

**A recording is missing from the results.** Check `result.errors` first. If it isn't there, the recording is probably shorter than one window.

## 5. Final outputs

### What happens

We save the chosen pieces and set aside a fifth of the recordings for testing. A model should be tested on recordings it has never seen.

### The code

```python
def person(recording):
    return Path(recording).stem[0]

saved = (
    balanced
    .group(person)
    .split(test=0.2)
    .expect(min_sources=5)
    .output("people_data", include=["x", "y", "z"], shard_length=74)
)
print(dict(saved["results"]))
```

- `.split(test=0.2)` sets aside about a fifth of the recordings. A whole recording always stays on one side.
- `.group(person)` spreads the test recordings across all five people. The function gets a file name such as `people/A01.csv` and returns `A`.
- `.expect(min_sources=5)` is a rule: the result must come from at least 5 recordings.
- `include=` picks the columns to save. `shard_length=74` is 2 seconds at 37 readings a second.

```text
{'shards': 400, 'selected': 100, 'segments_total': 2215, 'sources_skipped': 0, 'n_train': 19, 'n_test': 5}
```

There are more files than pieces because each of the four sensors gets its own file.

### Sample run

See which recordings went where:

```python
from kuration import iter_shards

sides = {}
for data, info in iter_shards("people_data", with_meta=True):
    name = Path(info["source_id"].split(".csv")[0]).name
    sides.setdefault(info["split"], set()).add(name)
print("test:", sorted(sides["test"]))
print("in both:", sides["train"] & sides["test"])
```

```text
test: ['A03', 'B01', 'C02', 'D03', 'E02']
in both: set()
```

Every person appears in both sets, but no recording does. To keep a whole *person* out of training, save all of that person's data as one file.

Kuration can check a saved dataset for this kind of leak:

```bash
kur-check people_data --analyzer kuration/split-leakage
```

```text
analyzer kuration/split-leakage: PASS
{
  "passed": true,
  "check_groups": true,
  "observations": 400,
  "unique_assignments": 24,
  "sources": 24,
  "groups": 0,
  "splits": [
    "test",
    "train"
  ],
  "source_leaks": [],
  "group_leaks": [],
  "source_group_conflicts": []
}
```

`source_leaks` lists recordings found on both sides. Empty means none.

### Run it from a settings file

You can also save a job as a file and run it without Python. `kur-init` writes a starting file for you:

```bash
kur-init people/*.csv --out job.json --window 74 --time timestamp \
    --entity sensor --hz 37 --dataset-out from_job --train-hours 0.2
```

```bash
kur-validate job.json
```

```text
OK: kind=curate  schema=inferred  sources=25
```

Then run `kur-curate job.json`. The starting file doesn't know that falls matter to you, so open it and add your own rules. YAML files work too.

### Common problems

**There is no test data.** Everything goes to `train` unless you add `.split()`.

**A text column is missing.** Text is left out of saved files by default, because a model can't train on it directly.

## About the data

[Localization Data for Person Activity](https://archive.ics.uci.edu/dataset/196/localization+data+for+person+activity) by Vedrana Vidulin, Mitja Luštrek, Boštjan Kaluža, Rok Piltaver and Jana Krivec, from the UCI Machine Learning Repository. Licence: CC BY 4.0. We split it into one file per recording and added column names.

The SDK includes a ready-made script for this dataset: [`examples/public_data/person_activity.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/public_data/person_activity.py).

Next: [Walkthrough 3: Counter-Strike](counter-strike.md)
