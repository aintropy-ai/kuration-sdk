# Gameplay checks

<div class="page-index" markdown>

**Index of this guide.** Each link opens another page. This page is in bold:

- Start: [Guide home](index.md), [Features](features.md), [Sources and formats](sources.md)
- Walkthroughs: [1. Electricity](electricity.md) (one table), [2. People](people.md) (many recordings), [3. Counter-Strike](counter-strike.md) (gameplay video)
- Look something up: [Options](options.md), [Settings files and commands](settings-files.md), **Gameplay checks**, [Add-ons](add-ons.md), [Everything else](more.md), [Error messages](problems.md), [Function list](functions.md)

</div>

What the tools for gameplay video need, and how to read their results. To see them in use, start with [Walkthrough 3](counter-strike.md).

Each needs its own install: `kuration-sdk[pixel-shift]`, `[action-state]`, `[collision]` or `[slam]`. `kuration-sdk[gameplay]` has all of them.

## Key presses and the picture

### The data they need

- A column named `frame` with the video, as height × width × 3 colors.
- A column named `action` with 51 numbers for each moment, in this order:

| Numbers | What they mean |
|---|---|
| 11 | Keys, 0 or 1: W, A, S, D, Space, Ctrl, Shift, 1, 2, 3, R |
| 2 | Left and right mouse button, 0 or 1 |
| 23 | Mouse left or right. Exactly one is 1: -1000, -500, -300, -200, -100, -60, -30, -20, -10, -4, -2, 0, 2, 4, 10, 20, 30, 60, 100, 200, 300, 500, 1000 |
| 15 | Mouse up or down. Exactly one is 1: -200, -100, -50, -20, -10, -4, -2, 0, 2, 4, 10, 20, 50, 100, 200 |

The bottom 18% of each picture is ignored, because the weapon and ammunition are drawn there. This was set up for pictures 280 wide and 150 high. Other sizes run, but haven't been tested.

### Measure the movement: `.pixel_shift()`

| Setting | Meaning | Normally |
|---|---|---|
| `controls` | Which to measure: `W`, `S`, `A`, `D`, `MOUSE_X_POS`, `MOUSE_X_NEG`, `MOUSE_Y_POS`, `MOUSE_Y_NEG` | All eight |
| `boundary` | What to do with a press cut off by the start or end of a recording: `"exclude"` it, stop with an `"error"`, or `"assume-inactive"`, which treats the missing part as not pressed | `"exclude"` |

For each control, such as `w`, you get:

| Result | Meaning |
|---|---|
| `w_shift_mean`, `w_shift_min`, `w_shift_max` | How many pixels the picture moved |
| `w_shift_measured` | 1 if there was something to measure. **If it is 0, ignore the numbers above** |
| `w_n_instances` | How many clean presses were found |

Which way the picture should move, as `expected_sign`:

| Control | Sign | The picture |
|---|---|---|
| `W` | 1 | Spreads out from the center |
| `S` | -1 | Shrinks toward the center |
| `A`, `MOUSE_X_NEG` | 1 | Moves right |
| `D`, `MOUSE_X_POS` | -1 | Moves left |
| `MOUSE_Y_NEG` | 1 | Moves down |
| `MOUSE_Y_POS` | -1 | Moves up |

### Find mismatches

| | `.score("aintropy/action-state-consistency", ...)` | `.action_state_consistency(...)` |
|---|---|---|
| Works on | Data you are choosing from | **Only a dataset you already saved** |
| Gives you | A number of mismatches per window, so you can reject some | A verdict for each recording |

[Walkthrough 3](counter-strike.md#4-rejected-footage) shows the first. For the second, open the saved dataset and give the names of the two columns. This example uses `rule` and the `match_data` folder from Walkthrough 3:

```py
import kuration.gameplay
from kuration import CuratedDatasetAdapter, input

saved = CuratedDatasetAdapter("match_data")
checked = (
    input(adapter=saved, schema=saved.schema, sources=saved.sources())
    .action_state_consistency(baselines=rule, controls=["MOUSE_Y_NEG"],
                              frames="frame", actions="action")
)
result = checked.metadata["gameplay"]["action_state_consistency"]["result"]
print(result["passed"], result["summary"])
```

Each recording gets one of these verdicts:

- **Consistent:** at least one press was checked, and all were fine.
- **Inconsistent:** at least one press broke your rule.
- **Inconclusive:** there was nothing to check.

In your rule, `min` and `max` are sizes, so they are never negative. `expected_sign` gives the direction.

If you leave out `baselines=` and give only `controls=`, Kuration works out what is normal from your own data. That needs at least 3 recordings, and it can't spot a fault that all of them share. If you have good recordings to compare with, `load_baselines_from_reference()` makes a rule from their measurements.

To run the same check from the command line, you need two small files:

- `rule.json` holds the rule: `{"anomaly_type": "action_state", "baselines": {...}}`
- `names.json` holds the column names: `{"frames": "frame", "actions": "action"}`

```text
kur-check match_data --analyzer aintropy/action-state-consistency \
    --analyzer-config rule.json --analyzer-options names.json
```

**`PASS` can also mean there was nothing to check.** Look at the `inconclusive` list in the output.

## Camera path

`slam_reconstruct()` works out where the camera went, using only the video and an AI model. It needs `kuration-sdk[slam]`, a model download and preferably a graphics card. **We haven't run the model.**

```py
import kuration.gameplay as gameplay

path = gameplay.slam_reconstruct({"match": "match.mp4"}, "camera_path",
                                 depth_model="da3-base", resume=True)
clips = path.window(32, stride=16).slam_quality().slam_motion_diversity()
```

This works out the camera path in `match.mp4` and saves it in `camera_path`. It then cuts the path into windows of 32 rows, with a new one starting every 16 rows. It scores how well the camera was tracked in each window, and groups the windows by how far the camera moved. Nothing is chosen yet. To pick evenly from the groups, add `.sample("equal", n=...)`.

| Setting | Meaning |
|---|---|
| `depth_model` | `"da3-base"`, `"da3-large"`, or the full name of a model on Hugging Face |
| `decoder_options={"frame_skip": 4}` | Use every fourth frame, which is faster |
| `resume` | Continue where a stopped run left off |
| `require_gpu` | Refuse to run without a graphics card |
| `join_video` | Also attach the video, so you can save its frames |

- **Check first** before you start. It says what is missing and how to fix it: `gameplay.preflight_slam({"match": "match.mp4"}, "camera_path", runner_options={"depth_model": "da3-base"}).render()`.
- **Use a path again** without the model: `gameplay.input_slam("camera_path/manifest.json")`.
- **Try it without a model:** `kur-slam demo --out demo` runs on made-up data.
- `.slam_quality()` scores each window for lost tracking and sudden jumps, as `slam_quality_score`, from 0 to 1. `.slam_quality(min_score=0.6)` drops the ones below 0.6. It needs a `tracking_confidence` column from 0 to 1.
- **From the command line:** `kur-slam run --video match=match.mp4 --out work --depth-model da3-base`.

`.slam_motion_diversity(axis=..., bins=8)` sorts windows into equal groups by one of these. Add `.sample("equal", n=...)` to pick from them:

| `axis` | Meaning |
|---|---|
| `slam_path_length` | How far the camera traveled |
| `slam_displacement` | The straight line from start to end |
| `slam_motion_efficiency` | How direct the path was: the straight line divided by the distance traveled |
| `slam_mean_step`, `slam_max_step` | The average and largest move between frames |
| `slam_turn_degrees` | How much the camera turned in total |
| `slam_mean_turn_degrees`, `slam_max_turn_degrees` | The average and largest turn between frames |
| `slam_spatial_extent` | The size of the area covered |

If you already have a camera path, as in [Walkthrough 3](counter-strike.md#camera-path), name its columns `camera_position` and `camera_z_axis`.

**Videos of the same place** should all go in training or all in testing. Otherwise your test isn't fair.

`gameplay.compare_videos(left, right)` plays two videos side by side in a notebook. `gameplay.curate_point_cloud()` thins out a point cloud, which is a set of points in 3D. **We haven't run either.**

## Wall collisions

There are two checks. Both need the game's map files (`.bsp`, `.glb` or `.nav`), so **we haven't run them on real data.**

### Pushing against a wall: `.collision_directional()`

It finds moments when a player holds a key but doesn't speed up as they should.

| Setting | Meaning | Normally |
|---|---|---|
| `map_registry` | Which files belong to each map: `{"de_dust2": ["de_dust2.bsp"]}` | Required |
| `ramp_models_path` | A file of normal acceleration for each weapon | Required |
| `default_map` or `map_for_source` | Which map each recording uses | One is required |
| `proximity` | How close to a wall counts, in game units | 40 |
| `min_missing_speed` | How much speed must be missing | 40 |
| `concentration_ratio` | How much of the missing speed must point at the wall | 0.6 |

You make the acceleration file from your own recordings:

```py
from kuration.gameplay.collision import (
    fit_ramp_models, load_directional_arrays, save_ramp_models)

runs = [load_directional_arrays(path) for path in recordings]
models = fit_ramp_models([(run["btn_mask"], run["velocity"], run["hp"], run["weapon"])
                          for run in runs], min_ramps=5)
save_ramp_models(models, "ramp_models.json")
```

This loads each file in `recordings`, works out how fast a player normally speeds up with each weapon, and saves that to `ramp_models.json`. Expect to need a lot of recordings. Where there aren't enough, Kuration assumes a normal top speed of 215.

After you run `.collision_directional()` and store the result in `walls`, the flagged moments are in `walls.metadata["gameplay"]["directional_collision"]["result"]["summary"]["flagged_ticks"]`.

### What kind of collision: `.collision()`

It tells a head-on hit from a slide along a wall. For each window you get `collision_count`, `head_on_count`, `angled_count`, several slide counts, `max_anomaly_score` and `min_dist_to_wall_hu` (-1 if no collision was found).

It needs `map_for_source`, `map_registry` and `dist_path`, a file describing normal movement. **Kuration has no tool to make that file.**

### Limits

Crouching and walking slowly aren't handled. Holding opposite keys, such as W and S, is never flagged. The wall may also be out of view.
