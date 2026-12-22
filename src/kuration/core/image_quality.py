"""A quality report for a folder of images, with the same verdict as ``video_quality_report``.

``image_quality_report(source)`` takes a directory (or a list of image paths) and answers:

1. What is it? How many images, how big (short side), how many could not be read.
2. How good are the pictures? The ``aintropy/frame-quality`` measures, one image at a time.
3. Which files are poor? Lists of files flagged for ``blur``, ``underexposed``, ``overexposed``
   and ``artifacts`` (block-grid compression), and groups of near-duplicate images.

``summary`` has the same final answer as the video report: ``clean_fraction`` (share of images
with no flag; the second and later copies in a duplicate group count as flagged), ``verdict``
(``good``, ``usable`` or ``poor``) and ``inference``, one sentence saying why and what to do.

Images are read through PyAV (the ``[video]`` extra), so JPEG, PNG, BMP and WebP all work.
EXIF orientation is not applied. At most ``max_images`` images, evenly spread through the sorted
file list, are measured; ``sampled`` in the result says how many. The temporal measures
(frozen, cut, flicker) do not apply to separate pictures, so they are not reported here; exact
repeats show up as duplicates instead. The limits are the ones used for video; the sharpness
limit depends on resolution, so compare images of one size.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

import numpy as np

from .frame_quality import OUTPUT_KEYS, FrameQuality
from .video_quality import HIGH_RESOLUTION_SHORT_SIDE, _positive, _RGBContext

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp", ".ppm", ".tif", ".tiff")
# Why these four issues (and not frozen, cut, flicker): they are the ones a single picture can
# show. Repeats are found by comparing pictures, which is what ``duplicates`` does.
ISSUES = ("blur", "underexposed", "overexposed", "artifacts", "duplicate")
# A perceptual hash of 64 bits: two images whose hashes differ in at most this many bits count
# as the same picture (re-encoded or slightly resized copies stay within 2 or 3 bits).
DUPLICATE_BITS = 2


def _read_rgb(path: str) -> np.ndarray:
    try:
        import av
    except ImportError as e:
        raise ImportError("image quality needs the optional extra: "
                          "pip install 'kuration-sdk[video]'") from e
    with av.open(path) as container:
        for frame in container.decode(video=0):
            return frame.to_ndarray(format="rgb24")
    raise ValueError("no picture found")


def _dhash(rgb: np.ndarray) -> int:
    """64-bit difference hash: does each cell of an 8x9 grid get brighter to the right?"""
    luma = rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    rows = np.array_split(np.arange(luma.shape[0]), 8)
    cols = np.array_split(np.arange(luma.shape[1]), 9)
    grid = np.array([[luma[np.ix_(r, c)].mean() for c in cols] for r in rows])
    bits = (grid[:, 1:] > grid[:, :-1]).ravel()
    return int("".join("1" if b else "0" for b in bits), 2)


def _duplicate_groups(hashes: list[int], paths: list[str]) -> list[list[str]]:
    parent = list(range(len(hashes)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            if (hashes[i] ^ hashes[j]).bit_count() <= DUPLICATE_BITS:
                parent[find(j)] = find(i)
    groups: dict[int, list[str]] = {}
    for i, path in enumerate(paths):
        groups.setdefault(find(i), []).append(path)
    return [g for g in groups.values() if len(g) > 1]


def _list_images(source: str | Path | Iterable[str | Path]) -> list[str]:
    if isinstance(source, (str, Path)):
        root = Path(source)
        if not root.is_dir():
            raise ValueError(f"image source {str(source)!r} is not a directory")
        found = [p for p in root.rglob("*") if p.suffix.lower() in IMAGE_EXTENSIONS]
        return sorted(str(p) for p in found)
    return [str(p) for p in source]


def _verdict(summary: dict[str, Any]) -> str:
    clean = summary["clean_fraction"]
    if clean is None:
        return "unknown"
    if clean < 0.5:
        return "poor"
    if clean >= 0.9 and summary["resolution"] != "low":
        return "good"
    return "usable"


def _inference(report: dict[str, Any], verdict: str) -> str:
    if verdict == "unknown":
        return "No image could be measured, so no verdict."
    parts = [f"{name} in {share:.0%} of images"
             for name, share in report["issue_fraction"].items() if share]
    if report["summary"]["resolution"] == "low":
        res = report["resolution"]
        parts.append(f"median short side {res['median_short_side']:.0f} px is below "
                     f"{res['min_short_side']}")
    if report["unreadable"]:
        parts.append(f"{len(report['unreadable'])} file(s) could not be read")
    advice = {"good": "Fine to use as is.",
              "usable": ("Usable after removing the flagged files."
                         if any(report["issue_fraction"].values())
                         else "Nothing is flagged to remove."),
              "poor": "Not suitable as is: remove the flagged files or recollect."}[verdict]
    found = "; ".join(parts) if parts else "no problems found"
    seen = f"Measured {report['sampled']['images']} of {report['images']} images."
    return f"{verdict.capitalize()}: {found}. {advice} {seen}"


def image_quality_report(source: str | Path | Iterable[str | Path], *, max_images: int = 500,
                         min_short_side: int = 224, blur_below: float = 20.0,
                         underexposed_below: float = 40.0, overexposed_above: float = 0.2,
                         artifacts_above: float = 1.25, max_listed: int = 50) -> dict:
    """Return a JSON-serializable quality report for a folder of images (or a list of paths).

    An image is flagged ``blur`` when its sharpness is below ``blur_below``, ``underexposed``
    when its mean brightness is below ``underexposed_below`` (0 to 255), ``overexposed`` when
    more than ``overexposed_above`` of its pixels are blown out, and ``artifacts`` when its
    blockiness is above ``artifacts_above``. Near-identical pictures are grouped under
    ``duplicates``. Files that cannot be read are listed under ``unreadable`` and skipped. At
    most ``max_listed`` file names are listed per issue; the counts are always complete.
    """
    max_images = int(_positive("max_images", max_images, integer=True))
    min_short_side = int(_positive("min_short_side", min_short_side, integer=True))
    max_listed = int(_positive("max_listed", max_listed, integer=True))
    limits = {"blur_below": blur_below, "underexposed_below": underexposed_below,
              "overexposed_above": overexposed_above, "artifacts_above": artifacts_above}
    for name, value in limits.items():
        _positive(name, value)

    paths = _list_images(source)
    if not paths:
        raise ValueError(f"no images found in {source!r}")
    total = len(paths)
    if total > max_images:
        chosen = sorted({int(round(x)) for x in np.linspace(0, total - 1, max_images)})
        paths = [paths[i] for i in chosen]

    transform = FrameQuality()
    rows, short_sides, ok_paths, hashes = [], [], [], []
    unreadable: list[dict[str, str]] = []
    for path in paths:
        try:
            rgb = _read_rgb(path)
            out = transform.transform_batch({"media:frame": rgb[None, None]}, _RGBContext())
        except Exception as exc:    # a broken file must not stop the report
            unreadable.append({"path": path, "error": str(exc)[:200]})
            continue
        rows.append({key: float(out[key][0]) for key in OUTPUT_KEYS})
        short_sides.append(min(rgb.shape[:2]))
        hashes.append(_dhash(rgb))
        ok_paths.append(path)

    flagged: dict[str, list[str]] = {name: [] for name in ISSUES}
    for row, path in zip(rows, ok_paths, strict=True):
        tests = {"blur": row["frame_sharpness_mean"] < blur_below,
                 "underexposed": row["frame_brightness_mean"] < underexposed_below,
                 "overexposed": row["frame_clipped_high_fraction"] > overexposed_above,
                 "artifacts": row["frame_blockiness_mean"] > artifacts_above}
        for name, hit in tests.items():
            if hit:
                flagged[name].append(path)
    groups = _duplicate_groups(hashes, ok_paths)
    extra = {p for g in groups for p in g[1:]}        # keep the first picture of each group
    flagged["duplicate"] = sorted(extra)
    flagged_any = {p for name in ISSUES for p in flagged[name]}
    measured = len(rows)
    clean = sum(p not in flagged_any for p in ok_paths)

    median_short = float(np.median(short_sides)) if short_sides else None
    report: dict[str, Any] = {
        "source": str(source) if isinstance(source, (str, Path)) else "<list of paths>",
        "images": total,
        "sampled": {"images": measured, "skipped": len(unreadable)},
        "unreadable": unreadable,
        "resolution": {"min_short_side": min_short_side, "median_short_side": median_short,
                       "smallest_short_side": min(short_sides) if short_sides else None,
                       "below_min_short_side": sum(s < min_short_side for s in short_sides)},
        "measures": ({key: float(np.mean([r[key] for r in rows])) for key in OUTPUT_KEYS}
                     if rows else {}),
        "issue_fraction": {name: (len(flagged[name]) / measured if measured else None)
                           for name in ISSUES},
        "issue_files": {name: flagged[name][:max_listed] for name in ISSUES},
        "duplicates": {"groups": [g[:max_listed] for g in groups[:max_listed]],
                       "group_count": len(groups)},
        "settings": {"max_images": max_images, "max_listed": max_listed, **limits,
                     "duplicate_bits": DUPLICATE_BITS},
    }
    report["summary"] = {
        "resolution": ("unknown" if median_short is None
                       else "low" if median_short < min_short_side
                       else "high" if median_short >= HIGH_RESOLUTION_SHORT_SIDE else "standard"),
        "clean_fraction": clean / measured if measured else None,
    }
    report["summary"]["verdict"] = _verdict(report["summary"])
    report["summary"]["inference"] = _inference(report, report["summary"]["verdict"])
    return report


__all__ = ["IMAGE_EXTENSIONS", "image_quality_report"]
