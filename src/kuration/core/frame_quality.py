"""Generic image-quality measures over the frames of each window (NumPy only).

``aintropy/frame-quality`` is a batch transform: for every window it reads the video frames
and returns a handful of plain numbers, so ``.filter(...)``, ``.bin(...)`` and the selection
methods can use them like any other measure. Nothing here depends on a game, a robot or a
camera model, so it applies to any footage a pipeline can read:

``frame_sharpness_mean``, ``frame_sharpness_min``
    Variance of the Laplacian of the luma image (higher is sharper). Blur lowers it.
    Why: motion blur, defocus and a smeared lens hide the details a vision model must learn
    from (edges, small objects, hands and tools), and labels on such frames are noisy. The
    mean ranks windows; the minimum catches a window that is mostly sharp but has one bad frame.
``frame_brightness_mean``, ``frame_contrast_mean``
    Mean and standard deviation of the luma image, on a 0 to 255 scale.
    Why: very dark or washed-out footage (night, a covered lens, fog, a lights-off room) carries
    little signal, and a dataset skewed to one lighting condition generalises badly. Brightness
    and contrast also let you bin windows to balance lighting across a training set.
``frame_dark_fraction``
    Share of the window's frames whose mean luma is below ``dark_threshold`` (black frames).
    Why: black frames come from camera start-up, a covered lens, a dropped feed or an encoder
    fill. They are cheap to find and should almost never be training data.
``frame_clipped_high_fraction``, ``frame_clipped_low_fraction``
    Share of pixels at or above ``high_clip`` (blown out) or at or below ``low_clip`` (crushed
    to black), averaged over the window's frames.
    Why: the mean brightness can look fine while half the picture is lost to glare or shadow.
    Clipped pixels have no detail left to recover, so this catches backlight, a window in the
    scene, welding or a flashlight, and under-exposure that the mean alone would miss.
``frame_frozen_fraction``
    Share of consecutive frame pairs whose mean absolute luma difference is at most
    ``frozen_threshold`` (a frozen, stalled or duplicated stream). A one-frame window has no
    pairs and reports ``0.0``.
    Why: a stalled camera, a repeated frame from a dropped network packet or a duplicated
    segment gives many near-identical frames. They add cost and no new information, and for
    motion or action learning they look like "nothing happens". It means "no change", so a
    still scene reads as frozen too; read it together with the other measures.
``frame_blockiness_mean``
    Compression-artifact measure: the mean luma step across 8-pixel block borders divided by the
    mean step inside blocks, over both directions. About ``1.0`` means no visible block grid;
    heavily compressed video reads higher (capped at 20). Flat or too-small frames report ``1.0``.
    Why: footage that was re-encoded at a low bit rate or uploaded through a chat or streaming
    service shows a visible 8x8 grid. A model can learn the grid instead of the scene, and it
    hides fine detail. Sharpness alone misses this, because block edges add false "sharpness".

``frame_noise_mean``
    Estimated standard deviation of sensor noise in grey levels (0 to 255), from Immerkaer's fast
    noise estimate: a Laplacian-difference filter that responds to noise and almost not to edges,
    averaged over the window's frames.
    Why: dark, high-gain or heavily compressed footage is noisy, and noise hides fine detail,
    wastes bits and looks like texture to a model. Sharpness cannot see it, because noise adds
    edges and reads as sharper. Bright, clean footage reads near 1 to 2; strongly textured
    footage reads a little too high, since texture leaks into the estimate.

``frame_cut_max``
    Largest mean absolute luma change between two neighbouring frames of the window, in grey
    levels (0 to 255). A one-frame window reports ``0.0``.
    Why: in one continuous recording nothing changes this much between frames, so a large value
    marks a cut, a splice, a restart or a corrupt frame. For a robot demonstration a cut means
    the episode is not one continuous take. Normal motion stays small; a fast pan can read high.
``frame_flicker_std``
    Frame-to-frame jitter of the window's mean brightness, in grey levels, from its second
    difference (zero for a steady level or a fade). A one- or two-frame window reports ``0.0``.
    Why: mains-powered lights, auto-exposure hunting and unstable gain make brightness pulse
    from frame to frame. Models see the pulse as motion, and it breaks frame-difference and
    optical-flow features. A steady fade is a trend, not flicker, so it reads zero.

Sharpness depends on resolution, so compare it between footage of the same size. The defaults
are starting points, not calibrated limits; look at the distribution on your own data first.
"""
from __future__ import annotations

from typing import Any

import numpy as np

COMPONENT_NAME = "aintropy/frame-quality"

OUTPUT_KEYS = (
    "frame_sharpness_mean",
    "frame_sharpness_min",
    "frame_brightness_mean",
    "frame_contrast_mean",
    "frame_dark_fraction",
    "frame_clipped_high_fraction",
    "frame_clipped_low_fraction",
    "frame_frozen_fraction",
    "frame_blockiness_mean",
    "frame_noise_mean",
    "frame_cut_max",
    "frame_flicker_std",
)

PARAMETERS: dict[str, Any] = {
    "type": "object",
    "properties": {
        "dark_threshold": {"type": "number", "minimum": 0, "maximum": 255, "default": 20},
        "high_clip": {"type": "number", "minimum": 1, "maximum": 255, "default": 250},
        "low_clip": {"type": "number", "minimum": 0, "maximum": 254, "default": 5},
        "frozen_threshold": {"type": "number", "minimum": 0, "maximum": 255, "default": 0.5},
    },
    "additionalProperties": False,
}

_RGB_WEIGHTS = np.array([0.299, 0.587, 0.114], dtype=np.float32)   # ITU-R BT.601 luma


def _number(name: str, value: Any, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"frame-quality {name} must be a number, got {value!r}")
    value = float(value)
    if not low <= value <= high or value != value:
        raise ValueError(f"frame-quality {name} must be between {low:g} and {high:g}, got {value:g}")
    return value


def _luma(frame: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Float32 luma image of one HxWx3 frame on a 0 to 255 scale."""
    if frame.ndim != 3 or frame.shape[2] != 3:
        raise ValueError(f"frame-quality needs HxWx3 frames, got shape {frame.shape}")
    if frame.dtype != np.uint8:      # the limits assume 0 to 255; other scales would mislead
        raise ValueError(f"frame-quality needs uint8 frames on a 0 to 255 scale, got {frame.dtype}")
    return frame.astype(np.float32, copy=False) @ weights


def _blockiness(luma: np.ndarray, block: int = 8) -> float:
    """Mean luma step on block borders over the mean step inside blocks (1.0 = no block grid).

    Block codecs (JPEG, MPEG-4, H.264) quantise 8x8 or 16x16 blocks separately, so at low bit
    rates the picture steps more across block borders than inside them. Natural detail has no
    preferred grid, so its ratio stays near 1.0.
    """
    ratios = []
    for axis in (0, 1):
        if luma.shape[axis] < 2 * block + 1:
            continue
        step = np.abs(np.diff(luma, axis=axis))
        index = np.arange(step.shape[axis])
        border = (index % block) == block - 1
        along = np.moveaxis(step, axis, 0)
        inside, edge = float(along[~border].mean()), float(along[border].mean())
        if inside <= 1e-6 and edge <= 1e-6:
            ratios.append(1.0)          # flat: no steps anywhere, so no visible grid
        else:                           # a perfectly blocky image has no steps inside blocks
            ratios.append(min(edge / max(inside, 0.05), 20.0))
    return float(np.mean(ratios)) if ratios else 1.0


def _noise_sigma(luma: np.ndarray) -> float:
    """Immerkaer's fast noise estimate (CVIU 1996): noise standard deviation in grey levels."""
    if luma.shape[0] < 3 or luma.shape[1] < 3:
        return 0.0
    n = (luma[:-2, :-2] - 2 * luma[:-2, 1:-1] + luma[:-2, 2:]
         - 2 * luma[1:-1, :-2] + 4 * luma[1:-1, 1:-1] - 2 * luma[1:-1, 2:]
         + luma[2:, :-2] - 2 * luma[2:, 1:-1] + luma[2:, 2:])
    return float(np.sqrt(np.pi / 2.0) * np.abs(n).mean() / 6.0)


def _flicker(brightness: list[float]) -> float:
    """Frame-to-frame brightness jitter, in grey levels.

    Uses the second difference of the per-frame mean brightness, which is zero for a steady
    level, a fade or any straight-line change, and small for the slow changes real motion
    causes, but large when brightness alternates. Scaled so that independent jitter of
    standard deviation s reads s.
    """
    if len(brightness) < 3:
        return 0.0
    y = np.asarray(brightness, dtype=np.float64)
    d = y[1:-1] - (y[:-2] + y[2:]) / 2.0
    return float(np.sqrt((d ** 2).mean() / 1.5))


def _laplacian_variance(luma: np.ndarray) -> float:
    if luma.shape[0] < 3 or luma.shape[1] < 3:
        return 0.0
    centre = luma[1:-1, 1:-1]
    laplacian = (luma[:-2, 1:-1] + luma[2:, 1:-1] + luma[1:-1, :-2] + luma[1:-1, 2:]
                 - 4.0 * centre)
    return float(laplacian.var())


class FrameQuality:
    """Batch transform: image-quality numbers for every window of video frames."""

    FRAMES_ROLE = "media:frame"

    def __init__(self, dark_threshold: float = 20, high_clip: float = 250, low_clip: float = 5,
                 frozen_threshold: float = 0.5):
        self.dark_threshold = _number("dark_threshold", dark_threshold, 0, 255)
        self.high_clip = _number("high_clip", high_clip, 1, 255)
        self.low_clip = _number("low_clip", low_clip, 0, 254)
        self.frozen_threshold = _number("frozen_threshold", frozen_threshold, 0, 255)
        if self.low_clip >= self.high_clip:
            raise ValueError("frame-quality low_clip must be below high_clip")

    def _window(self, frames: np.ndarray, weights: np.ndarray) -> list[float]:
        sharpness, brightness, contrast, blocky, noise = [], [], [], [], []
        cut = 0.0
        high = low = 0.0
        dark = frozen = pairs = 0
        previous = None
        for frame in frames:   # one frame at a time keeps memory bounded for large windows
            # Luma only: brightness, edges and block steps are all luminance effects, and one
            # channel is a third of the work of three.
            luma = _luma(frame, weights)
            mean = float(luma.mean())
            sharpness.append(_laplacian_variance(luma))   # blur: edges lose energy
            brightness.append(mean)
            contrast.append(float(luma.std()))
            blocky.append(_blockiness(luma))
            noise.append(_noise_sigma(luma))
            dark += mean < self.dark_threshold             # black or near-black frame
            # Clipped share is per pixel, so a half-blown frame counts even if its mean is fine.
            high += float((luma >= self.high_clip).mean())
            low += float((luma <= self.low_clip).mean())
            if previous is not None:
                pairs += 1
                # Mean absolute change between neighbours: near zero means a repeated frame.
                change = float(np.abs(luma - previous).mean())
                frozen += change <= self.frozen_threshold
                cut = max(cut, change)
            previous = luma
        count = len(sharpness)
        if count == 0:
            raise ValueError("frame-quality got a window with no frames")
        return [float(np.mean(sharpness)), float(np.min(sharpness)), float(np.mean(brightness)),
                float(np.mean(contrast)), dark / count, high / count, low / count,
                frozen / pairs if pairs else 0.0, float(np.mean(blocky)),
                float(np.mean(noise)), cut, _flicker(brightness)]

    def transform_batch(self, batch, ctx):
        typed = hasattr(ctx, "input_token")
        token = ctx.input_token(self.FRAMES_ROLE) if typed else self.FRAMES_ROLE
        frames_batch = batch[token]   # (N, T, H, W, 3)
        color_space = str(ctx["schema"].media[token.split(":", 1)[1]].color_space).upper()
        weights = _RGB_WEIGHTS[::-1] if color_space == "BGR" else _RGB_WEIGHTS
        rows = [self._window(frames, weights) for frames in frames_batch]
        table = np.asarray(rows, dtype=np.float64).reshape(len(rows), len(OUTPUT_KEYS))
        return {key: table[:, i] for i, key in enumerate(OUTPUT_KEYS)}


def frame_quality(pipeline, **params):
    """Compose ``aintropy/frame-quality`` into a pipeline; keyword knobs are its parameters."""
    return pipeline.transform(COMPONENT_NAME, **params)


def register() -> None:
    """Idempotently register the transform and the ``.frame_quality()`` operator."""
    from ._registration import needs_registration
    from .registry import default_registry, register_operator
    from .transforms import register_batch_transform

    common: dict[str, Any] = {
        "version": "1", "package": "kuration-sdk", "stability": "experimental",
        "documentation": "https://kuration-ai.github.io/kuration-sdk/frame-quality/"}
    if needs_registration(default_registry, "transform", COMPONENT_NAME, FrameQuality):
        register_batch_transform(
            COMPONENT_NAME, FrameQuality,
            description="Sharpness, exposure, black-frame and frozen-frame measures per window",
            outputs=OUTPUT_KEYS, inputs=("media:frame",),
            media_requirements={"kind": "video-frame", "layout": "HWC"},
            resources={"num_gpus": 0}, parameters=PARAMETERS, **common)
    if needs_registration(default_registry, "operator", COMPONENT_NAME, frame_quality):
        register_operator(
            COMPONENT_NAME, frame_quality,
            description="Measure image quality (blur, exposure, black and frozen frames)",
            parameters=PARAMETERS, **common)


register()

__all__ = ["COMPONENT_NAME", "FrameQuality", "OUTPUT_KEYS", "PARAMETERS", "frame_quality",
           "register"]
