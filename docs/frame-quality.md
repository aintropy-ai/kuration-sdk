# Frame quality

`aintropy/frame-quality` measures how good the images in each window are. It works on any
video the SDK can read, whether it comes from a game, a robot or a handheld camera, and needs only NumPy.
It does not know what is in the picture; it checks the image itself: is it sharp, is it lit,
is it black, is it stuck.

```python
from kuration import input

pipeline = (
    input("clips/*.mp4")
    .window(20, stride=20)
    .frame_quality()                                   # adds the measures below to every window
    .filter("frame_dark_fraction", "<", 0.2)           # drop windows that are mostly black
    .filter("frame_frozen_fraction", "<", 0.5)         # drop windows where the picture is stuck
    .curate("top-k", n=1000, weights={"frame_sharpness_mean": 1})   # keep the sharpest
)
```

`.frame_quality()` only adds numbers. What counts as "too dark" or "too blurry" depends on your
cameras, so use the numbers with `.filter(...)`, `.bin(...)` or a selection method, after looking
at their distribution on your own footage.

## The measures

Every measure is one number per window. Brightness and contrast use a 0 to 255 scale.

| Measure | What it is | Low or high means |
|---|---|---|
| `frame_sharpness_mean` | Variance of the Laplacian of the luma image, averaged over the window's frames | Low: blurry or flat |
| `frame_sharpness_min` | The same, for the window's blurriest frame | Low: at least one blurry frame |
| `frame_brightness_mean` | Mean luma | Low: dark, high: bright |
| `frame_contrast_mean` | Standard deviation of the luma | Low: washed out or flat |
| `frame_dark_fraction` | Share of frames whose mean luma is below `dark_threshold` | High: black or near-black frames |
| `frame_clipped_high_fraction` | Share of pixels at or above `high_clip` | High: blown-out highlights |
| `frame_clipped_low_fraction` | Share of pixels at or below `low_clip` | High: crushed shadows |
| `frame_frozen_fraction` | Share of consecutive frame pairs that differ by at most `frozen_threshold` | High: frozen, stalled or duplicated frames |
| `frame_noise_mean` | Estimated sensor-noise standard deviation in grey levels (Immerkaer's fast estimate) | High: noisy footage (dark, high gain, heavy compression) |
| `frame_cut_max` | Largest mean absolute luma change between neighbouring frames in the window | High: a cut, splice, restart or corrupt frame |
| `frame_flicker_std` | Frame-to-frame jitter of the mean brightness (second difference; a fade reads zero) | High: flicker or unstable exposure |
| `frame_blockiness_mean` | Mean luma step across 8-pixel block borders divided by the mean step inside blocks (capped at 20) | About 1.0: no block grid. High: compression artifacts, or upscaled low-resolution video |

A one-frame window has no consecutive pairs, so its `frame_frozen_fraction` is `0.0`.

## Parameters

| Parameter | Default | Meaning |
|---|---|---|
| `dark_threshold` | `20` | Mean luma below this makes a frame "dark" |
| `high_clip` | `250` | A pixel at or above this counts as blown out |
| `low_clip` | `5` | A pixel at or below this counts as crushed |
| `frozen_threshold` | `0.5` | Mean absolute luma change at or below this counts as "no change" |

The defaults are starting points, not calibrated limits. `low_clip` must be below `high_clip`.

## Things to know

- **Compare sharpness between footage of the same size.** The Laplacian variance depends on
  resolution, so a 1080p and a 192x192 version of the same video give different values.
- **The one-pixel border is ignored** by the sharpness measure. OpenCV's `Laplacian` counts it, so
  on frames with black bars or padding edges OpenCV reads higher; inside the border the two agree.
- **"Frozen" means "no change".** A still scene reads as frozen too, and so does footage that is
  very dark or fully clipped, because the differences between frames shrink. Use it together with
  `frame_dark_fraction` and the clipped fractions before treating a window as a stalled stream.
- **Compression matters.** Heavily compressed or noisy footage reads as sharper than it looks,
  because noise adds edges. A frozen frame from a camera that adds noise may not read as frozen.
- **Short windows cannot be "frozen".** `video_quality_report` flags `frozen` only for windows of at
  least 4 frames, because two frames of a still shot say little. A mirrored (flipped) rotation tag is
  left alone, and a tag that changes mid-stream makes the affected window an `errors` entry.
- **Blockiness reads a grid, not a codec.** Content with its own 8-pixel pattern (pixel art, game tiles,
  UI recordings) or a smooth gradient can read above the limit with no compression damage.
  Check the number on your own footage before trusting `artifacts`.
- **Input is uint8.** Frames must be 8-bit on a 0 to 255 scale; other types raise an error.
- **Cost.** About 3 ms per 856x480 frame on a laptop CPU. The measures are computed one frame
  at a time, so the extra memory they use does not grow with the window length.
- **Colour space.** The luma weights follow the media column's declared colour space (`RGB` or
  `BGR`). Frames must have three channels.

## One report for one file

`video_quality_report` gives the same measures for a single file, with no pipeline, and says
where the picture is poor:

```python
from kuration import video_quality_report

report = video_quality_report("clip.mp4")
report["resolution"]            # width, height, rotation, below_min_short_side
report["frame_rate"]            # nominal and measured fps, gaps, repeated timestamps
report["measures"]              # the measures above, averaged over the sampled windows
report["issue_segments"]        # {"blur": [{"start": 12.0, "end": 14.0}], "underexposed": [], ...}
report["summary"]               # {"resolution": "standard", "frame_rate": "ok", "clean_fraction": 0.93}
```

It decodes at most `max_windows` windows of `window` frames spread over the file, and
`report["sampled"]["coverage"]` says what share of the frames that was. A window is flagged when
it crosses a limit (`blur_below`, `underexposed_below`, `overexposed_above`, `artifacts_above`,
`frozen_above`), and neighbouring flagged windows are merged into one interval, in seconds from
the start. The default limits come from runs on six public clips (animation, game footage and four standard camera test sequences) with damage added on purpose: the artifacts limit is 1.25 because untouched clips read 0.93 to 1.08 and heavy compression reads higher. Small, very detailed footage reads lower for the same damage, so check the distribution on your own data. `summary` ends with the final answer: a `verdict` (`good` when at least 90% of sampled windows are clean and the frame rate and size are fine, `poor` when under half are clean, otherwise `usable`) and an `inference` sentence, for example "Usable: blur in 25% of sampled windows (from 1.7 s). Usable after trimming or filtering the flagged stretches. Looked at 24% of the file." It also holds a resolution label (`low`, `standard` or `high`), a frame-rate label (`ok`, `uneven`, `gaps` or `unknown`) and the share of sampled windows with no flag. Windows that cannot be decoded are listed under `errors` and skipped. The limits are
uncalibrated starting points, and the blur limit depends on resolution, so look at `measures`
for your own footage first. Intervals only cover the sampled windows.

## Check it yourself

`kur-describe transform aintropy/frame-quality` prints the parameter contract, and
`kur-list operators` includes it.

## A report for a folder of images

`image_quality_report(folder)` gives the same kind of answer for images that `video_quality_report`
gives for a video. It measures each image with the same frame-quality measures and returns the
files flagged for `blur`, `underexposed`, `overexposed` and `artifacts`, groups of near-duplicate
pictures (a 64-bit difference hash; copies within 2 bits count as the same picture, and the first
file of each group is kept), and a `summary` with `clean_fraction`, a `verdict` and a one-sentence
`inference`, for example "Usable: blur in 15% of images; duplicate in 18% of images. Usable after
removing the flagged files. Measured 61 of 61 images."

- It reads JPEG, PNG, BMP, WebP and PPM through PyAV (the `[video]` extra) and does not apply EXIF
  orientation. Files that cannot be read are listed under `unreadable` and skipped.
- At most `max_images` (500) images, evenly spread through the sorted file list, are measured.
- Frozen, cut and flicker need neighbouring frames, so they are not reported for separate images.
- Frames taken from a nearly static scene look alike, so they are grouped as duplicates. That is
  the intended answer for training data, but check it if your pictures come from video.
- Sharpness depends on resolution, so keep to one image size. Dark images also read as blurry,
  because darkening lowers edge contrast.

