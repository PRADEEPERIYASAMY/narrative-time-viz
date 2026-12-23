"""
Pride and Prejudice in depth (Weeks 15-16, at the supervisor meeting's
request): the novel's story calendar, rebuilt from its own cues and read
against the engine.

Austen's novel dates itself unusually well: Michaelmas, a letter of "15th
October", Collins's arrival on "Monday, November 18th", the Netherfield
ball of "the 26th of November", Christmas, Easter at Rosings, "the second
week in May", "Monday, August 2", "the first of September", Michaelmas
again, and a Christmas to come. Every sentence that names a date, a
holiday, a month, or a season (58 of them) was read and hand-coded in
reports/data/pp_calendar.csv:

  refers_to    present  the story's own now
               past     a look back (an analepsis, in Genette's terms)
               future   a look forward (a prolepsis, or a plan or hope)
               generic  habitual ("better worth looking at in the summer")
  story_month  months since 1 September of the novel's first year (the
               text never names a year), with days as fractions: 18
               November is 2.57

From that hand-made calendar this asks four questions of the engine:

  1. the timeline   which chapters carry the story through the year, and
                    how long the novel's story is
  2. story time     how the engine's stated story time (a lower bound)
                    compares with the calendar
  3. recall         of the 22 looks back and 18 looks forward, how many the
                    flashback and flash-forward detectors catch (the first
                    recall measurement in the project)
  4. reach          how far back the looks back reach, and where

Writes reports/data/pride_and_prejudice.json and pp_chapters.csv, and
figures to reports/figures/weeks-15-16/.

Usage: python -m src.pride_and_prejudice
"""
import csv
import json
import statistics
from bisect import bisect_right

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
import numpy as np  # noqa: E402

from . import config  # noqa: E402
from .viz import data  # noqa: E402
from .viz.style import AXIS, BLUE, INK, INK2, LABEL_COLORS, MUTED, ORANGE, SURFACE  # noqa: E402

FILENAME = "1813.txt"
DATA = config.ROOT / "reports" / "data"
CALENDAR = DATA / "pp_calendar.csv"
OUT_JSON = DATA / "pride_and_prejudice.json"
OUT_CSV = DATA / "pp_chapters.csv"
FIG = config.ROOT / "reports" / "figures" / "weeks-15-16"

# the first edition's three volumes, in the continuous chapter numbering
VOLUMES = {"I": (1, 23), "II": (24, 42), "III": (43, 61)}
MONTHS = ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug",
          "Sep", "Oct", "Nov", "Dec", "Jan"]
DAYS_PER_MONTH = 30.44


def read_calendar(path=CALENDAR) -> list[dict]:
    rows = []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        r["sentence_index"], r["chapter"] = int(r["sentence_index"]), int(r["chapter"])
        r["story_month"] = float(r["story_month"]) if r["story_month"] else None
        rows.append(r)
    return rows


def present_line(calendar: list[dict]) -> list[tuple[int, float]]:
    """The story's present by chapter: the hand-coded present anchors, one
    per chapter (the latest), in reading order."""
    by_ch = {}
    for r in calendar:
        if r["refers_to"] == "present":
            by_ch[r["chapter"]] = max(by_ch.get(r["chapter"], -99), r["story_month"])
    return sorted(by_ch.items())


def present_at(line: list[tuple[int, float]], chapter: float) -> float:
    """The present (story month) at a chapter, linearly between anchors and
    flat beyond the first and last."""
    chs = [c for c, _ in line]
    i = bisect_right(chs, chapter)
    if i == 0:
        return line[0][1]
    if i == len(line):
        return line[-1][1]
    (c0, m0), (c1, m1) = line[i - 1], line[i]
    return m0 + (m1 - m0) * (chapter - c0) / (c1 - c0)


def _chapter_no(division: str) -> int:
    return int("".join(ch for ch in division if ch.isdigit()) or 0)


def chapter_table(conn) -> list[dict]:
    """One row per chapter (each chapter is one scene in this novel): the
    engine's label and stated story time, and its flashbacks."""
    t = data.load_timeline(conn, FILENAME)
    narr = data.load_timeline(conn, FILENAME, narration_only=True)["scenes"]
    fm = data.load_flashback_map(conn, FILENAME)
    starts = [s["start_word"] for s in t["scenes"]]
    fb = [[0, 0] for _ in t["scenes"]]
    for e in fm["flash_events"]:
        if e["kind"] == "flashback":
            i = bisect_right(starts, e["word"]) - 1
            fb[i][0] += 1
            fb[i][1] += e["confidence"] >= 0.8
    rows = []
    for s, n, (all_fb, hi_fb) in zip(t["scenes"], narr, fb):
        ch = _chapter_no(s["division"])
        vol = next(v for v, (a, b) in VOLUMES.items() if a <= ch <= b)
        rows.append({"chapter": ch, "volume": vol, "words": s["words"], "label": s["label"],
                     "story_days": s["story_days"], "story_days_narration": n["story_days"],
                     "jump_cues": "; ".join(f"{p} ({d:g} d)" for p, d in s["cue_days"]),
                     "flashbacks": all_fb, "flashbacks_hi": hi_fb})
    return rows


def _detections(conn) -> dict:
    """sentence_index -> (event type, confidence) for flashbacks and
    flash-forwards (the highest confidence if a sentence has several)."""
    out = {}
    for idx, etype, conf in conn.execute(
            """SELECT s.sentence_index, te.event_type, te.confidence FROM temporal_events te
               JOIN sentences s ON s.id = te.sentence_id JOIN novels n ON n.id = te.novel_id
               WHERE n.filename = ? AND te.event_type IN ('flashback', 'flashforward')""", (FILENAME,)):
        if idx not in out or conf > out[idx][1]:
            out[idx] = (etype, conf)
    return out


def recall(conn, calendar: list[dict]) -> dict:
    """How many hand-coded looks back (forward) the flashback (flash-forward)
    detector finds in the same sentence, at any confidence and at >= 0.8."""
    det = _detections(conn)
    out = {}
    for direction, kind in (("past", "flashback"), ("future", "flashforward")):
        items = [r for r in calendar if r["refers_to"] == direction]
        hit = [r for r in items if det.get(r["sentence_index"], ("", 0))[0] == kind]
        hi = [r for r in hit if det[r["sentence_index"]][1] >= 0.8]
        out[direction] = {"items": len(items), "detected": len(hit), "detected_hi": len(hi),
                          "recall": round(len(hit) / len(items), 3), "recall_hi": round(len(hi) / len(items), 3),
                          "found": [r["note"] for r in hit], "missed": [r["note"] for r in items if r not in hit]}
    return out


def analyze(conn) -> dict:
    calendar = read_calendar()
    line = present_line(calendar)
    chapters = chapter_table(conn)

    # 1. the timeline: where the present moves, chapter by chapter
    moves = []
    for (c0, m0), (c1, m1) in zip(line, line[1:]):
        between = [r for r in chapters if c0 < r["chapter"] <= c1]
        moves.append({"from_chapter": c0, "to_chapter": c1, "months": round(m1 - m0, 2),
                      "labels": [r["label"] for r in between],
                      "stated_days": round(sum(r["story_days"] or 0 for r in between), 1)})
    first, last = line[0], line[-1]
    future = [r for r in calendar if r["refers_to"] == "future" and r["chapter"] >= 55]
    span = {"first_dated_present": {"chapter": first[0], "month": first[1]},
            "last_dated_present": {"chapter": last[0], "month": last[1]},
            "dated_present_months": round(last[1] - first[1], 2),
            "dated_present_days": round((last[1] - first[1]) * DAYS_PER_MONTH),
            "undated_chapters_after": 61 - last[0],
            "last_look_forward": max((r["story_month"] for r in future), default=None)}

    # 2. story time: the engine's lower bound against the calendar
    in_span = [r for r in chapters if first[0] < r["chapter"] <= last[0]]
    story = {
        "engine_all_chapters_days": round(sum(r["story_days"] or 0 for r in chapters), 1),
        "engine_all_chapters_narration_days": round(sum(r["story_days_narration"] or 0 for r in chapters), 1),
        "engine_dated_span_days": round(sum(r["story_days"] or 0 for r in in_span), 1),
        "engine_dated_span_narration_days": round(sum(r["story_days_narration"] or 0 for r in in_span), 1),
        "calendar_dated_span_days": span["dated_present_days"],
        "largest_single_chapter": max(({"chapter": r["chapter"], "days": r["story_days"], "cues": r["jump_cues"]}
                                       for r in chapters if r["story_days"]), key=lambda x: x["days"]),
        "timed_chapters": sum(1 for r in chapters if r["story_days"]),
    }

    # 3. recall, and 4. reach
    rec = recall(conn, calendar)
    reach = []
    for r in calendar:
        if r["refers_to"] in ("past", "future") and r["story_month"] is not None:
            now = present_at(line, r["chapter"])
            reach.append({"chapter": r["chapter"], "direction": r["refers_to"], "note": r["note"],
                          "reach_months": round(abs(now - r["story_month"]), 1),
                          "before_story": r["story_month"] < 0})
    past = [x for x in reach if x["direction"] == "past"]
    reach_summary = {
        "past_median_months": statistics.median(x["reach_months"] for x in past),
        "past_before_story_begins": sum(x["before_story"] for x in past),
        "past_into_story": sum(not x["before_story"] for x in past),
        "future_median_months": statistics.median(x["reach_months"] for x in reach if x["direction"] == "future"),
        "longest_back": max(past, key=lambda x: x["reach_months"]),
    }
    volumes = {}
    for v, (a, b) in VOLUMES.items():
        rows = [r for r in chapters if a <= r["chapter"] <= b]
        pres = [m for c, m in line if a <= c <= b]
        volumes[v] = {"chapters": f"{a}-{b}", "words": sum(r["words"] for r in rows),
                      "present_months": [min(pres), max(pres)] if pres else None,
                      "flashbacks_per_10k": round(10000 * sum(r["flashbacks"] for r in rows)
                                                  / sum(r["words"] for r in rows), 2),
                      "flashbacks_hi": sum(r["flashbacks_hi"] for r in rows),
                      "looks_back": sum(1 for x in calendar if x["refers_to"] == "past" and a <= x["chapter"] <= b),
                      "looks_forward": sum(1 for x in calendar
                                           if x["refers_to"] == "future" and a <= x["chapter"] <= b),
                      "labels": {lb: sum(r["label"] == lb for r in rows) for lb in
                                 ("jump", "iterative", "continuous", "anchored", "unmarked")}}
    return {"calendar_items": len(calendar), "present_line": line, "span": span, "moves": moves,
            "story_time": story, "recall": rec, "reach": reach_summary, "volumes": volumes,
            "chapters": chapters, "reach_items": reach}


# --- figures ------------------------------------------------------------------

def _style():
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlecolor": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
        "axes.grid": True, "grid.color": "#e8e7e1", "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False,
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"], "font.size": 9,
        "axes.titlesize": 10, "axes.titleweight": "bold", "legend.frameon": False,
    })


def _volume_bands(ax, label_y=None):
    """Shade alternate volumes; label them inside the axes at label_y
    (axes fraction), if given."""
    for i, (v, (a, b)) in enumerate(VOLUMES.items()):
        if i % 2 == 0:
            ax.axvspan(a - 0.5, b + 0.5, color="#efeee9", zorder=0, lw=0)
        if label_y is not None:
            ax.text((a + b) / 2, label_y, f"Volume {v}", transform=ax.get_xaxis_transform(), ha="center",
                    va="center", fontsize=8.5, color=MUTED, fontweight="bold")


def fig_calendar(res: dict, calendar: list[dict]):
    """Reading order (chapters) against story time (months): the present as
    a line, each look back or forward as a thin stroke from the present to
    the time it names."""
    line = [tuple(x) for x in res["present_line"]]
    fig, ax = plt.subplots(figsize=(11, 5.2), constrained_layout=True)
    _volume_bands(ax, label_y=0.03)
    for r in calendar:
        if r["refers_to"] not in ("past", "future"):
            continue
        now = present_at(line, r["chapter"])
        color = ORANGE if r["refers_to"] == "past" else BLUE
        ax.plot([r["chapter"], r["chapter"]], [now, r["story_month"]], color=color, lw=1, alpha=0.55, zorder=2)
        ax.plot(r["chapter"], r["story_month"], "o", ms=5, mfc=SURFACE, mec=color, mew=1.4, zorder=3)
    xs = [c for c, _ in line]
    ys = [m for _, m in line]
    ax.plot(xs, ys, "-", color=INK, lw=2, zorder=4)
    ax.plot(xs, ys, "o", ms=6, color=INK, mec=SURFACE, mew=1.2, zorder=5, label="the story's present (hand-coded)")
    ax.plot([xs[-1], 61], [ys[-1], ys[-1]], ":", color=INK, lw=1.2, zorder=4)
    ax.text(55.5, ys[-1] - 0.9, "no dated present after ch. 49", fontsize=7.5, color=MUTED, ha="center")
    ax.plot([], [], "o", mfc=SURFACE, mec=ORANGE, mew=1.4, label="a look back, to the time it names")
    ax.plot([], [], "o", mfc=SURFACE, mec=BLUE, mew=1.4, label="a look forward (a plan, hope, or prolepsis)")
    for ch, m, text in ((13, 2.57, "Collins arrives,\nNov 18"), (25, 3.8, "Christmas"),
                        (31, 7.0, "Easter at\nRosings"), (49, 11.03, "Gardiner's letter,\nAug 2")):
        ax.annotate(text, (ch, m), xytext=(-8, 10), textcoords="offset points", fontsize=7.5, color=INK2, ha="right")
    ax.annotate("Darcy's letter:\nRamsgate, last summer", (35, -2), xytext=(-10, -22), textcoords="offset points",
                fontsize=7.5, color=ORANGE, ha="right")
    ax.set_xlim(0, 62)
    ax.set_ylim(-6.8, 16.6)
    ax.set_yticks(range(-6, 17, 2), [("Mar" if t == -6 else "May" if t == -4 else "Jul" if t == -2 else
                                      MONTHS[t]) + (" (yr 0)" if t < 0 else " (yr 1)" if t < 4 else " (yr 2)")
                                     for t in range(-6, 17, 2)])
    ax.axhline(0, color=AXIS, lw=0.8, zorder=1)
    ax.text(0.5, 0.15, "the story begins", fontsize=7.5, color=MUTED)
    ax.set_xlabel("chapter (reading order)")
    ax.set_ylabel("story time (year 1 begins in September)")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title("Pride and Prejudice: the story calendar, rebuilt from the novel's own dates, holidays, months, "
                 "and seasons (58 sentences, read and coded by hand)", loc="left", fontsize=10)
    fig.savefig(FIG / "pp_calendar.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_chapters(res: dict):
    """Chapter by chapter: the engine's label and stated story time, and
    the flashback detector's output."""
    ch = res["chapters"]
    x = [r["chapter"] for r in ch]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 4.8), sharex=True, constrained_layout=True,
                                 gridspec_kw={"height_ratios": [1.2, 1]})
    _volume_bands(a1)
    _volume_bands(a2, label_y=0.92)
    a1.bar(x, [r["words"] / 1000 for r in ch], color=[LABEL_COLORS[r["label"]] for r in ch], width=0.8, zorder=2)
    a1.set_ylabel("chapter length\n(1,000 words)")
    handles = [Patch(color=LABEL_COLORS[lb], label=lb) for lb in ("jump", "iterative", "continuous", "anchored")]
    handles.append(Line2D([], [], marker="D", ms=4, color=INK, lw=0, label="story days stated (right axis)"))
    fig.legend(handles=handles, loc="lower center", ncol=5, fontsize=7.5, bbox_to_anchor=(0.5, -0.12),
               title="engine's duration label", title_fontsize=7.5)
    a1b = a1.twinx()
    timed = [(r["chapter"], r["story_days"]) for r in ch if r["story_days"]]
    a1b.plot([c for c, _ in timed], [d for _, d in timed], "D", ms=4, color=INK, zorder=4)
    a1b.set_yscale("log")
    a1b.set_ylabel("story days stated (log)", color=INK2)
    a1b.grid(False)
    a1b.spines["right"].set_visible(True)
    big = max(timed, key=lambda t: t[1])
    a1b.annotate("ch. 37: 'come to Hunsford again next year',\nan invitation, counted as a year", big,
                 xytext=(-12, -4), textcoords="offset points", fontsize=7.5, color=INK2, ha="right")
    a2.bar(x, [r["flashbacks"] - r["flashbacks_hi"] for r in ch], color="#f6c9b5", width=0.8, label="confidence 0.6",
           zorder=2)
    a2.bar(x, [r["flashbacks_hi"] for r in ch], bottom=[r["flashbacks"] - r["flashbacks_hi"] for r in ch],
           color=ORANGE, width=0.8, label="confidence 0.8 and up", zorder=2)
    a2.set_ylabel("flashbacks\ndetected")
    a2.legend(loc="upper left", fontsize=7.5)
    peak = max(r["flashbacks"] for r in ch if r["chapter"] == 36)
    a2.annotate("chs. 35-36: Darcy's letter,\nread and reread", (36, peak), xytext=(14, -8),
                textcoords="offset points", fontsize=7.5, color=INK2)
    a2.set_xlabel("chapter")
    a2.set_xlim(0, 62)
    a1.set_title("Pride and Prejudice, chapter by chapter: what the engine reports", loc="left")
    fig.savefig(FIG / "pp_chapters.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def main():
    conn = data.connect()
    res = analyze(conn)
    OUT_JSON.write_text(json.dumps({k: v for k, v in res.items() if k != "chapters"}, indent=2), encoding="utf-8")
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(res["chapters"][0]))
        w.writeheader()
        w.writerows(res["chapters"])
    FIG.mkdir(parents=True, exist_ok=True)
    _style()
    fig_calendar(res, read_calendar())
    fig_chapters(res)
    print(json.dumps({k: v for k, v in res.items() if k not in ("chapters", "reach_items")}, indent=1))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
