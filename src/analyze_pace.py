"""
Does Victorian narration speed up? The Weeks 11-12 pace finding, made
reproducible and tested.

Weeks 11-12 measured each scene's pace (story days per 1,000 words: the
scene's dated span plus its quantified forward-jump cues, over its length)
and found that a novel's median scene pace rises across the century
(rho = +0.34). It was one exploratory test, offered "as a finding to test in
Phase 4". This tests it against what could produce it:

  measurement       pooled pace (all timed story days over all timed words)
                    instead of the median scene; dates alone; jump cues
                    alone; cues in narration only (characters talking about
                    other times left out)
  coverage          at least 3, 5, or 10 timed scenes per novel
  confounds         partial rank correlations, and a regression of log pace
                    on year with sentence length, scene length, author
                    gender, first-person narration, and dialogue share
  stability         leave one decade out; a bootstrap interval for rho

Needs reports/data/temporal_novel_stats.csv and gender_time_by_novel.csv
(analyze_temporal_corpus, analyze_gender_time). Writes
reports/data/pace_trend.json, pace_by_novel.csv, and figures to
reports/figures/weeks-13-14/.

Usage: python -m src.analyze_pace
"""
import json
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402
from scipy.stats import pearsonr, rankdata, spearmanr  # noqa: E402
from scipy.stats import t as tdist  # noqa: E402

from . import config  # noqa: E402
from .viz import data  # noqa: E402
from .viz.style import AXIS, BLUE, INK, INK2, MUTED, ORANGE, SURFACE  # noqa: E402

DATA = config.ROOT / "reports" / "data"
OUT_JSON = DATA / "pace_trend.json"
OUT_CSV = DATA / "pace_by_novel.csv"
FIG = config.ROOT / "reports" / "figures" / "weeks-13-14"
MIN_TIMED = 3
RNG = np.random.default_rng(1813)


def _pace(days, words):
    return days / (words / 1000) if days and words else None


def novel_pace(scenes: list[dict], story=lambda s: s["story_days"]) -> dict:
    """A novel's pace from its scenes, given how a scene's story time is read."""
    timed = [(story(s), s["words"]) for s in scenes if story(s) and s["words"]]
    paces = [_pace(d, w) for d, w in timed]
    return {"timed_scenes": len(timed),
            "median_pace": statistics.median(paces) if paces else None,
            "pooled_pace": _pace(sum(d for d, _ in timed), sum(w for _, w in timed)) if timed else None}


def _dates_only(s):
    return s["dated_span_days"]


def _cues_only(s):
    return sum(d for _, d in s["cue_days"]) or None


def pace_table(conn) -> pd.DataFrame:
    rows = []
    for n in data.list_novels(conn):
        scenes = data.load_timeline(conn, n["filename"])["scenes"]
        narration = data.load_timeline(conn, n["filename"], narration_only=True)["scenes"]
        base = novel_pace(scenes)
        row = {"filename": n["filename"], "title": n["title"], "year": n["year"], "scenes": len(scenes),
               "timed_scenes": base["timed_scenes"], "timed_share": base["timed_scenes"] / len(scenes),
               "median_pace": base["median_pace"], "pooled_pace": base["pooled_pace"]}
        for name, sc, story in (("dates_only", scenes, _dates_only), ("cues_only", scenes, _cues_only),
                                ("narration", narration, lambda s: s["story_days"])):
            p = novel_pace(sc, story)
            row[f"{name}_timed_scenes"] = p["timed_scenes"]
            row[f"{name}_median_pace"] = p["median_pace"]
        rows.append(row)
    df = pd.DataFrame(rows)
    stats = pd.read_csv(DATA / "temporal_novel_stats.csv")[["filename", "decade", "mean_sentence_words",
                                                            "median_scene_words"]]
    gender = pd.read_csv(DATA / "gender_time_by_novel.csv")[["filename", "female", "first_person_per_1k",
                                                             "dialogue_share"]]
    return df.merge(stats, on="filename").merge(gender, on="filename")


def partial_spearman(df: pd.DataFrame, x: str, y: str, covars: list[str]) -> tuple[float, float]:
    """Spearman correlation of x and y with covariates partialled out: the
    Pearson correlation of the residuals of their ranks on the covariates'
    ranks."""
    ranks = {c: rankdata(df[c]) for c in [x, y, *covars]}
    z = np.column_stack([np.ones(len(df))] + [ranks[c] for c in covars])

    def resid(v):
        return v - z @ np.linalg.lstsq(z, v, rcond=None)[0]

    r, _ = pearsonr(resid(ranks[x]), resid(ranks[y]))
    # the test loses one degree of freedom per covariate
    dof = len(df) - 2 - len(covars)
    t = r * np.sqrt(dof / (1 - r ** 2))
    return float(r), float(2 * tdist.sf(abs(t), dof))


def _rho(df, col):
    d = df.dropna(subset=[col])
    rho, p = spearmanr(d.year, d[col])
    return {"rho": round(float(rho), 3), "p": float(p), "n": len(d)}


def bootstrap_rho(df, col, boots=5000) -> list[float]:
    d = df.dropna(subset=[col])
    year, val = d.year.to_numpy(), d[col].to_numpy()
    out = []
    for _ in range(boots):
        i = RNG.integers(0, len(d), len(d))
        out.append(spearmanr(year[i], val[i])[0])
    return [round(float(np.nanpercentile(out, 2.5)), 3), round(float(np.nanpercentile(out, 97.5)), 3)]


def analyze(df: pd.DataFrame) -> dict:
    timed = df[df.timed_scenes >= MIN_TIMED].copy()
    res = {"novels": len(df), "novels_with_3_timed_scenes": len(timed)}

    res["baseline"] = {**_rho(timed, "median_pace"), "ci": bootstrap_rho(timed, "median_pace")}
    res["timed_share_trend"] = _rho(df, "timed_share")
    res["decade_medians"] = {d: round(float(g.median_pace.median()), 2)
                             for d, g in timed.groupby("decade")}

    def variant(frame, col):
        return {**_rho(frame, col), "ci": bootstrap_rho(frame, col)}

    variants = {"pooled pace": variant(timed, "pooled_pace")}
    for name, label in (("dates_only", "dates only"), ("cues_only", "jump cues only"),
                        ("narration", "narration only")):
        variants[label] = variant(df[df[f"{name}_timed_scenes"] >= MIN_TIMED], f"{name}_median_pace")
    for k in (5, 10):
        variants[f"at least {k} timed scenes"] = variant(df[df.timed_scenes >= k], "median_pace")
    res["variants"] = variants

    partials = {}
    for label, covars in (("sentence length", ["mean_sentence_words"]), ("scene length", ["median_scene_words"]),
                          ("first-person narration", ["first_person_per_1k"]), ("dialogue share", ["dialogue_share"]),
                          ("all four", ["mean_sentence_words", "median_scene_words", "first_person_per_1k",
                                        "dialogue_share"])):
        r, p = partial_spearman(timed, "year", "median_pace", covars)
        partials[label] = {"rho": round(r, 3), "p": p}
    res["partial"] = partials

    d = timed.assign(log_pace=np.log(timed.median_pace), year_c=(timed.year - 1850) / 10,
                     **{f"{c}_z": (timed[c] - timed[c].mean()) / timed[c].std()
                        for c in ("mean_sentence_words", "median_scene_words", "first_person_per_1k",
                                  "dialogue_share")})
    fit = smf.ols("log_pace ~ year_c + mean_sentence_words_z + median_scene_words_z + female"
                  " + first_person_per_1k_z + dialogue_share_z", d).fit(cov_type="HC3")
    lo, hi = fit.conf_int().loc["year_c"]
    res["regression"] = {
        "per_decade_ratio": round(float(np.exp(fit.params["year_c"])), 3),
        "ci": [round(float(np.exp(lo)), 3), round(float(np.exp(hi)), 3)],
        "p": float(fit.pvalues["year_c"]), "r2": round(float(fit.rsquared), 3),
        "terms": {t: {"ratio": round(float(np.exp(fit.params[t])), 3), "p": float(fit.pvalues[t])}
                  for t in fit.params.index if t != "Intercept"}}

    lodo = {dec: _rho(timed[timed.decade != dec], "median_pace") for dec in sorted(timed.decade.unique())}
    res["leave_one_decade_out"] = {"rho_range": [min(v["rho"] for v in lodo.values()),
                                                 max(v["rho"] for v in lodo.values())],
                                   "max_p": max(v["p"] for v in lodo.values()), "by_decade": lodo}
    res["fastest"] = timed.nlargest(5, "median_pace")[["title", "year", "median_pace"]].round(2).to_dict("records")
    res["slowest"] = timed.nsmallest(5, "median_pace")[["title", "year", "median_pace"]].round(2).to_dict("records")
    return res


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


def fig_trend(df: pd.DataFrame, res: dict, highlight: dict):
    timed = df[df.timed_scenes >= MIN_TIMED]
    fig, ax = plt.subplots(figsize=(10, 4.2), constrained_layout=True)
    ax.scatter(timed.year, timed.median_pace, s=26, color=BLUE, alpha=0.55, edgecolor=SURFACE, linewidth=0.8,
               label="one novel (median scene pace)")
    med = res["decade_medians"]
    ax.plot([int(d[:4]) + 5 for d in med], list(med.values()), "-o", color=ORANGE, lw=2.2, ms=6,
            markeredgecolor=SURFACE, markeredgewidth=1.5, label="decade median")
    for _, r in timed[timed.filename.isin(highlight)].iterrows():
        ax.annotate(highlight[r.filename], (r.year, r.median_pace), xytext=(4, 4), textcoords="offset points",
                    fontsize=7.5, color=INK2)
    ax.set_yscale("log")
    ax.set_yticks([0.1, 0.3, 1, 3, 10, 30], ["0.1", "0.3", "1", "3", "10", "30"])
    ax.set_ylabel("story days per 1,000 words (log)")
    b = res["baseline"]
    ax.set_title(f"Pace rises across the century: Spearman rho = {b['rho']:+.2f} "
                 f"(95% CI {b['ci'][0]:+.2f} to {b['ci'][1]:+.2f}), {b['n']} novels with 3+ timed scenes",
                 loc="left")
    ax.legend(loc="upper left", fontsize=8)
    fig.savefig(FIG / "pace_trend.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_robustness(res: dict):
    # "dates only" covers too few novels (scenes timed by dates alone) to show
    rows = [("baseline (median scene pace)", res["baseline"])] + [
        (k, v) for k, v in res["variants"].items() if v["n"] >= 30]
    fig, ax = plt.subplots(figsize=(8, 3.6), constrained_layout=True)
    for i, (_, e) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot(e["ci"], [y, y], color=INK2, lw=1.5)
        ax.plot(e["rho"], y, "o", ms=8, color=ORANGE if i == 0 else BLUE, markeredgecolor=SURFACE,
                markeredgewidth=1.5)
        ax.text(max(e["ci"][1], e["rho"]) + 0.02, y, f"{e['rho']:+.2f}  (n={e['n']}, p={e['p']:.2g})",
                va="center", fontsize=8, color=INK2)
    ax.axvline(0, color=AXIS, lw=1, zorder=0)
    ax.set_yticks(range(len(rows)), [n for n, _ in rows][::-1])
    ax.set_xlim(-0.3, 0.9)
    ax.set_xlabel("Spearman rho, pace vs. year (bootstrap 95% CI)")
    lodo = res["leave_one_decade_out"]["by_decade"]["1890-1899"]
    ax.set_title(f"The trend under other measurements of pace (without the 1890s: rho = {lodo['rho']:+.2f}, "
                 f"p = {lodo['p']:.2f})", loc="left")
    fig.savefig(FIG / "pace_robustness.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def main():
    conn = data.connect()
    df = pace_table(conn)
    res = analyze(df)
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    df.to_csv(OUT_CSV, index=False)
    FIG.mkdir(parents=True, exist_ok=True)
    _style()
    from .deep_analysis import DEEP_SET
    fig_trend(df, res, {fn: short for fn, short in DEEP_SET.items()})
    fig_robustness(res)
    print(json.dumps({k: v for k, v in res.items() if k != "leave_one_decade_out"}, indent=1))


if __name__ == "__main__":
    main()
