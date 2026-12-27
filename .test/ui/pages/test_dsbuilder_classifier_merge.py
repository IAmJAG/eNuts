# ==================================================================================
"""Verification for DsBuilder._generateClassifier YOLO region merge behavior.

Run directly:  python .test/ui/pages/test_dsbuilder_classifier_merge.py

This test exercises:
  * DsBuilder._parseYoloAnnotation  (parsing + error handling)
  * A faithful standalone copy of the manifest merge loop from
    DsBuilder._generateClassifier  (region/image merge acceptance criteria)

It does NOT touch the real dataLab tree or the shipped classes.json manifest.
"""
# ==================================================================================
import json
import sys
import tempfile
from pathlib import Path

# ==================================================================================
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from eNuts.UI.pages.__dsBuilder import DsBuilder  # noqa: E402


# ------------------------------------------------------------------------------
# Helper: faithful copy of the manifest merge loop inside _generateClassifier.
# ------------------------------------------------------------------------------
def _merge_manifest(existing: dict, classToNames, classToRegions):
    mergedClasses = dict(existing.get("CLASSES", {})) if isinstance(existing, dict) else {}
    for cn, names in classToNames.items():
        entry = mergedClasses.get(cn)
        if not isinstance(entry, dict):
            entry = {"images": [], "regions": []}
            mergedClasses[cn] = entry
        images = entry.setdefault("images", [])
        manifestRegions = entry.setdefault("regions", [])
        for n in names:
            if n not in images:
                images.append(n)
        for r in classToRegions.get(cn, []):
            if not any(
                isinstance(existingR, dict)
                and existingR.get("x") == r["x"]
                and existingR.get("y") == r["y"]
                and existingR.get("w") == r["w"]
                and existingR.get("h") == r["h"]
                for existingR in manifestRegions
            ):
                manifestRegions.append(r)
        entry["images"] = sorted(set(images))
        mergedClasses[cn] = entry
    return {
        "VERSION": 1,
        "DATASET": existing.get("DATASET", "ds") if isinstance(existing, dict) else "ds",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {k: mergedClasses[k] for k in sorted(mergedClasses)},
    }


# ------------------------------------------------------------------------------
# Test cases
# ------------------------------------------------------------------------------
def _write_ann(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def test_parse_single_line():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "image001.txt"
        _write_ann(p, "0 0.498047 0.550694 0.757031 0.684722\n")
        regions = DsBuilder._parseYoloAnnotation(p)
    assert regions == [{"x": 0.498047, "y": 0.550694, "w": 0.757031, "h": 0.684722}], regions
    print("PASS test_parse_single_line")


def test_parse_multiple_lines():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "multi.txt"
        _write_ann(p, "0 0.5 0.3 0.2 0.1\n1 0.7 0.3 0.2 0.1\n")
        regions = DsBuilder._parseYoloAnnotation(p)
    assert regions == [
        {"x": 0.5, "y": 0.3, "w": 0.2, "h": 0.1},
        {"x": 0.7, "y": 0.3, "w": 0.2, "h": 0.1},
    ], regions
    print("PASS test_parse_multiple_lines")


def test_parse_skips_blank_lines():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "blank.txt"
        _write_ann(p, "\n0 0.5 0.3 0.2 0.1\n\n")
        regions = DsBuilder._parseYoloAnnotation(p)
    assert regions == [{"x": 0.5, "y": 0.3, "w": 0.2, "h": 0.1}], regions
    print("PASS test_parse_skips_blank_lines")


def test_parse_malformed_raises_with_file_and_line():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad.txt"
        _write_ann(p, "0 0.5 0.3 0.2\n")  # only 4 values
        try:
            DsBuilder._parseYoloAnnotation(p)
        except ValueError as ex:
            assert str(p) in str(ex), ex
            assert "1" in str(ex), ex
            print(f"PASS test_parse_malformed_raises_with_file_and_line :: {ex}")
            return
    raise AssertionError("expected ValueError for malformed line")


def test_parse_nonfloat_raises_with_file_and_line():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad.txt"
        _write_ann(p, "0 abc 0.3 0.2 0.1\n")
        try:
            DsBuilder._parseYoloAnnotation(p)
        except ValueError as ex:
            assert str(p) in str(ex), ex
            print(f"PASS test_parse_nonfloat_raises_with_file_and_line :: {ex}")
            return
    raise AssertionError("expected ValueError for non-float line")


def test_merge_no_annotation_still_processes_image():
    existing = {
        "VERSION": 1,
        "DATASET": "ds",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {"connectScreen": {"images": [], "regions": []}},
    }
    manifest = _merge_manifest(
        existing,
        {"connectScreen": ["image001.png"]},
        {"connectScreen": []},
    )
    assert manifest["CLASSES"]["connectScreen"]["images"] == ["image001.png"]
    assert manifest["CLASSES"]["connectScreen"]["regions"] == []
    assert manifest["VERSION"] == 1
    print("PASS test_merge_no_annotation_still_processes_image")


def test_merge_one_line_adds_one_region():
    existing = {
        "VERSION": 1,
        "DATASET": "ds",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {"connectScreen": {"images": [], "regions": []}},
    }
    manifest = _merge_manifest(
        existing,
        {"connectScreen": ["image001.png"]},
        {"connectScreen": [{"x": 0.498047, "y": 0.550694, "w": 0.757031, "h": 0.684722}]},
    )
    assert manifest["CLASSES"]["connectScreen"]["regions"] == [
        {"x": 0.498047, "y": 0.550694, "w": 0.757031, "h": 0.684722}
    ]
    print("PASS test_merge_one_line_adds_one_region")


def test_merge_multiple_lines_adds_every_unseen_region():
    existing = {
        "VERSION": 1,
        "DATASET": "ds",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {"connectScreen": {"images": [], "regions": []}},
    }
    manifest = _merge_manifest(
        existing,
        {"connectScreen": ["image001.png"]},
        {
            "connectScreen": [
                {"x": 0.5, "y": 0.3, "w": 0.2, "h": 0.1},
                {"x": 0.7, "y": 0.3, "w": 0.2, "h": 0.1},
            ]
        },
    )
    regions = manifest["CLASSES"]["connectScreen"]["regions"]
    assert len(regions) == 2, regions
    assert {"x": 0.5, "y": 0.3, "w": 0.2, "h": 0.1} in regions
    assert {"x": 0.7, "y": 0.3, "w": 0.2, "h": 0.1} in regions
    print("PASS test_merge_multiple_lines_adds_every_unseen_region")


def test_merge_existing_region_not_duplicated():
    existing = {
        "VERSION": 1,
        "DATASET": "ds",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {
            "connectScreen": {
                "images": ["image001.png"],
                "regions": [{"x": 0.498047, "y": 0.550694, "w": 0.757031, "h": 0.684722}],
            }
        },
    }
    manifest = _merge_manifest(
        existing,
        {"connectScreen": ["image002.png"]},
        {"connectScreen": [{"x": 0.498047, "y": 0.550694, "w": 0.757031, "h": 0.684722}]},
    )
    regions = manifest["CLASSES"]["connectScreen"]["regions"]
    assert len(regions) == 1, regions
    assert manifest["CLASSES"]["connectScreen"]["images"] == ["image001.png", "image002.png"]
    print("PASS test_merge_existing_region_not_duplicated")


def test_merge_equal_dimensions_different_position_kept_distinct():
    existing = {
        "VERSION": 1,
        "DATASET": "ds",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {"connectScreen": {"images": [], "regions": []}},
    }
    manifest = _merge_manifest(
        existing,
        {"connectScreen": ["image001.png", "image002.png"]},
        {
            "connectScreen": [
                {"x": 0.5, "y": 0.3, "w": 0.2, "h": 0.1},
                {"x": 0.7, "y": 0.3, "w": 0.2, "h": 0.1},
            ]
        },
    )
    regions = manifest["CLASSES"]["connectScreen"]["regions"]
    assert len(regions) == 2, regions
    print("PASS test_merge_equal_dimensions_different_position_kept_distinct")


def test_merge_existing_survive_subsequent_run():
    existing = {
        "VERSION": 1,
        "DATASET": "ds",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {
            "connectScreen": {
                "images": ["image001.png"],
                "regions": [{"x": 0.1, "y": 0.1, "w": 0.2, "h": 0.2}],
            },
            "otherScreen": {
                "images": ["old.png"],
                "regions": [{"x": 0.9, "y": 0.9, "w": 0.1, "h": 0.1}],
            },
        },
    }
    # Subsequent run adds nothing new for connectScreen; otherScreen untouched.
    manifest = _merge_manifest(
        existing,
        {},
        {},
    )
    assert manifest["CLASSES"]["connectScreen"]["images"] == ["image001.png"]
    assert manifest["CLASSES"]["connectScreen"]["regions"] == [
        {"x": 0.1, "y": 0.1, "w": 0.2, "h": 0.2}
    ]
    assert manifest["CLASSES"]["otherScreen"]["images"] == ["old.png"]
    assert manifest["CLASSES"]["otherScreen"]["regions"] == [
        {"x": 0.9, "y": 0.9, "w": 0.1, "h": 0.1}
    ]
    assert manifest["VERSION"] == 1
    assert manifest["DATASET"] == "ds"
    assert manifest["IMAGE_DIRECTORY"] == "screenshots/processed"
    print("PASS test_merge_existing_survive_subsequent_run")


def test_merge_schema_retained():
    existing = {
        "VERSION": 1,
        "DATASET": "lordnine",
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {"connectScreen": {"images": [], "regions": []}},
    }
    manifest = _merge_manifest(existing, {"connectScreen": ["a.png"]}, {"connectScreen": []})
    assert set(manifest.keys()) == {"VERSION", "DATASET", "IMAGE_DIRECTORY", "CLASSES"}
    assert set(manifest["CLASSES"]["connectScreen"].keys()) == {"images", "regions"}
    print("PASS test_merge_schema_retained")


def test_merge_class_id_not_included():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "x.txt"
        _write_ann(p, "42 0.25 0.25 0.5 0.5\n")
        regions = DsBuilder._parseYoloAnnotation(p)
    assert regions == [{"x": 0.25, "y": 0.25, "w": 0.5, "h": 0.5}], regions
    assert "class_id" not in regions[0]
    print("PASS test_merge_class_id_not_included")


if __name__ == "__main__":
    test_parse_single_line()
    test_parse_multiple_lines()
    test_parse_skips_blank_lines()
    test_parse_malformed_raises_with_file_and_line()
    test_parse_nonfloat_raises_with_file_and_line()
    test_merge_no_annotation_still_processes_image()
    test_merge_one_line_adds_one_region()
    test_merge_multiple_lines_adds_every_unseen_region()
    test_merge_existing_region_not_duplicated()
    test_merge_equal_dimensions_different_position_kept_distinct()
    test_merge_existing_survive_subsequent_run()
    test_merge_schema_retained()
    test_merge_class_id_not_included()
    print("\nALL TESTS PASSED")
