# Walkthrough 3: Counter-Strike

This is one minute of a skilled player in the game Counter-Strike. Each moment has a video frame, the player's position, where they are looking, and which keys they are pressing.

**Goal:** short clips where the video, the movement and the key presses all agree. A model that learns to play, or to imagine the game, needs all three to match.

This walkthrough adds video, position and speed, and a file format Kuration doesn't know. The code runs from top to bottom.

```bash
pip install "kuration-sdk[hf,video,pixel-shift]"
```

## 1. Sources

### What happens

The dataset is on Hugging Face and is about 748 GB. We need one recording from it. It sits inside a larger `.zip`, and we can copy out just that part: 128 MB.

!!! warning "This file type can run code"
    The recording is saved with Python's `pickle`, which can run hidden code when opened. Only open files like this from people you trust, or on a computer where nothing can be harmed. We scanned this recording before using it and found only ordinary data.

### The code

```python
import shutil
import zipfile
from pathlib import Path

import fsspec

archive = ("hf://datasets/TeaPearce/CounterStrike_Deathmatch/"
           "dataset_dm_expert_dust2_npy_1_to_5.zip")
if not Path("match.npy").exists():
    with fsspec.open(archive, "rb", block_size=8_000_000) as remote:
        with zipfile.ZipFile(remote).open("dm_july2021_expert_1.npy") as recording:
            with open("match.npy", "wb") as local:
                shutil.copyfileobj(recording, local)

print(round(Path("match.npy").stat().st_size / 1_000_000), "MB")
```

### Sample run

```text
128 MB
```

## 2. Conversion

### What happens

Kuration can't read `.npy` files, so we write a small reader. A reader is a class that hands Kuration one moment at a time. Everything after that works as usual.

### The code

First, open the file and see what one moment looks like:

```python
import numpy as np

recording = np.load("match.npy", allow_pickle=True)
frame, info, _, action = recording[100, :4]

print(len(recording), "moments")
print("frame:", frame.shape)
print("position:", [round(info[name]) for name in ["localpos1", "localpos2", "localpos3"]])
print("looking:", round(info["viewangle_xy"]), "degrees")
print("keys:", info["tp_wasd"])
print("action:", action.shape)
```

```text
1000 moments
frame: (150, 280, 3)
position: [1543, 1808, 1]
looking: -115 degrees
keys: ['w', 'a']
action: (51,)
```

`frame` is a picture 150 pixels high and 280 wide. `action` holds the same key presses and mouse moves as 51 numbers, the layout the video checks expect.

Now the reader. `schema` says what each column means, and `ticks` returns the moments:

```python
from kuration import SchemaSpec, Tick, input

KEYS = {"w": 1, "a": 2, "s": 4, "d": 8}

class MatchReader:
    schema = SchemaSpec.from_dict({
        "name": "match",
        "entity_axis": "player",
        "sample_hz": 16,
        "fields": {
            "position": {"kind": "vector", "dims": ["x", "y", "z"],
                         "semantics": "position"},
            "looking": {"kind": "scalar", "semantics": "angular"},
            "buttons": {"kind": "scalar", "semantics": "bitmask",
                        "bits": {"forward": 1, "left": 2, "back": 4, "right": 8}},
            "action": {"kind": "vector", "dims": [f"a{i}" for i in range(51)]},
        },
    })

    def ticks(self, path):
        moments = np.load(path, allow_pickle=True)[:, :4]
        for i, (_, info, _, action) in enumerate(moments):
            yield Tick(time=i / 16, entities={"player": {
                "position": [info["localpos1"], info["localpos2"],
                             info["localpos3"]],
                "looking": info["viewangle_xy"],
                "buttons": sum(KEYS.get(key, 0) for key in info["tp_wasd"]),
                "action": action,
            }})

match = input(adapter=MatchReader(), schema=MatchReader.schema, sources=["match.npy"])
```

- **A position** joins three numbers into one place, which speed needs.
- **An angle** is marked as `angular`, so turning from 359° to 1° counts as 2° and not 358°.
- **A bitmask** is one number that holds several on/off buttons. Here 1 is forward, 2 is left, 4 is back and 8 is right, so 3 means forward and left together.

With an ordinary table, you don't need a reader. Say the same things after `input()`:

```py
input("moves.csv")
    .as_position("position", dims=["x", "y", "z"])
    .as_angular("looking")
    .as_bitmask("buttons", bits={"forward": 1, "left": 2, "back": 4, "right": 8})
```

### Add the video

Kuration joins a normal video file to the rows. This dataset stores its frames in the `.npy` file, so save them as a video first:

```python
import av

with av.open("match.mp4", "w") as video:
    stream = video.add_stream("libx264", rate=16)
    stream.codec_context.width, stream.codec_context.height = 280, 150
    stream.codec_context.pix_fmt = "yuv420p"
    stream.codec_context.options = {"crf": "12"}
    for frame in recording[:, 0]:
        picture = frame[:, :, ::-1].copy()   # stored as blue, green, red
        video.mux(stream.encode(av.VideoFrame.from_ndarray(picture, format="rgb24")))
    video.mux(stream.encode())

filmed = match.join_video({"match.npy": "match.mp4"}, on="frame_index")
```

`on="frame_index"` means row 1 goes with frame 1, row 2 with frame 2, and so on.

If you already have an `.mp4` and a table, skip all of this: `input("moves.csv").join_video("game.mp4")`. By default it matches them by time.

### Sample run

```python
moment = match.head(101)[100].entities["player"]
print("position:", [round(n) for n in moment["position"]])
print("looking:", round(moment["looking"]), " buttons:", int(moment["buttons"]))
```

```text
position: [1543, 1808, 1]
looking: -115  buttons: 3
```

These match the raw values above: buttons 3 is `w` and `a` together.

### Common problems

**Every speed is 0.** `.as_position()` doesn't work with your own reader, and there is no error message. Put `"semantics": "position"` in the reader's schema, as above.

**The colors look wrong.** Some datasets store colors as blue, green, red instead of red, green, blue. Flip them, as `[:, :, ::-1]` does here.

**The video and table have different lengths.** Kuration stops with an error instead of guessing. Trim the longer one.

## 3. Measured criteria

### What happens

We cut the minute into 2-second clips and measure how the player moves in each.

### The code

```python
clips = (
    match
    .window(2, unit="seconds")
    .measure("speed", "mean", of="position", map="speed")
    .measure("top_speed", "max", of="position", map="speed")
    .measure("turning", "mean", of="looking", map="angle_delta")
    .measure("forward", "rate", of="buttons", map="bit:forward")
    .measure("jerk", "jerk", of="looking")
)
```

- `speed` is measured in game units per second. With this weapon, running is about 215.
- `turning` is how many degrees the view moves between frames.
- `forward` is the share of the clip with the forward key held.
- `jerk` is the average change from one frame to the next.

### Sample run

```python
ranking = {"speed": 1.0, "top_speed": 0.0, "turning": 0.0,
           "forward": 0.0, "jerk": 0.0}
measured = clips.sample("top-k", n=100, weights=ranking).collect().all_segments

print("seconds  speed  top speed  turning  forward")
for clip in measured[4:10]:
    f = clip.features
    print(f"{clip.start_idx // 16:>3}-{clip.end_idx // 16:<4}{f['speed']:>5.0f}"
          f"{f['top_speed']:>11.0f}{f['turning']:>9.1f}{f['forward']:>9.0%}")
```

```text
seconds  speed  top speed  turning  forward
  8-10    108        215      0.6      28%
 10-12     23         86      3.4      12%
 12-14     50       1024      5.1       0%
 14-16   1675      51920      3.7       0%
 16-18    123        215      2.7      66%
 18-20    213        262      1.1     100%
```

Two clips have a top speed that no player can reach. The next section explains why.

### Common problems

**`map 'speed' requires a 'position' vector source`.** Add `.as_position()`, or mark the position in your reader's schema.

**`map 'speed' requires schema.sample_hz`.** Kuration doesn't know how often the data was recorded. Add `hz=` to `input()`, or `sample_hz` to your reader's schema.

## 4. Rejected footage

### Impossible speed

At 12.4 seconds the player dies, and the recorded position jumps. At 15.5 seconds they come back to life on the other side of the map, all within one frame. That looks like enormous speed. A model would learn that players can teleport, so we reject both clips:

```python
steady = clips.filter("top_speed", "<=", 400)
kept = steady.sample("top-k", n=100, weights=ranking).collect().selected

starts = {clip.start_idx for clip in kept}
for clip in measured:
    if clip.start_idx not in starts:
        print(f"rejected {clip.start_idx // 16}-{clip.end_idx // 16} s, "
              f"top speed {clip.features['top_speed']:,.0f}")
print(f"{len(kept)} of {len(measured)} clips kept")
```

```text
rejected 12-14 s, top speed 1,024
rejected 14-16 s, top speed 51,920
29 of 31 clips kept
```

![The player's path seen from above. The rejected clips contain a straight jump across the map.](pictures/counter-strike-path.svg)

### Do the key presses match the picture?

When a player looks up, everything on the screen should slide down. `.pixel_shift()` measures how far the picture really moved after each press:

```python
import kuration.gameplay

controls = ["W", "A", "S", "D",
            "MOUSE_X_POS", "MOUSE_X_NEG", "MOUSE_Y_POS", "MOUSE_Y_NEG"]
shifted = filmed.window(125).pixel_shift(controls=controls)

measured = shifted.sample("top-k", n=100, weights={"w_n_instances": 1.0}).collect()
for clip in measured.all_segments:
    for name in controls:
        name = name.lower()
        if clip.features[f"{name}_shift_measured"]:
            print(f"{clip.start_idx // 16}-{clip.end_idx // 16} s  {name}: picture moved "
                  f"{clip.features[f'{name}_shift_mean']:.1f} pixels")
```

```text
0-7 s  mouse_y_neg: picture moved -1.0 pixels
```

`mouse_y_neg` means the mouse was pushed up. `X` is for left and right, and `Y` is for up and down. In the results, a plus sign means the picture moved down or right.

**It counts only clean, single presses:** one key held alone for up to 3 frames, or one mouse move lasting a single frame. This player nearly always does several things at once, so there is only one in the whole minute. Plan on many recordings to get enough.

Next, say which way the picture *should* move. Looking up should move it down, so the expected sign is `1`:

```python
sizes = [2, 4, 10, 20, 50, 100, 200]
limits = {"expected_sign": 1, "min": 0, "max": 100}
rule = {"MOUSE_Y_NEG": {f"-{size}": limits for size in sizes}}

checked = (
    filmed
    .window(125)
    .pixel_shift(controls=["MOUSE_Y_NEG"])
    .score("aintropy/action-state-consistency", out="mismatches",
           baselines=rule, controls=["MOUSE_Y_NEG"])
    .sample("top-k", n=1, weights={"mismatches": 1.0})
    .collect()
)
worst = checked.selected[0]
print(f"{worst.start_idx // 16}-{worst.end_idx // 16} s: "
      f"{worst.features['mismatches']:.0f} mismatch")
```

```text
0-7 s: 1 mismatch
```

The check found a real mismatch. The player pushed the mouse up, but the picture moved *up* by 1 pixel when it should have moved down. They had fired a shot one frame earlier, so the gun's kick is a likely cause.

![Two frames from the recording, just before and just after the mouse move.](pictures/counter-strike-mismatch.png)

To reject clips like this, add `.filter("mismatches", "==", 0)` after `.score()`.

How the rule works:

- **For the mouse,** there is one entry for each size of move, such as `"-2"` or `"-100"`.
- **For keys,** the entries are `"1"`, `"2"` and `"3"`, for how many frames the key was held.
- `min` and `max` set how many pixels the picture may move.
- **A press with no matching entry is not checked,** and it counts as 0 mismatches.

### Walls

A player who runs into a wall keeps pressing forward but stops moving. Kuration can find these moments, but it needs two things we can't include: the game's own map file (`de_dust2.bsp`) and a file of normal acceleration for each weapon. **We haven't run this example.**

```py
from kuration.gameplay.collision import TeaPearceDust2Adapter
from kuration.gameplay.collision.teapearce_adapter import TEAPEARCE_SCHEMA

walls = (
    input(adapter=TeaPearceDust2Adapter(), schema=TEAPEARCE_SCHEMA, sources=["match.npy"])
    .window(128, stride=128)
    .collision_directional(
        map_registry={"de_dust2": ["de_dust2.bsp"]},
        default_map="de_dust2",
        ramp_models_path="ramp_models.json",
    )
)
```

`TeaPearceDust2Adapter` is a ready-made reader for this dataset's position data. This feature needs `kuration-sdk[collision]`.

### Camera path

The **camera path** tools choose clips by how the camera moves. Normally Kuration works out the path from the video alone, with an AI model. That needs `kuration-sdk[slam]`, a model download and preferably a graphics card. **We haven't run that part.**

This recording already contains the real camera path, so we can use the choosing step directly. It needs the camera's position and the direction it points:

```python
import math

def direction(turn, tilt):
    turn, tilt = math.radians(turn), math.radians(tilt)
    return math.cos(tilt) * math.cos(turn), math.cos(tilt) * math.sin(turn), -math.sin(tilt)

rows = []
for i, info in enumerate(recording[:, 1]):
    dx, dy, dz = direction(info["viewangle_xy"], info["viewangle_vert"])
    rows.append({"time": i / 16, "x": info["localpos1"], "y": info["localpos2"],
                 "z": info["localpos3"], "dx": dx, "dy": dy, "dz": dz})

axes = {"camera_position": ["x", "y", "z"], "camera_z_axis": ["dx", "dy", "dz"]}
camera = SchemaSpec.from_dict({"name": "camera", "sample_hz": 16, "fields": {
    "camera_position": {"kind": "vector", "dims": axes["camera_position"],
                        "semantics": "position"},
    "camera_z_axis": {"kind": "vector", "dims": axes["camera_z_axis"]},
}})

varied = (
    input({"match": rows}, schema=camera, fields=axes, time="time")
    .window(2, unit="seconds")
    .slam_motion_diversity(axis="slam_turn_degrees", bins=4)
    .sample("equal", n=4)
    .collect()
)
for clip in sorted(varied.selected, key=lambda clip: clip.features["slam_turn_degrees"]):
    print(f"{clip.start_idx // 16}-{clip.end_idx // 16} s: camera turned "
          f"{clip.features['slam_turn_degrees']:.0f} degrees in total")
```

```text
4-6 s: camera turned 10 degrees in total
24-26 s: camera turned 33 degrees in total
46-48 s: camera turned 49 degrees in total
48-50 s: camera turned 234 degrees in total
```

You get one clip from each group, from the steadiest camera to the busiest.

## 5. Final outputs

### What happens

We save the clips we kept, with their video frames, positions and key presses.

### The code

```python
saved = (
    filmed
    .window(2, unit="seconds")
    .measure("top_speed", "max", of="position", map="speed")
    .filter("top_speed", "<=", 400)
    .sample("top-k", n=10, weights={"top_speed": 1.0})
    .output("match_data", shard_length=32, modalities={
        "frame": {"dtype": "uint8", "shape": [150, 280, 3], "source": "media:frame"},
        "position": {"dtype": "float32", "shape": [3], "source": "field:position"},
        "action": {"dtype": "float32", "shape": [51], "source": "field:action"},
    })
)
print(dict(saved["results"]))
```

```text
{'shards': 10, 'selected': 10, 'segments_total': 31, 'sources_skipped': 0, 'n_train': 1, 'n_test': 0}
```

`modalities=` lists what to save. For each one, give its number type, its shape and where it comes from. A frame's shape is height, width and 3 colors.

### Sample run

```python
from kuration import iter_shards

clip = next(iter(iter_shards("match_data")))
for name, values in clip.items():
    print(name, values.shape, values.dtype)
```

```text
frame (32, 150, 280, 3) uint8
position (32, 3) float32
action (32, 51) float32
_present (32,) bool
```

Each file holds 32 frames, which is 2 seconds, with the matching positions and actions.

### Load into PyTorch

With `kuration-sdk[torch]` installed:

```python
from kuration.core.torch import ShardDataset
from torch.utils.data import DataLoader

loader = DataLoader(ShardDataset("match_data", split="train"), batch_size=4)
batch = next(iter(loader))
print(batch["frame"].shape)
```

```text
torch.Size([4, 32, 150, 280, 3])
```

That is 4 clips of 32 frames, ready for a model.

### Common problems

**The files are large.** Frames take most of the space. Choose your clips without saving frames first, then add `frame` for the final run.

**The frame shape is refused.** `shape` must match your video exactly: height first, then width.

## About the data

[Counter-Strike Deathmatch](https://huggingface.co/datasets/TeaPearce/CounterStrike_Deathmatch) by Tim Pearce and Jun Zhu, from the paper [Counter-Strike Deathmatch with Large-Scale Behavioural Cloning](https://arxiv.org/abs/2104.04258). The dataset is marked MIT, but the pictures show a game owned by Valve. Check that your use is allowed before sharing any frames.

The SDK includes a ready-made script for this dataset's main `.hdf5` files, which have frames and actions but no positions: [`examples/public_data/teapearce_csgo.py`](https://github.com/aintropy-ai/kuration-sdk/blob/main/examples/public_data/teapearce_csgo.py).

Next: [Everything else](more.md)
