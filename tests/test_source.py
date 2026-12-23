"""
Unit tests for "back to the text" (Weeks 15-16): every mark in the views
leads to its sentence, shown in its paragraph (or a window of sentences)
with the cue words marked, and to a reading page for its chapter.
Builds a tiny two-chapter novel with real text offsets.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import db  # noqa: E402
from src.viz import data, reader  # noqa: E402

CH1 = "CHAPTER I\n\nIt was a fine day. She walked out.\n\nShe remembered the ball. It had been long ago."
CH2 = "\n\nCHAPTER II\n\nTwo years later, he came back. Nobody knew him."
TEXT = CH1 + CH2


def _novel(tmp_path, paragraphs=True):
    path = tmp_path / "n.db"
    conn = db.get_connection(path)
    conn.execute("""INSERT INTO novels (id, filename, title, author, year, word_count, analysis_eligible, cleaned_text)
                    VALUES (1, 'n.txt', 'A TALE: IN TWO VOLUMES.', 'ANON', 1850, 30, 1, ?)""", (TEXT,))
    conn.execute("INSERT INTO divisions (id, novel_id, title, start_char) VALUES (10, 1, 'CHAPTER I', 0)")
    conn.execute("INSERT INTO divisions (id, novel_id, title, start_char) VALUES (11, 1, 'CHAPTER II', ?)",
                 (TEXT.index("CHAPTER II"),))
    conn.execute("INSERT INTO pages (id, novel_id, page_number, char_offset) VALUES (5, 1, '47', 0)")
    sentences = ["It was a fine day.", "She walked out.", "She remembered the ball.", "It had been long ago.",
                 "Two years later, he came back.", "Nobody knew him."]
    for i, s in enumerate(sentences):
        start = TEXT.index(s)
        conn.execute("""INSERT INTO sentences (id, novel_id, division_id, page_id, sentence_index, text,
                        start_char, end_char) VALUES (?, 1, ?, 5, ?, ?, ?, ?)""",
                     (100 + i, 10 if i < 4 else 11, i, s, start, start + len(s)))
    levels = [("paragraph", 0, 0, 10)] if paragraphs else []
    levels += [("page", 0, 0, 30)]
    conn.executemany("""INSERT INTO granularity_units (novel_id, level, unit_index, start_word, end_word)
                        VALUES (1, ?, ?, ?, ?)""", levels)
    conn.commit()
    conn.close()
    return data.connect(path)


def test_a_reference_round_trips():
    ref = json.loads(data.source_ref(3, "long ago"))
    assert ref == {"s": 3, "c": "long ago", "d": None}
    scene = {"cue_refs": [(4, "two years later"), (4, "two years later")], "division_id": 11}
    assert json.loads(data.scene_ref(scene)) == {"s": 4, "c": "two years later", "d": 11}
    assert json.loads(data.scene_ref({"cue_refs": [], "division_id": 11})) == {"s": None, "c": "", "d": 11}


def test_cue_words_are_marked_in_the_sentence():
    spans = data.cue_spans("It had been long  ago, Long Ago.", "long ago")
    assert [t for t, cue in spans if cue] == ["long  ago", "Long Ago"]
    assert data.cue_spans("No cue here.", "no cue phrase") == [("No cue here.", False)]


def test_the_sentence_comes_back_in_its_paragraph(tmp_path):
    src = data.source(_novel(tmp_path), "n.txt", 3, "long ago")
    assert [c["index"] for c in src["context"]] == [2, 3]          # its paragraph only
    assert src["unit"] == "paragraph" and src["paragraph_in_chapter"] == 3  # heading, then two paragraphs
    assert (src["chapter"], src["sentence_in_chapter"], src["chapter_sentences"]) == ("CHAPTER I", 4, 4)
    assert src["page"] == "47" and src["title"] == "A Tale"
    target = next(c for c in src["context"] if c["target"])
    assert [t for t, cue in target["spans"] if cue] == ["long ago"]


def test_without_paragraphs_a_window_that_stays_in_the_chapter(tmp_path):
    src = data.source(_novel(tmp_path, paragraphs=False), "n.txt", 3)
    assert src["unit"] == "passage" and src["paragraph_in_chapter"] is None
    assert [c["index"] for c in src["context"]] == [0, 1, 2, 3]   # not into chapter II


def test_the_reading_page_shows_the_chapter_and_marks_the_sentence(tmp_path):
    conn = _novel(tmp_path)
    ch = data.chapter_text(conn, "n.txt", sentence_index=4)
    assert ch["chapter"] == "CHAPTER II" and ch["previous"] == 10 and ch["next"] is None
    assert ch["paragraphs"] == [[(4, "Two years later, he came back."), (5, "Nobody knew him.")]]
    page = reader.render(ch, 4, "two years later")
    assert 'id="s4" class="s target"' in page and '<span class="cue">Two years later</span>' in page
    assert "Save as PDF" in page and "/read/n.txt?d=10" in page
    whole = data.chapter_text(conn, "n.txt", division_id=10)
    assert [len(p) for p in whole["paragraphs"]] == [2, 2]


def test_the_reading_page_escapes_the_text(tmp_path):
    ch = {"filename": "n.txt", "title": "T", "author": "A", "year": 1850, "chapter": "C", "division_id": 1,
          "paragraphs": [[(0, "<script>alert(1)</script>")]], "paragraphs_survive": True,
          "previous": None, "next": None}
    assert "<script>alert(1)" not in reader.render(ch, 0, "")
