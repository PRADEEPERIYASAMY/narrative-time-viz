"""
Unit tests for Weeks 15-16: the supplemental-novel importer (a Project
Gutenberg file made readable by the HUM19UK pipeline) and the Pride and
Prejudice study's calendar helpers.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import import_supplemental as imp  # noqa: E402
from src import pride_and_prejudice as pp  # noqa: E402

PROSE = " ".join(["The parson rode to the market town and spoke to every farmer he met on the way."] * 20)

GUTENBERG = f"""The Project Gutenberg eBook of A Test History

This eBook is for the use of anyone anywhere in the United States.

*** START OF THE PROJECT GUTENBERG EBOOK A TEST HISTORY ***

A TEST HISTORY
BY A. N. AUTHOR

CONTENTS
CHAPTER I. Of the Parson
CHAPTER II. Of the Squire

PREFACE
The reader is asked to forgive this short preface.

CHAPTER I. Of the Parson

{PROSE}

CHAPTER II. Of the Squire

{PROSE}

*** END OF THE PROJECT GUTENBERG EBOOK A TEST HISTORY ***

Section 1. General Terms of Use and Redistributing Project Gutenberg works
"""


def test_the_novel_starts_after_the_contents_list():
    text, cut = imp.prepare(GUTENBERG.encode("utf-8"), "A Test History", "A. N. Author", 1749,
                            "Project Gutenberg #0")
    assert "CONTENTS" in cut and "PREFACE" in cut
    body = text.split("<text>")[1]
    assert body.lstrip().startswith("CHAPTER I. Of the Parson")
    assert "Project Gutenberg" not in body and "General Terms" not in text


def test_imported_file_reads_like_a_corpus_novel(tmp_path):
    src = tmp_path / "pg0.txt"
    src.write_text(GUTENBERG, encoding="utf-8")
    row = imp.import_novel(src, "A Test History", "A. N. Author", 1749, "Project Gutenberg #0",
                           out_dir=tmp_path / "out")
    assert row["filename"] == "1749_a_test_history.txt"
    assert row["divisions"] == 2 and row["words"] > 300
    assert "no title" not in row["warnings"]
    from src.preprocess import parse_novel
    novel = parse_novel(tmp_path / "out" / row["filename"])
    assert (novel.title, novel.author, novel.year) == ("A Test History", "A. N. Author", 1749)
    manifest = list(csv.DictReader(open(tmp_path / "out" / "manifest.csv", encoding="utf-8")))
    assert [m["filename"] for m in manifest] == ["1749_a_test_history.txt"]
    # importing again replaces the manifest row rather than duplicating it
    imp.import_novel(src, "A Test History", "A. N. Author", 1749, "Project Gutenberg #0", out_dir=tmp_path / "out")
    assert len(list(csv.DictReader(open(tmp_path / "out" / "manifest.csv", encoding="utf-8")))) == 1


def test_a_text_without_headings_is_kept_whole():
    assert imp.find_opening("Just prose, " * 100) == 0


def test_present_is_interpolated_between_hand_coded_anchors():
    line = [(13, 2.57), (25, 3.8), (27, 6.0)]
    assert pp.present_at(line, 5) == 2.57           # before the first anchor: flat
    assert pp.present_at(line, 26) == 4.9           # halfway from Christmas to March
    assert pp.present_at(line, 40) == 6.0           # after the last: flat


def test_present_line_keeps_the_latest_anchor_per_chapter():
    cal = [{"refers_to": "present", "chapter": 27, "story_month": 5.0},
           {"refers_to": "present", "chapter": 27, "story_month": 6.0},
           {"refers_to": "past", "chapter": 27, "story_month": 3.8},
           {"refers_to": "present", "chapter": 13, "story_month": 2.57}]
    assert pp.present_line(cal) == [(13, 2.57), (27, 6.0)]
