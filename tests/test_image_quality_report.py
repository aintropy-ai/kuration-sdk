"""image_quality_report: per-image measures, flagged files, duplicates and the verdict."""
from __future__ import annotations

import json

import numpy as np
import pytest

from kuration import image_quality_report

H, W = 64, 96


def write_ppm(path, rgb):
    path.write_bytes(b"P6\n%d %d\n255\n" % (rgb.shape[1], rgb.shape[0]) + rgb.tobytes())


def scene(seed):
    """A smooth picture with a few soft shapes, different for each seed."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + 110
    for _ in range(4):
        cy, cx, r = rng.uniform(0, H), rng.uniform(0, W), rng.uniform(8, 20)
        img += (np.exp(-((y - cy) ** 2 + (x - cx) ** 2) / (2 * r * r))[..., None]
                * rng.uniform(-90, 90, 3))
    img += rng.normal(0, 6, img.shape)           # a little texture so it reads as sharp
    return np.clip(img, 0, 255).astype(np.uint8)


@pytest.fixture
def folder(tmp_path):
    for i in range(10):
        write_ppm(tmp_path / f"ok_{i:02d}.ppm", scene(i))
    return tmp_path


def test_a_clean_folder_is_good_and_fully_described(folder):
    report = image_quality_report(folder, min_short_side=32)
    assert report["images"] == 10 and report["sampled"] == {"images": 10, "skipped": 0}
    assert report["summary"]["verdict"] == "good" and report["summary"]["clean_fraction"] == 1.0
    assert all(v == 0 for v in report["issue_fraction"].values())
    assert report["duplicates"]["group_count"] == 0
    assert "Good: no problems found" in report["summary"]["inference"]
    json.dumps(report)


def test_blurred_dark_and_blown_out_images_are_listed_by_name(folder):
    write_ppm(folder / "dark.ppm", (scene(1) * 0.1).astype(np.uint8))
    write_ppm(folder / "white.ppm", np.full((H, W, 3), 255, np.uint8))
    write_ppm(folder / "flat.ppm", np.full((H, W, 3), 128, np.uint8))     # no detail: blur
    report = image_quality_report(folder, min_short_side=32)
    names = {k: sorted(p.rsplit("/", 1)[-1] for p in v) for k, v in report["issue_files"].items()}
    assert "dark.ppm" in names["underexposed"] and "white.ppm" in names["overexposed"]
    assert "flat.ppm" in names["blur"]
    assert report["summary"]["verdict"] == "usable"           # 3 of 13 flagged
    assert "underexposed in" in report["summary"]["inference"]


def test_near_duplicates_are_grouped_and_only_the_extra_copies_are_flagged(folder):
    write_ppm(folder / "ok_00_copy.ppm", scene(0))
    report = image_quality_report(folder, min_short_side=32)
    assert report["duplicates"]["group_count"] == 1
    assert {p.rsplit("/", 1)[-1] for p in report["duplicates"]["groups"][0]} == {
        "ok_00.ppm", "ok_00_copy.ppm"}
    assert [p.rsplit("/", 1)[-1] for p in report["issue_files"]["duplicate"]] == ["ok_00_copy.ppm"]


def test_unreadable_files_are_listed_and_skipped(folder):
    (folder / "broken.ppm").write_bytes(b"not an image")
    report = image_quality_report(folder, min_short_side=32)
    assert [u["path"].rsplit("/", 1)[-1] for u in report["unreadable"]] == ["broken.ppm"]
    assert report["sampled"]["images"] == 10 and "could not be read" in report[
        "summary"]["inference"]


def test_a_mostly_bad_folder_is_poor(tmp_path):
    for i in range(6):
        write_ppm(tmp_path / f"d{i}.ppm", (scene(i) * 0.1).astype(np.uint8))
    write_ppm(tmp_path / "ok.ppm", scene(9))
    report = image_quality_report(tmp_path, min_short_side=32)
    assert report["summary"]["verdict"] == "poor"
    assert "Not suitable as is" in report["summary"]["inference"]


def test_small_images_are_labelled_low_resolution(folder):
    report = image_quality_report(folder)                      # default min short side 224
    assert report["summary"]["resolution"] == "low"
    assert report["summary"]["verdict"] == "usable"
    assert "below 224" in report["summary"]["inference"]


def test_max_images_samples_evenly_and_says_so(folder):
    report = image_quality_report(folder, max_images=4, min_short_side=32)
    assert report["images"] == 10 and report["sampled"]["images"] == 4
    assert "Measured 4 of 10 images" in report["summary"]["inference"]


def test_a_list_of_paths_works_and_bad_input_is_rejected(folder, tmp_path):
    paths = sorted(folder.glob("*.ppm"))[:3]
    assert image_quality_report(paths, min_short_side=32)["images"] == 3
    with pytest.raises(ValueError, match="not a directory"):
        image_quality_report(tmp_path / "missing")
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(ValueError, match="no images"):
        image_quality_report(empty)
    with pytest.raises(ValueError, match="max_images"):
        image_quality_report(folder, max_images=0)
