"""
Reads what the Phase 3 views draw from corpus.db: one novel's scenes (with
their duration labels and the story time their cues state), its pages
where reliable, and its labelled events (flashbacks, flash-forwards,
forward jumps, absolute time references), all on one axis -- word position
in the novel, the axis the Phase 2 engine already uses for every event.

load_timeline feeds the timeline view; load_pace the pace/density plot;
load_flashback_map the flashback map (Weeks 11-12).
"""
import json
import re
import sqlite3
from bisect import bisect_left, bisect_right
from collections import Counter

from .. import config
from ..temporal import scene_duration, temporal_markers

# event lanes on the timeline, bottom to top: (lane, how it's selected)
JUMP_CATEGORIES = {"forward_jump"}
ABSOLUTE_CATEGORIES = {"calendar_date", "year", "holiday", "clock_time"}
EXCERPT_CHARS = 180
_MONTH_WORD = re.compile(r"\b(?:" + "|".join(m.lower() for m in temporal_markers.MONTHS) + r")\b")
# quotation marks open dialogue; an apostrophe-led line is a quotation in
# the single-quote editions
_QUOTE = re.compile(r"[\"“”‘]|^\s*'")


def is_dialogue(text: str) -> bool:
    """True if a sentence carries a quotation (a character speaking)."""
    return bool(_QUOTE.search(text or ""))


_SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "is", "of", "on", "or", "the", "to"}


def _title_case(text: str) -> str:
    """Title case for the corpus's ALL-CAPS headers; other titles kept as given."""
    if text != text.upper():
        return text
    words = text.lower().split()
    return " ".join(w if i and w in _SMALL else w[:1].upper() + w[1:] for i, w in enumerate(words))


def pretty_title(title: str) -> str:
    """A reader's title from the corpus header: no subtitle, volume note, or
    'Complete' ("PRIDE AND PREJUDICE: A NOVEL. IN THREE VOLUMES." -> "Pride
    and Prejudice"; "The Loyalists, Vol. 1-3, An Historical Novel" -> "The
    Loyalists")."""
    t = re.split(r"\s*(?:[:;]|,\s*(?:or|vol|v)\b|\bvol\.|\s-\s|\s+or,|\.\s+an?\s+(?:novel|tale)\b)",
                 title, maxsplit=1, flags=re.I)[0]
    t = re.sub(r",?\s*complete$|\.$", "", t.strip(), flags=re.I).strip()
    return _title_case(t or title)


def pretty_author(author: str) -> str:
    author = re.sub(r"\s*<[^>]*>", "", author or "").strip()
    author = re.sub(r"\s*\([^)]*$", "", author)  # a parenthesis the metadata cut off
    return _title_case(author)


def heading(data: dict, what: str) -> str:
    """A figure's title: the reader's title, author, and year, then the view
    ("Oliver Twist (Charles Dickens, 1837): flashback map")."""
    return f"{pretty_title(data['title'])} ({pretty_author(data['author'])}, {data['year']}): {what}"


def connect(db_path=config.DB_PATH) -> sqlite3.Connection:
    """Read-only, so the dashboard can run while the engine writes."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=60, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def list_novels(conn) -> list[dict]:
    """Every analyzed novel, in publication order."""
    return [dict(r) for r in conn.execute(
        """SELECT filename, title, author, year FROM novels
           WHERE analysis_eligible = 1 AND id IN (SELECT DISTINCT novel_id FROM granularity_units)
           ORDER BY year, filename""")]


def _excerpt(text: str) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= EXCERPT_CHARS else text[:EXCERPT_CHARS].rsplit(" ", 1)[0] + " ..."


def load_timeline(conn, filename: str, min_confidence: float = 0.8, narration_only: bool = False) -> dict:
    """Everything the timeline view needs for one novel. Flashbacks and
    flash-forwards below min_confidence are left out as discrete events
    (they stay in the density curves of the Phase 2 figures).
    narration_only: scene story time from cues outside quotation only."""
    novel = conn.execute(
        "SELECT id, title, author, year, word_count FROM novels WHERE filename = ?", (filename,)).fetchone()
    if novel is None:
        raise KeyError(filename)
    nid = novel["id"]
    total = conn.execute(
        "SELECT MAX(end_word) FROM granularity_units WHERE novel_id = ? AND level = 'word'", (nid,)).fetchone()[0] or 0

    titles = {r["id"]: r["title"] for r in conn.execute(
        "SELECT id, title FROM divisions WHERE novel_id = ?", (nid,))}
    boundaries = {r["word_position"]: (r["subtype"], json.loads(r["detail"])) for r in conn.execute(
        """SELECT gc.word_position, te.subtype, te.detail FROM temporal_events te
           JOIN granularity_comparison gc ON gc.event_id = te.id
           WHERE te.novel_id = ? AND te.event_type = 'scene_boundary'""", (nid,))}
    scenes = []
    for r in conn.execute(
            """SELECT unit_index, start_word, end_word, ref_id FROM granularity_units
               WHERE novel_id = ? AND level = 'scene' ORDER BY unit_index""", (nid,)):
        source, d = boundaries.get(r["start_word"], (None, {}))
        scenes.append({
            "index": r["unit_index"], "start_word": r["start_word"], "end_word": r["end_word"],
            "words": r["end_word"] - r["start_word"],
            "division": titles.get(r["ref_id"]) or "", "division_id": r["ref_id"],
            "source": source or "opening",
            "label": d.get("duration_label", "opening"),
            "jumps": d.get("jumps"), "date_jumps": d.get("date_jumps"),
            "iterative_sentences": d.get("iterative_sentences"),
            "stated_elapsed_days": d.get("stated_elapsed_days"),
        })

    pages = [(r["start_word"], r["page_number"]) for r in conn.execute(
        """SELECT gu.start_word, p.page_number FROM granularity_units gu JOIN pages p ON p.id = gu.ref_id
           WHERE gu.novel_id = ? AND gu.level = 'page' ORDER BY gu.start_word""", (nid,))]

    _add_story_time(conn, nid, scenes, narration_only)

    events = []
    for r in conn.execute(
            """SELECT te.event_type, te.subtype, te.confidence, te.detail, gc.word_position, s.text,
                      s.sentence_index
               FROM temporal_events te JOIN granularity_comparison gc ON gc.event_id = te.id
               LEFT JOIN sentences s ON s.id = te.sentence_id
               WHERE te.novel_id = ? AND te.event_type IN ('flashback', 'flashforward', 'explicit_marker')""",
            (nid,)):
        d = json.loads(r["detail"]) if r["detail"] else {}
        if r["event_type"] in ("flashback", "flashforward"):
            if r["confidence"] < min_confidence:
                continue
            lane, label = r["event_type"], ", ".join(d.get("cue_phrases", [])) or "no cue phrase"
        else:
            cues = list(zip(d.get("phrases", []), d.get("categories", [])))
            # lane is read after the loop: the first group with a cue wins
            for lane, group in (("jump", JUMP_CATEGORIES), ("absolute", ABSOLUTE_CATEGORIES)):  # noqa: B007
                picked = [p for p, c in cues if c in group]
                if picked:
                    label = ", ".join(picked)
                    break
            else:
                continue
        events.append({"lane": lane, "word": r["word_position"], "confidence": r["confidence"],
                       "label": label, "excerpt": _excerpt(r["text"]),
                       "ref": source_ref(r["sentence_index"], "" if label == "no cue phrase" else label)})
    events.sort(key=lambda e: e["word"])

    return {"filename": filename, "title": novel["title"], "author": novel["author"],
            "year": novel["year"], "total_words": total, "scenes": scenes, "pages": pages,
            "events": events, "min_confidence": min_confidence}


def _add_story_time(conn, nid: int, scenes: list[dict], narration_only: bool = False) -> None:
    """Story time each scene's cues state, read two ways.

    The engine's stated_elapsed_days adds up every date advance in reading
    order. In a novel of several diarists that double-counts: in Dracula,
    Mina's journal runs 24 July to 1 August and then Seward's diary starts
    again at 5 June, so the chain counts overlapping weeks twice. The
    timeline instead uses the scene's dated span (earliest to latest date
    in it, same-year assumption) plus its forward-jump cues with a stated
    quantity ("two years later").

    narration_only leaves out cues inside quotation, where characters talk
    about other times (Weeks 9-10); the scene labels are the engine's and
    are not affected."""
    starts = [s["start_word"] for s in scenes]
    dates = [[] for _ in scenes]  # the dates that count toward story time
    all_dates = [[] for _ in scenes]  # every date, for labelling
    cue_days = [[] for _ in scenes]
    cue_refs = [[] for _ in scenes]  # (sentence, phrase) behind each counted date or jump
    cues = [Counter() for _ in scenes]  # for labelling the opening scene
    for r in conn.execute(
            """SELECT gc.word_position, te.detail, te.duration_modifier, s.text, s.sentence_index
               FROM temporal_events te
               JOIN granularity_comparison gc ON gc.event_id = te.id
               LEFT JOIN sentences s ON s.id = te.sentence_id
               WHERE te.novel_id = ? AND te.event_type = 'explicit_marker'
               ORDER BY gc.word_position""", (nid,)):
        i = bisect_right(starts, r["word_position"]) - 1
        if i < 0:
            continue
        d = json.loads(r["detail"])
        cues[i]["iterative"] += r["duration_modifier"] == "multi-unit"
        for cat in d["categories"]:
            cues[i]["jump"] += cat == "forward_jump"
            cues[i]["sequence"] += cat == "sequence"
            cues[i]["anchor"] += temporal_markers.CATEGORY_TIER.get(cat) in ("absolute", "position")
        counts = not (narration_only and is_dialogue(r["text"]))
        for phrase, cat in zip(d["phrases"], d["categories"]):
            if cat == "calendar_date":
                # surfaces are stored lowercased; months match case-sensitively
                restored = _MONTH_WORD.sub(lambda m: m.group(0).capitalize(), phrase)
                found = [t.month_day for t in temporal_markers.find_time_refs(restored) if t.month_day]
                all_dates[i] += found
                if counts:
                    dates[i] += found
                    if found:
                        cue_refs[i].append((r["sentence_index"], phrase))
            elif cat == "forward_jump" and counts:
                quantified = [(phrase, m.delta_days) for m in temporal_markers.find_marker_spans(phrase)
                              if m.delta_days]
                cue_days[i] += quantified
                if quantified:
                    cue_refs[i].append((r["sentence_index"], phrase))
    for s, ds, quantified, refs in zip(scenes, dates, cue_days, cue_refs):
        s["cue_refs"] = refs
        span = scene_duration.advance_days(min(ds), max(ds)) if len(set(ds)) > 1 else None
        s["dated_span_days"] = span
        s["dated_range"] = (min(ds), max(ds)) if span else None
        s["cue_days"] = quantified
        total = (span or 0) + sum(d for _, d in quantified)
        s["story_days"] = round(total, 2) if total else None

    # The engine logs a scene's label on its boundary event, and the
    # opening scene has none. Label it here from its own cues, by the
    # engine's rule (scene_duration.duration_label).
    for s, ds, c in zip(scenes, all_dates, cues):
        if s["label"] == "opening":
            advances = scene_duration.date_movements(ds).count("advance")
            s["label"] = scene_duration.duration_label(c["jump"] + advances, c["iterative"], c["sequence"],
                                                       c["anchor"])
            s["label_derived"] = True


def page_at(pages: list[tuple], word: int):
    """The original-edition page holding a word position, or None."""
    i = bisect_right([w for w, _ in pages], word) - 1
    return pages[i][1] if i >= 0 else None


def _passages(conn, nid: int) -> list[dict]:
    return [dict(r) for r in conn.execute(
        """SELECT start_word, end_word, words, retrospection, prospection, marker_density
           FROM granularity_units WHERE novel_id = ? AND level = 'passage' ORDER BY start_word""", (nid,))]


def load_pace(conn, filename: str, narration_only: bool = False) -> dict:
    """The pace/density plot's data: every scene's discourse length and the
    story time its cues state (from load_timeline), and, per 10-sentence
    passage, how densely the text marks time and how densely it narrates
    habitually."""
    data = load_timeline(conn, filename, narration_only=narration_only)
    nid = conn.execute("SELECT id FROM novels WHERE filename = ?", (filename,)).fetchone()[0]
    passages = _passages(conn, nid)
    iterative = sorted(r[0] for r in conn.execute(
        """SELECT gc.word_position FROM temporal_events te JOIN granularity_comparison gc ON gc.event_id = te.id
           WHERE te.novel_id = ? AND te.event_type = 'explicit_marker' AND te.duration_modifier = 'multi-unit'""",
        (nid,)))
    for p in passages:
        n = bisect_left(iterative, p["end_word"]) - bisect_left(iterative, p["start_word"])
        p["iterative_density"] = 1000 * n / p["words"] if p["words"] else None
    for s in data["scenes"]:
        s["pace"] = s["story_days"] / (s["words"] / 1000) if s["story_days"] and s["words"] else None
    data["passages"] = passages
    return data


def load_flashback_map(conn, filename: str) -> dict:
    """The flashback map's data: every flashback and flash-forward (all
    confidence levels) with its visibility at each scale, the scenes for
    context, and per-passage retrospection and prospection."""
    data = load_timeline(conn, filename)
    nid = conn.execute("SELECT id FROM novels WHERE filename = ?", (filename,)).fetchone()[0]
    events = []
    for r in conn.execute(
            """SELECT te.event_type, te.confidence, te.detail, gc.word_position, gc.visible_at_word,
                      gc.visible_at_paragraph, gc.visible_at_passage, gc.visible_at_scene, s.text,
                      s.sentence_index
               FROM temporal_events te JOIN granularity_comparison gc ON gc.event_id = te.id
               LEFT JOIN sentences s ON s.id = te.sentence_id
               WHERE te.novel_id = ? AND te.event_type IN ('flashback', 'flashforward')
               ORDER BY gc.word_position""", (nid,)):
        d = json.loads(r["detail"]) if r["detail"] else {}
        events.append({"kind": r["event_type"], "word": r["word_position"], "confidence": r["confidence"],
                       "cues": ", ".join(d.get("cue_phrases", [])) or "no cue phrase",
                       "visible": {lv: r[f"visible_at_{lv}"] for lv in ("word", "paragraph", "passage", "scene")},
                       "excerpt": _excerpt(r["text"]),
                       "ref": source_ref(r["sentence_index"], ", ".join(d.get("cue_phrases", [])))})
    data["flash_events"] = events
    data["passages"] = _passages(conn, nid)
    data["has_paragraphs"] = any(e["visible"]["paragraph"] is not None for e in events)
    return data


# --- back to the text (Weeks 15-16) --------------------------------------------
# Every clickable mark in the views carries a reference to the sentence it
# came from, so a reader can check the detection against the novel: the
# sentence highlighted in its paragraph (or, where the transcription lost
# its paragraphs, in a window of sentences), its chapter, its original page
# where the pagination is reliable, and the cue word marked.

CONTEXT_SENTENCES = 5  # either side, where paragraphs don't survive or run long
_BLANK_LINE = re.compile(r"\n[ \t]*\n")


def source_ref(sentence_index, cue: str = "", division_id=None) -> str:
    """The reference a figure carries in a mark's customdata (last item)."""
    return json.dumps({"s": sentence_index, "c": cue or "", "d": division_id}, separators=(",", ":"))


def scene_ref(scene: dict) -> str:
    """A scene's reference: its first dated or quantified cue, else its
    chapter."""
    refs = scene.get("cue_refs") or []
    if refs:
        return source_ref(refs[0][0], "; ".join(dict.fromkeys(p for _, p in refs)), scene.get("division_id"))
    return source_ref(None, "", scene.get("division_id"))


def _novel_row(conn, filename: str):
    row = conn.execute("SELECT id, title, author, year, cleaned_text FROM novels WHERE filename = ?",
                       (filename,)).fetchone()
    if row is None:
        raise KeyError(filename)
    return row


def _has_level(conn, nid: int, level: str) -> bool:
    return conn.execute("SELECT 1 FROM granularity_units WHERE novel_id = ? AND level = ? LIMIT 1",
                        (nid, level)).fetchone() is not None


def cue_spans(text: str, cue: str) -> list[tuple[str, bool]]:
    """The sentence split into (piece, is_cue) for marking each cue phrase
    (comma- or semicolon-separated, matched case-insensitively, any spacing)."""
    phrases = [p.strip() for p in re.split(r"[,;]", cue or "") if p.strip() and p.strip() != "no cue phrase"]
    if not phrases:
        return [(text, False)]
    pattern = re.compile("|".join(r"\s+".join(map(re.escape, p.split())) for p in phrases), re.IGNORECASE)
    out, last = [], 0
    for m in pattern.finditer(text):
        out += [(text[last:m.start()], False), (m.group(0), True)]
        last = m.end()
    out.append((text[last:], False))
    return [(t, c) for t, c in out if t]


def source(conn, filename: str, sentence_index: int, cue: str = "") -> dict:
    """One sentence in context, for checking a detection by eye."""
    n = _novel_row(conn, filename)
    s = conn.execute("""SELECT s.sentence_index, s.text, s.start_char, s.end_char, s.division_id, p.page_number
                        FROM sentences s LEFT JOIN pages p ON p.id = s.page_id
                        WHERE s.novel_id = ? AND s.sentence_index = ?""", (n["id"], sentence_index)).fetchone()
    if s is None:
        raise KeyError((filename, sentence_index))
    text = n["cleaned_text"]
    div = conn.execute("SELECT title, start_char FROM divisions WHERE id = ?", (s["division_id"],)).fetchone() \
        if s["division_id"] is not None else None
    chapter = conn.execute("""SELECT MIN(sentence_index), COUNT(*) FROM sentences
                              WHERE novel_id = ? AND division_id IS ?""", (n["id"], s["division_id"])).fetchone()
    paragraphs = _has_level(conn, n["id"], "paragraph")
    lo, hi = sentence_index - CONTEXT_SENTENCES, sentence_index + CONTEXT_SENTENCES
    para_no = None
    if paragraphs:
        # the paragraph: from the last blank line before the sentence to the
        # next one after it (searched within a bounded window)
        before = None
        for m in _BLANK_LINE.finditer(text, max(0, s["start_char"] - 20000), s["start_char"]):
            before = m
        start = before.end() if before else (0 if s["start_char"] < 20000 else None)
        nxt = _BLANK_LINE.search(text, s["end_char"], s["end_char"] + 20000)
        end = nxt.start() if nxt else (len(text) if len(text) - s["end_char"] < 20000 else None)
        if start is not None and end is not None:
            rows = conn.execute("""SELECT MIN(sentence_index), MAX(sentence_index) FROM sentences
                                   WHERE novel_id = ? AND start_char >= ? AND start_char < ?""",
                                (n["id"], start, end)).fetchone()
            div_start = div["start_char"] if div else 0
            if rows[0] is not None and rows[1] - rows[0] <= 2 * CONTEXT_SENTENCES and start >= div_start:
                lo, hi = rows
                para_no = len(_BLANK_LINE.findall(text, div_start, start)) + 1
    # never across a chapter boundary
    lo, hi = max(lo, chapter[0]), min(hi, chapter[0] + chapter[1] - 1)
    context = [{"index": r["sentence_index"], "text": " ".join(r["text"].split()),
                "target": r["sentence_index"] == sentence_index,
                "spans": cue_spans(" ".join(r["text"].split()), cue) if r["sentence_index"] == sentence_index else None}
               for r in conn.execute("""SELECT sentence_index, text FROM sentences WHERE novel_id = ?
                                        AND sentence_index BETWEEN ? AND ? ORDER BY sentence_index""",
                                     (n["id"], lo, hi))]
    return {"filename": filename, "title": pretty_title(n["title"]), "author": pretty_author(n["author"]),
            "year": n["year"], "sentence": sentence_index, "cue": cue,
            "chapter": div["title"] if div else "", "division_id": s["division_id"],
            "sentence_in_chapter": sentence_index - chapter[0] + 1, "chapter_sentences": chapter[1],
            "paragraph_in_chapter": para_no, "unit": "paragraph" if para_no else "passage",
            "page": s["page_number"] if _has_level(conn, n["id"], "page") else None,
            "position_pct": round(100 * s["start_char"] / max(len(text), 1), 1), "context": context}


def chapter_text(conn, filename: str, division_id=None, sentence_index=None) -> dict:
    """A whole chapter as paragraphs of (sentence index, text), for the
    reading page; found by its id or by one of its sentences."""
    n = _novel_row(conn, filename)
    if division_id is None and sentence_index is not None:
        row = conn.execute("SELECT division_id FROM sentences WHERE novel_id = ? AND sentence_index = ?",
                           (n["id"], sentence_index)).fetchone()
        division_id = row[0] if row else None
    rows = conn.execute("""SELECT sentence_index, text, start_char, end_char FROM sentences
                           WHERE novel_id = ? AND division_id IS ? ORDER BY sentence_index""",
                        (n["id"], division_id)).fetchall()
    text = n["cleaned_text"]
    paragraphs, prev_end = [], None
    for r in rows:
        if prev_end is None or _BLANK_LINE.search(text, prev_end, r["start_char"]):
            paragraphs.append([])
        paragraphs[-1].append((r["sentence_index"], " ".join(r["text"].split())))
        prev_end = r["end_char"]
    divs = [r[0] for r in conn.execute("SELECT id FROM divisions WHERE novel_id = ? ORDER BY start_char", (n["id"],))]
    i = divs.index(division_id) if division_id in divs else None
    title = conn.execute("SELECT title FROM divisions WHERE id = ?", (division_id,)).fetchone() \
        if division_id is not None else None
    return {"filename": filename, "title": pretty_title(n["title"]), "author": pretty_author(n["author"]),
            "year": n["year"], "chapter": title[0] if title else "", "division_id": division_id,
            "paragraphs": paragraphs, "paragraphs_survive": _has_level(conn, n["id"], "paragraph"),
            "previous": divs[i - 1] if i else None,
            "next": divs[i + 1] if i is not None and i + 1 < len(divs) else None}
