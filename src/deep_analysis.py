"""
Phase 4 deep analysis (SOW: "run the full pipeline on 5-10 representative
novels (covering different decades, authors, styles); generate final
visualizations for each").

The thirteen novels: the Weeks 11-12 publication set plus Pride and
Prejudice (Weeks 13-14), which brings in the 1810s and free indirect
discourse, and, at the Weeks 15-16 supervisor meeting's request, a novel
for each decade the ten left out: The Last Man (1826), Oliver Twist
(1837), and Westward Ho! (1855). Together they cover every decade of the
century and thirteen ways of telling time (memoir, free indirect, a
prophecy narrated from the future, serial omniscience, frame narration,
historical romance, sensation plot, dream fantasy, present tense, animal
autobiography, supernatural tale, diary, documents). The SOW asks for 5-10;
the three beyond ten were the supervisor's request.

For each novel this writes a profile placing every temporal measure within
the 91-novel corpus (percentile), its scene, flashback, and cue details,
and its final figures (all three views, SVG/PDF/PNG); across the set, a
"temporal fingerprint" heat map. It also checks the flashback detector by
hand: the audit is drawn in fixed rounds (AUDIT_ROUNDS: the first ten
novels in Weeks 13-14, the three added novels in Weeks 15-16) into
reports/data/flashback_audit.csv to be judged, and every later run scores
the judgments (precision by confidence tier).

    python -m src.deep_analysis --audit-extend   # append rounds not yet drawn (keeps judgments)
    python -m src.deep_analysis --audit-sample   # redraw every round (overwrites judgments)
    python -m src.deep_analysis                  # profiles, figures, audit scores
    python -m src.deep_analysis --no-export      # skip the 117 static exports

Needs reports/data/temporal_novel_stats.csv, gender_time_by_novel.csv, and
pace_by_novel.csv (analyze_temporal_corpus, analyze_gender_time,
analyze_pace). Writes reports/data/deep_analysis.json and
deep_analysis_profiles.csv, reports/figures/phase4/, and
reports/figures/weeks-15-16/ (the Weeks 13-14 run's figures stay in
reports/figures/weeks-13-14/).
"""
import argparse
import csv
import json
import random
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

from . import config  # noqa: E402
from .viz import data, flashback_map, pace, timeline  # noqa: E402
from .viz.style import AXIS, BLUE, INK, INK2, MUTED, ORANGE, SURFACE  # noqa: E402

DATA = config.ROOT / "reports" / "data"
OUT_JSON = DATA / "deep_analysis.json"
OUT_CSV = DATA / "deep_analysis_profiles.csv"
AUDIT = DATA / "flashback_audit.csv"
FIG_FINAL = config.ROOT / "reports" / "figures" / "phase4"
FIG = config.ROOT / "reports" / "figures" / "weeks-15-16"

# filename -> short title, in publication order
DEEP_SET = {
    "1805.txt": "Fleetwood", "1813.txt": "Pride and Prejudice", "1826.txt": "The Last Man",
    "1837.txt": "Oliver Twist", "1847.txt": "Wuthering Heights", "1855.txt": "Westward Ho!",
    "1862.txt": "Lady Audley's Secret", "1865.txt": "Alice", "1870.txt": "Red as a Rose is She",
    "1877.txt": "Black Beauty", "1886.txt": "A Phantom Lover", "1892.txt": "Diary of a Nobody",
    "1897.txt": "Dracula",
}
FORMS = {
    "1805.txt": "first-person memoir, told from old age",
    "1813.txt": "third person, free indirect discourse, letters",
    "1826.txt": "first person from the future: a prophecy of the 2090s, framed as Sibylline leaves",
    "1837.txt": "third-person omniscience, written for monthly serial parts",
    "1847.txt": "nested frame: Lockwood's diary around Nelly Dean's telling",
    "1855.txt": "third-person historical romance of the 1570s-1580s, with a narrator in the present",
    "1862.txt": "third-person sensation plot, a detective's inquiry and a confession",
    "1865.txt": "third-person dream fantasy for children",
    "1870.txt": "third person in the present tense",
    "1877.txt": "first-person animal autobiography",
    "1886.txt": "first-person supernatural tale, a painter's recollection",
    "1892.txt": "comic diary in dated entries",
    "1897.txt": "documents: journals, letters, cuttings, phonograph diary",
}

# (column, label, source table, higher means): the measures in the fingerprint
MEASURES = [
    ("past_perfect_share", "past perfect (share of verbs)", "stats"),
    ("present_share", "present tense (share of verbs)", "stats"),
    ("flashbacks_hi_per_10k_words", "flashbacks, conf. >= 0.8", "stats"),
    ("flashforwards_per_10k_words", "flash-forwards", "stats"),
    ("flashback_visible_scene", "flashbacks surviving at scene scale", "stats"),
    ("forward_jump_per_10k", "forward jumps (\"next day\")", "stats"),
    ("absolute_per_10k", "dates, years, clock times", "stats"),
    ("frequency_per_10k", "iterative cues (\"used to\")", "stats"),
    ("seasonal_per_10k", "seasonal cues", "stats"),
    ("abruptness_per_10k", "\"suddenly\"", "stats"),
    ("recollection_per_10k", "recollection (\"remembered\")", "stats"),
    ("median_pace", "pace (story days / 1,000 words)", "pace"),
    ("timed_share", "scenes stating a story time", "pace"),
    ("first_person_per_1k", "first-person narration", "gender"),
    ("dialogue_share", "dialogue (share of sentences)", "gender"),
]
SCALES = ("word", "paragraph", "passage", "scene")

# the audit: flashbacks per confidence tier and flash-forwards per novel
AUDIT_PLAN = {("flashback", 0.6): 3, ("flashback", 0.8): 2, ("flashback", 1.0): 2,
              ("flashforward", 0.6): 1, ("flashforward", 0.8): 1}
# the audit's rounds: (seed, novels in drawing order). Round 1 is the
# Weeks 13-14 sample of the first ten novels; round 2 the Weeks 15-16
# sample of the three added novels. Drawn per round, so adding novels never
# changes an earlier round's sample.
AUDIT_ROUNDS = [
    (1897, ["1805.txt", "1813.txt", "1847.txt", "1862.txt", "1865.txt", "1870.txt", "1877.txt", "1886.txt",
            "1892.txt", "1897.txt"]),
    (1826, ["1826.txt", "1837.txt", "1855.txt"]),
]
AUDIT_FIELDS = ["item", "filename", "novel", "kind", "confidence", "tense_reversal", "cue", "sustained",
                "cue_phrases", "in_dialogue", "before", "sentence", "after", "judgment", "note"]
JUDGMENTS = ("correct", "incorrect", "unclear")
# an incorrect item whose note starts "back-reference:" mentions an earlier
# event in passing without moving narrative time there; the lenient reading
# counts these as correct
LENIENT = "back-reference"


# --- the corpus table ---------------------------------------------------------

def corpus_table() -> pd.DataFrame:
    stats = pd.read_csv(DATA / "temporal_novel_stats.csv")
    stats["absolute_per_10k"] = stats[["calendar_date_per_10k", "clock_time_per_10k", "year_per_10k"]].sum(axis=1)
    paces = pd.read_csv(DATA / "pace_by_novel.csv")[["filename", "median_pace", "pooled_pace", "timed_share",
                                                      "timed_scenes"]]
    gender = pd.read_csv(DATA / "gender_time_by_novel.csv")[["filename", "first_person_per_1k", "dialogue_share"]]
    return stats.merge(paces, on="filename", how="left").merge(gender, on="filename", how="left")


def percentiles(df: pd.DataFrame) -> pd.DataFrame:
    """Each measure's percentile rank within the corpus (0-100; ties share
    the average rank; missing values stay missing)."""
    out = df[["filename"]].copy()
    for col, _, _ in MEASURES:
        out[col] = 100 * (df[col].rank(pct=True, method="average") - 0.5 / df[col].notna().sum())
    return out


# --- one novel ----------------------------------------------------------------

def _densest_window(positions: list[float], width: float = 10.0) -> tuple[float, int]:
    """Start (% of the novel) of the width-% window holding most events."""
    if not positions:
        return None, 0
    best = max(((p, sum(p <= q < p + width for q in positions)) for p in positions), key=lambda t: t[1])
    return round(best[0], 1), best[1]


def novel_profile(conn, filename: str, row: pd.Series, pct: pd.Series) -> dict:
    t = data.load_timeline(conn, filename)
    pc = data.load_pace(conn, filename)
    fm = data.load_flashback_map(conn, filename)
    total = t["total_words"]
    s = timeline.summary(t)
    ps = pace.summary(pc)
    hi = [e for e in fm["flash_events"] if e["kind"] == "flashback" and e["confidence"] >= 0.8]
    survival = {}
    for lv in SCALES:
        fs = flashback_map.summary(fm, lv, 0.8)
        survival[lv] = [fs["visible_at_scale"], fs["measured_at_scale"]] if fs["measured_at_scale"] else None
    window, in_window = _densest_window([100 * e["word"] / total for e in hi])
    cue_counts = Counter(c.strip() for e in hi for c in e["cues"].split(",") if e["cues"] != "no cue phrase")
    jumps = Counter(e["label"] for e in t["events"] if e["lane"] == "jump")
    longest = max((sc for sc in t["scenes"] if sc["story_days"]), key=lambda sc: sc["story_days"], default=None)
    extremes = sorted(((float(pct[c]), c, lbl) for c, lbl, _ in MEASURES if pd.notna(pct[c])),
                      key=lambda x: abs(x[0] - 50), reverse=True)[:4]
    return {
        "filename": filename, "short": DEEP_SET[filename], "title": t["title"], "author": t["author"],
        "year": t["year"], "form": FORMS[filename], "words": total, "scenes": s["scenes"],
        "paginated": s["paginated"], "label_mix": s["label_mix"],
        "opening_label": t["scenes"][0]["label"] if t["scenes"] else None,
        "timed_scenes": ps["timed_scenes"], "median_pace": ps["median_pace"],
        "fastest_scene": ps["fastest"], "slowest_scene": ps["slowest"],
        "longest_stated_scene": longest and {"scene": longest["index"] + 1, "division": longest["division"],
                                             "days": longest["story_days"]},
        "stated_days_total": s["stated_days_total"],
        "flashbacks": sum(e["kind"] == "flashback" for e in fm["flash_events"]),
        "flashforwards": sum(e["kind"] == "flashforward" for e in fm["flash_events"]),
        "high_confidence_flashbacks": len(hi),
        "survival_hi_flashbacks": survival,
        "densest_flashback_window": {"start_pct": window, "events": in_window},
        "top_flashback_cues": cue_counts.most_common(5),
        "top_jump_cues": jumps.most_common(5),
        "absolute_references": s["absolute"],
        "measures": {c: (None if pd.isna(row[c]) else round(float(row[c]), 4)) for c, _, _ in MEASURES},
        "percentiles": {c: (None if pd.isna(pct[c]) else round(float(pct[c]))) for c, _, _ in MEASURES},
        "most_distinctive": [{"measure": lbl, "percentile": round(p)} for p, _, lbl in extremes],
    }


# --- the flashback audit --------------------------------------------------------

def draw_audit_sample(conn, rounds=None, append: bool = False) -> int:
    """Stratified random sample of detections, round by round, with a
    sentence of context either side, for judging by hand. append=True
    keeps the existing file (and its judgments) and draws only the rounds
    whose novels it doesn't hold yet. Returns the number of items drawn."""
    rounds = AUDIT_ROUNDS if rounds is None else rounds
    old = list(csv.DictReader(open(AUDIT, encoding="utf-8"))) if append and AUDIT.exists() else []
    held = {r["filename"] for r in old}
    rows = []
    for seed, novels in rounds:
        if append and set(novels) <= held:
            continue
        rows += _draw_round(conn, seed, novels)
    for n, r in enumerate(rows, len(old) + 1):
        r["item"] = n
    with open(AUDIT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, AUDIT_FIELDS)
        w.writeheader()
        w.writerows(old + rows)
    return len(rows)


def _draw_round(conn, seed: int, novels: list[str]) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for fn in novels:
        short = DEEP_SET[fn]
        nid = conn.execute("SELECT id FROM novels WHERE filename = ?", (fn,)).fetchone()[0]
        for (kind, tier), k in AUDIT_PLAN.items():
            cond = "te.confidence BETWEEN 0.55 AND 0.65" if tier == 0.6 else (
                "te.confidence >= 0.75" if kind == "flashforward" else f"ABS(te.confidence - {tier}) < 0.05")
            cands = conn.execute(
                f"""SELECT te.id, te.confidence, te.detail, s.sentence_index FROM temporal_events te
                    JOIN sentences s ON s.id = te.sentence_id
                    WHERE te.novel_id = ? AND te.event_type = ? AND {cond} ORDER BY te.id""",
                (nid, kind)).fetchall()
            for ev in rng.sample(cands, min(k, len(cands))):
                d = json.loads(ev["detail"])
                ctx = {r["sentence_index"]: r["text"] for r in conn.execute(
                    "SELECT sentence_index, text FROM sentences WHERE novel_id = ? AND sentence_index BETWEEN ? AND ?",
                    (nid, ev["sentence_index"] - 1, ev["sentence_index"] + 1))}
                i = ev["sentence_index"]
                rows.append({"filename": fn, "novel": short, "kind": kind, "confidence": ev["confidence"],
                             "tense_reversal": int(d["tense_reversal"]), "cue": int(d["cue"]),
                             "sustained": int(d["sustained"]), "cue_phrases": "; ".join(d["cue_phrases"]),
                             "in_dialogue": int(data.is_dialogue(ctx.get(i))),
                             "before": " ".join((ctx.get(i - 1) or "").split()),
                             "sentence": " ".join(ctx[i].split()), "after": " ".join((ctx.get(i + 1) or "").split()),
                             "judgment": "", "note": ""})
    return rows


def _error_type(r: dict) -> str:
    return r["note"].split(":")[0].strip() if r["judgment"] == "incorrect" and r["note"] else ""


def _precision(items: list[dict]) -> dict:
    """Strict precision with its Wilson interval, and the lenient reading."""
    judged = [r for r in items if r["judgment"] in ("correct", "incorrect")]
    if not judged:
        return {"correct": 0, "judged": 0, "precision": None, "ci": None, "lenient": None}
    ok = sum(r["judgment"] == "correct" for r in judged)
    lenient = ok + sum(_error_type(r) == LENIENT for r in judged)
    lo, hi = proportion_confint(ok, len(judged), method="wilson")
    return {"correct": ok, "judged": len(judged), "precision": round(ok / len(judged), 3),
            "ci": [round(lo, 3), round(hi, 3)], "lenient": round(lenient / len(judged), 3)}


def score_audit() -> dict | None:
    if not AUDIT.exists():
        return None
    rows = list(csv.DictReader(open(AUDIT, encoding="utf-8")))
    bad = [r["item"] for r in rows if r["judgment"] and r["judgment"] not in JUDGMENTS]
    if bad:
        raise ValueError(f"flashback_audit.csv: unknown judgment in items {bad}")
    if not any(r["judgment"] for r in rows):
        return {"items": len(rows), "judged": 0}
    fb = [r for r in rows if r["kind"] == "flashback"]
    ff = [r for r in rows if r["kind"] == "flashforward"]
    out = {"items": len(rows), "unclear": sum(r["judgment"] == "unclear" for r in rows),
           "flashbacks": _precision(fb), "flashforwards": _precision(ff),
           "flashbacks_by_confidence": {t: _precision([r for r in fb if abs(float(r["confidence"]) - t) < 0.05])
                                        for t in (0.6, 0.8, 1.0)},
           "flashbacks_high_confidence": _precision([r for r in fb if float(r["confidence"]) >= 0.75]),
           "flashbacks_by_signal": {
               name: _precision([r for r in fb if r[name] == "1"]) for name in ("tense_reversal", "cue", "sustained")},
           "flashbacks_in_dialogue": _precision([r for r in fb if r["in_dialogue"] == "1"]),
           "flashbacks_in_narration": _precision([r for r in fb if r["in_dialogue"] == "0"]),
           "by_novel": {s: _precision([r for r in fb if r["novel"] == s]) for s in DEEP_SET.values()},
           "flashback_errors": Counter(_error_type(r) for r in fb if _error_type(r)).most_common(),
           "flashforward_errors": Counter(_error_type(r) for r in ff if _error_type(r)).most_common()}
    return out


# --- figures ------------------------------------------------------------------

def _style():
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlecolor": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"], "font.size": 9,
        "axes.titlesize": 10, "axes.titleweight": "bold", "legend.frameon": False,
    })


def _fmt(col: str, v) -> str:
    if v is None or pd.isna(v):
        return "-"
    if col.endswith("_share") or col == "flashback_visible_scene":
        return f"{100 * v:.0f}%"
    return f"{v:.2g}" if v < 10 else f"{v:.0f}"


def fig_fingerprint(profiles: list[dict]):
    """Novels x measures, each cell the novel's percentile in the corpus:
    orange above the corpus median, blue below, pale near it; the novel's
    own value written in the cell."""
    cols = [c for c, _, _ in MEASURES]
    grid = np.array([[np.nan if p["percentiles"][c] is None else p["percentiles"][c] for c in cols]
                     for p in profiles])
    cmap = LinearSegmentedColormap.from_list("div", [BLUE, "#f3f2ee", ORANGE])
    cmap.set_bad("#ffffff")
    fig, ax = plt.subplots(figsize=(13, 1.6 + 0.4 * len(profiles)), constrained_layout=True)
    im = ax.imshow(np.ma.masked_invalid(grid), cmap=cmap, vmin=0, vmax=100, aspect="auto")
    for i, p in enumerate(profiles):
        for j, c in enumerate(cols):
            pc = grid[i, j]
            dark = not np.isnan(pc) and abs(pc - 50) > 38
            ax.text(j, i, _fmt(c, p["measures"][c]), ha="center", va="center", fontsize=7.5,
                    color=SURFACE if dark else INK)
    ax.set_xticks(range(len(cols)), [lbl for _, lbl, _ in MEASURES], rotation=35, ha="right", fontsize=8)
    ax.set_yticks(range(len(profiles)), [f"{p['short']} ({p['year']})" for p in profiles], fontsize=8.5)
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks(np.arange(len(cols) + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(len(profiles) + 1) - 0.5, minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=2)
    ax.tick_params(which="minor", length=0)
    bar = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.01)
    bar.set_label("percentile among the 91 novels", color=INK2)
    bar.outline.set_visible(False)
    ax.set_title(f"Temporal fingerprints of the {len(profiles)} novels (cell = the novel's value; "
                 "colour = where it falls in the corpus; rates per 10k words unless stated)", loc="left", fontsize=10)
    fig.savefig(FIG / "deep_fingerprint.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_survival(profiles: list[dict]):
    """Share of high-confidence flashbacks still visible at each scale."""
    fig, ax = plt.subplots(figsize=(10, 3.8), constrained_layout=True)
    x = np.arange(len(SCALES))
    ends = []
    for p in profiles:
        ys = [None if p["survival_hi_flashbacks"][lv] is None else
              100 * p["survival_hi_flashbacks"][lv][0] / p["survival_hi_flashbacks"][lv][1] for lv in SCALES]
        pts = [(i, y) for i, y in zip(x, ys) if y is not None]
        if not pts:
            continue
        hl = p["filename"] in ("1847.txt", "1862.txt")
        ax.plot(*zip(*pts), "-o", color=ORANGE if p["filename"] == "1862.txt" else BLUE if hl else "#b9b8b0",
                lw=2.2 if hl else 1.2, ms=5 if hl else 3.5, zorder=3 if hl else 2)
        ends.append([pts[-1][1], pts[-1][1], p["short"], hl])
    # spread the end labels so none overlap (at least 4.5 points apart)
    ends.sort(key=lambda e: e[0])
    for a, b in zip(ends, ends[1:]):
        b[1] = max(b[1], a[1] + 4.5)
    for y, ly, name, hl in ends:
        ax.annotate(name, (x[-1], y), xytext=(x[-1] + 0.08, ly), va="center", fontsize=7.5,
                    color=INK if hl else MUTED)
    ax.set_xticks(x, [f"{lv} scale" for lv in SCALES])
    ax.set_xlim(-0.2, len(SCALES) - 0.4)
    ax.set_ylim(-3, 103)
    ax.set_ylabel("% of high-confidence flashbacks visible")
    ax.grid(axis="y", color="#e8e7e1", lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_title("How each novel's flashbacks wash out as the scale coarsens (paragraph scale only where "
                 "paragraphs survive)", loc="left")
    fig.savefig(FIG / "deep_survival.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_audit(audit: dict):
    tiers = audit["flashbacks_by_confidence"]
    rows = [(f"flashbacks, confidence {t}", tiers[t]) for t in (0.6, 0.8, 1.0)]
    rows += [("flash-forwards, all tiers", audit["flashforwards"])]
    fig, ax = plt.subplots(figsize=(8, 2.6), constrained_layout=True)
    for i, (name, e) in enumerate(rows):
        if not e["judged"]:
            continue
        y = len(rows) - 1 - i
        ax.plot([100 * v for v in e["ci"]], [y, y], color=INK2, lw=1.5)
        ax.plot(100 * e["precision"], y, "o", ms=8, color=ORANGE if "flashback" in name else BLUE,
                markeredgecolor=SURFACE, markeredgewidth=1.5)
        ax.text(100 * e["ci"][1] + 1.5, y, f"{e['correct']}/{e['judged']}", va="center", fontsize=8, color=INK2)
    ax.set_yticks(range(len(rows)), [n for n, _ in rows][::-1])
    ax.set_xlim(0, 108)
    ax.set_xlabel("precision: % judged correct by hand (Wilson 95% CI)")
    ax.grid(axis="x", color="#e8e7e1", lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_title("Does the confidence score mean what it says? The flashback audit", loc="left")
    fig.savefig(FIG / "flashback_audit.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def export_final(conn, novels) -> int:
    from .export_figures import export_many
    return len(export_many(conn, list(novels), out=FIG_FINAL))


def main():
    parser = argparse.ArgumentParser(description="Phase 4 deep analysis of the deep-analysis novels")
    parser.add_argument("--audit-sample", action="store_true", help="redraw every audit round (overwrites judgments)")
    parser.add_argument("--audit-extend", action="store_true", help="append audit rounds not yet drawn")
    parser.add_argument("--no-export", action="store_true", help="skip the static SVG/PDF/PNG exports")
    args = parser.parse_args()
    conn = data.connect()
    if args.audit_sample or args.audit_extend:
        n = draw_audit_sample(conn, append=args.audit_extend)
        print(f"drew {n} items into {AUDIT}; judge them, then re-run without the audit option")
        return

    corpus = corpus_table()
    pct = percentiles(corpus)
    profiles = []
    for fn in DEEP_SET:
        row = corpus.loc[corpus.filename == fn].iloc[0]
        profiles.append(novel_profile(conn, fn, row, pct.loc[pct.filename == fn].iloc[0]))
    audit = score_audit()
    OUT_JSON.write_text(json.dumps({"novels": profiles, "flashback_audit": audit}, indent=2), encoding="utf-8")
    flat = pd.DataFrame([{"filename": p["filename"], "title": p["title"], "author": p["author"], "year": p["year"],
                          "form": p["form"], **{c: p["measures"][c] for c, _, _ in MEASURES},
                          **{f"{c}_pctile": p["percentiles"][c] for c, _, _ in MEASURES}} for p in profiles])
    flat.to_csv(OUT_CSV, index=False)

    FIG.mkdir(parents=True, exist_ok=True)
    _style()
    fig_fingerprint(profiles)
    fig_survival(profiles)
    if audit and audit.get("judged", 1):
        fig_audit(audit)
    if not args.no_export:
        print(f"exported {export_final(conn, DEEP_SET)} final figures to {FIG_FINAL}")
    print(json.dumps({"novels": [{k: p[k] for k in ("short", "median_pace", "survival_hi_flashbacks",
                                                    "most_distinctive")} for p in profiles],
                      "flashback_audit": audit}, indent=1))


if __name__ == "__main__":
    main()
