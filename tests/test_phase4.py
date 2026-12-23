"""
Unit tests for Phase 4: the narration-only reading of story time, the pace
trend's measures, and the deep analysis (the ten-novel set, corpus
percentiles, and the scoring of the hand audit).
"""
import csv
import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import analyze_pace, deep_analysis  # noqa: E402
from src.viz import data  # noqa: E402
from tests.test_viz import _tiny_db  # noqa: E402


def test_dialogue_is_told_by_its_quotation_marks():
    assert data.is_dialogue('"A week later," she said.')
    assert data.is_dialogue("“Well?”")
    assert data.is_dialogue("'Off with her head!' the Queen shouted.")
    assert not data.is_dialogue("He's gone, and the house is quiet.")
    assert not data.is_dialogue(None)


def test_narration_only_leaves_out_story_time_stated_in_speech(tmp_path):
    _tiny_db(tmp_path).close()
    path = tmp_path / "tiny.db"
    conn = sqlite3.connect(path)
    conn.execute("""INSERT INTO sentences (id, novel_id, text) VALUES (103, 1, '"A week later," she said.')""")
    conn.execute("""INSERT INTO temporal_events (id, novel_id, sentence_id, granularity, event_type, confidence,
                    detail) VALUES (7, 1, 103, 'sentence', 'explicit_marker', 0.9,
                    '{"phrases": ["a week later"], "categories": ["forward_jump"]}')""")
    conn.execute("""INSERT INTO granularity_comparison (novel_id, event_id, signal, word_position, visible_at_word)
                    VALUES (1, 7, 'x', 700, 1)""")
    conn.commit()
    conn.close()
    ro = data.connect(path)
    every = data.load_timeline(ro, "t.txt")["scenes"][1]
    narration = data.load_timeline(ro, "t.txt", narration_only=True)["scenes"][1]
    # 4 dated days + "two days later" in narration; "a week later" is speech
    assert every["story_days"] == 13 and narration["story_days"] == 6
    # labels are the engine's either way
    assert every["label"] == narration["label"] == "jump"


def test_novel_pace_reads_median_and_pooled():
    scenes = [{"story_days": 2, "words": 1000, "dated_span_days": 2, "cue_days": []},
              {"story_days": 10, "words": 1000, "dated_span_days": None, "cue_days": [("ten days later", 10)]},
              {"story_days": 30, "words": 3000, "dated_span_days": 20, "cue_days": [("ten days later", 10)]},
              {"story_days": None, "words": 5000, "dated_span_days": None, "cue_days": []}]
    p = analyze_pace.novel_pace(scenes)
    assert p == {"timed_scenes": 3, "median_pace": 10, "pooled_pace": 42 / 5}
    assert analyze_pace.novel_pace(scenes, analyze_pace._dates_only)["timed_scenes"] == 2
    # jump cues alone: 10 days in 1,000 words and 10 in 3,000
    assert analyze_pace.novel_pace(scenes, analyze_pace._cues_only)["median_pace"] == pytest.approx(20 / 3)


def test_partial_spearman_removes_a_shared_cause():
    # x and y both follow z; once z is partialled out nothing is left
    z = list(range(40))
    df = pd.DataFrame({"z": z, "x": [v + (3 if i % 2 else -3) for i, v in enumerate(z)],
                       "y": [v + (2 if i % 3 else -4) for i, v in enumerate(z)]})
    raw, _ = analyze_pace.partial_spearman(df, "x", "y", [])
    partial, _ = analyze_pace.partial_spearman(df, "x", "y", ["z"])
    assert raw > 0.9 and abs(partial) < raw / 2


def test_deep_set_meets_the_sow():
    # SOW: "5-10 representative novels (covering different decades, authors,
    # styles)"; Weeks 15-16: plus one novel for each decade the ten left out
    # (the 1820s, 1830s, 1850s), at the supervisor's request -- so every
    # decade of the century is now represented
    assert 5 <= len(deep_analysis.DEEP_SET) <= 13
    assert {fn[:3] + "0" for fn in deep_analysis.DEEP_SET} == {str(y) for y in range(1800, 1900, 10)}
    assert {"1826.txt", "1837.txt", "1855.txt"} <= set(deep_analysis.DEEP_SET)
    assert set(deep_analysis.FORMS) == set(deep_analysis.DEEP_SET)
    assert len(set(deep_analysis.FORMS.values())) == len(deep_analysis.FORMS)


def test_audit_rounds_cover_the_set_once():
    # each deep-analysis novel is audited in exactly one round
    drawn = [fn for _, novels in deep_analysis.AUDIT_ROUNDS for fn in novels]
    assert sorted(drawn) == sorted(deep_analysis.DEEP_SET)


def test_percentiles_are_midranks_and_keep_missing_values():
    cols = {c: [1.0, 2.0, 3.0, None] for c, _, _ in deep_analysis.MEASURES}
    pct = deep_analysis.percentiles(pd.DataFrame({"filename": list("abcd"), **cols}))
    col = deep_analysis.MEASURES[0][0]
    assert list(pct[col][:3].round(1)) == [16.7, 50.0, 83.3] and pd.isna(pct[col][3])


def test_densest_window_finds_the_cluster():
    assert deep_analysis._densest_window([5, 75, 76, 79, 83, 90]) == (75, 4)
    assert deep_analysis._densest_window([]) == (None, 0)


def test_audit_scores_strict_and_lenient(tmp_path, monkeypatch):
    path = tmp_path / "audit.csv"
    rows = [("flashback", 1.0, "correct", "recollection"),
            ("flashback", 1.0, "incorrect", "back-reference: in passing"),
            ("flashback", 0.6, "incorrect", "sequence: when he had gone"),
            ("flashback", 0.6, "unclear", ""),
            ("flashforward", 0.6, "incorrect", "conditional: it would vex me")]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, deep_analysis.AUDIT_FIELDS)
        w.writeheader()
        for i, (kind, conf, judgment, note) in enumerate(rows, 1):
            w.writerow({"item": i, "novel": "Dracula", "kind": kind, "confidence": conf, "tense_reversal": 1,
                        "cue": int(conf > 0.7), "sustained": 1, "in_dialogue": 0, "judgment": judgment, "note": note})
    monkeypatch.setattr(deep_analysis, "AUDIT", path)
    res = deep_analysis.score_audit()
    assert res["unclear"] == 1
    assert res["flashbacks"]["judged"] == 3 and res["flashbacks"]["precision"] == pytest.approx(1 / 3, abs=1e-3)
    assert res["flashbacks"]["lenient"] == pytest.approx(2 / 3, abs=1e-3)
    assert res["flashbacks_by_confidence"][1.0]["precision"] == 0.5
    assert res["flashforward_errors"] == [("conditional", 1)]


def test_audit_rejects_an_unknown_judgment(tmp_path, monkeypatch):
    path = tmp_path / "audit.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, deep_analysis.AUDIT_FIELDS)
        w.writeheader()
        w.writerow({"item": 1, "kind": "flashback", "confidence": 1.0, "judgment": "maybe"})
    monkeypatch.setattr(deep_analysis, "AUDIT", path)
    with pytest.raises(ValueError):
        deep_analysis.score_audit()


def test_reader_titles_from_corpus_headers():
    # the dashboard shows a reader's title, not the corpus header
    assert data.pretty_title("PRIDE AND PREJUDICE: A NOVEL. IN THREE VOLUMES.") == "Pride and Prejudice"
    assert data.pretty_title("The Loyalists, Vol. 1-3, An Historical Novel") == "The Loyalists"
    assert data.pretty_title("Richelieu, v. 1/3 A Tale of France") == "Richelieu"
    assert data.pretty_title("Isabella. A Novel") == "Isabella"
    assert data.pretty_title("The Antiquary, Complete") == "The Antiquary"
    assert data.pretty_title("Wuthering Heights") == "Wuthering Heights"
    assert data.pretty_author("CHARLES DICKENS") == "Charles Dickens"
    assert data.pretty_author("Mrs. Sherwood <AKA: Mrs. Mary Martha Sherwood>") == "Mrs. Sherwood"
    assert data.pretty_author("Mary Augusta Ward (Mrs. Humphry Ward") == "Mary Augusta Ward"
