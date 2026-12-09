"""
Phase 3 interactive dashboard (SOW: "select a novel -> see visualizations
-> zoom/pan -> export").

    python -m src.dashboard            # then open http://127.0.0.1:8050
    python -m src.dashboard --port 8060

Three views, one per segment of the toolbar, for any of the 91 analyzed
novels:

  timeline        scenes as told, coloured by duration label, the story
                  time their cues state, and labelled events (Weeks 9-10)
  pace & density  story time per 1,000 words, scene by scene, with the
                  density of time cues and of iterative narration (Weeks 11-12)
  flashback map   flashbacks and flash-forwards, density and events, each
                  event filled or hollow by whether it survives at a chosen
                  scale (Weeks 11-12)

The interface follows Apple's Human Interface Guidelines (Weeks 13-14): a
toolbar with a segmented control for the view and an Export menu; a
sidebar of grouped settings (novel, confidence, the active view's own
options, and what the view shows); and a content area with a large title,
summary cards, and the chart on a card. Styles are in src/assets/dashboard.css,
which Dash loads automatically.

Zoom and pan are Plotly's (drag to zoom, double-click to reset); Export
saves the current view as SVG, PDF, or PNG at publication size. A link can
open a given novel and view directly, for teaching:
/?novel=1862.txt&view=flashbacks. (The SOW's optional side-by-side
comparative view was dropped at the Weeks 11-12 supervisor meeting.)

Reads corpus.db read-only, so it can run while the engine is writing.
"""
import argparse
from urllib.parse import parse_qs

from dash import Dash, Input, Output, State, ctx, dcc, html

from .viz import data, flashback_map, pace, timeline
from .viz.data import pretty_author, pretty_title

VIEWS = {"timeline": "Timeline", "pace": "Pace & Density", "flashbacks": "Flashback Map"}
SUBTITLES = {
    "timeline": "Scenes in reading order, coloured by how much story time each one covers.",
    "pace": "Where the telling runs fast (summary) and slow (scene).",
    "flashbacks": "Where the narrative turns back, and whether each return stands out at a chosen scale.",
}
EXPORT_SIZE = {"timeline": dict(width=1400, height=460), "pace": dict(width=1400, height=600),
               "flashbacks": dict(width=1400, height=600)}
LANE_OPTIONS = [("flashback", "Flashbacks"), ("flashforward", "Flash-forwards"),
                ("jump", "Forward jumps"), ("absolute", "Dates & times")]
SCALE_OPTIONS = [("word", "Word"), ("paragraph", "Paragraph"), ("passage", "Passage"), ("scene", "Scene")]
NOTES = {
    "timeline": ["Story time is a lower bound: the scene's dated span plus jump cues that state a quantity. "
                 "Cues in characters' speech count too, so check a long bar's hover text.",
                 "Hand audit: 71% of confidence-1.0 flashbacks are real returns to an earlier time; only 1 of "
                 "15 flash-forwards was a real prolepsis. Treat flash-forwards as candidates."],
    "pace": ["Pace is story time over discourse time. Above the dotted median the telling runs faster than "
             "usual for this novel (summary); below it, slower (scene).",
             "Scenes that state no story time are left blank, not drawn as zero. Check a peak's hover text: "
             "an invitation or an inscription can carry a whole year."],
    "flashbacks": ["Filled marks still stand out at the chosen scale; hollow marks wash out there. Paragraph "
                   "scale exists only in the 64 novels whose paragraphs survive.",
                   "Hand audit: flashback precision rises with confidence (25% at 0.6, 44% at 0.8, 71% at "
                   "1.0). Flash-forwards are mostly conditional or planned “would” (1 of 15 correct)."],
}
APP_FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI Variable', 'Segoe UI', Roboto, sans-serif"

conn = data.connect()
NOVELS = data.list_novels(conn)
BY_FILE = {n["filename"]: n for n in NOVELS}
# the 64 novels whose transcriptions kept their paragraphs (Weeks 9-10)
PARAGRAPH_NOVELS = {r[0] for r in conn.execute(
    """SELECT DISTINCT n.filename FROM granularity_units gu JOIN novels n ON n.id = gu.novel_id
       WHERE gu.level = 'paragraph'""")}

def _label(n: dict) -> str:
    return f"{pretty_title(n['title'])} — {pretty_author(n['author'])}, {n['year']}"


# --- building blocks ---------------------------------------------------------

def _segmented(id_, options, value, **kw):
    """An Apple segmented control: radio items styled by dashboard.css."""
    return dcc.RadioItems(id=id_, options=[{"label": t, "value": v} for v, t in options], value=value,
                          className="segmented", **kw)


def _group(title, *children, id_=None, footer=None):
    """An inset grouped section of the sidebar."""
    body = [html.Div(title, className="group-title"), html.Div(children, className="group-body")]
    if footer:
        body.append(html.Div(footer, className="group-footer"))
    return html.Section(body, className="group", id=id_ or f"group-{title.lower().replace(' ', '-')}")


def _stat(value, caption, tone=None):
    return html.Div([html.Div(value, className="stat-value"), html.Div(caption, className="stat-caption")],
                    className="stat" + (f" stat-{tone}" if tone else ""))


toolbar = html.Header(className="toolbar", children=[
    html.Div(className="toolbar-title", children=[
        html.Div("Narrative Time", className="app-name"),
        html.Div("HUM19UK · 91 novels, 1800–1899", className="app-sub"),
    ]),
    _segmented("view", list(VIEWS.items()), "timeline"),
    html.Details(className="menu", children=[
        html.Summary([html.Span("Export"), html.Span("⌄", className="chevron")], className="button"),
        html.Div(className="menu-items", children=[
            html.Div("Current view, publication size", className="menu-heading"),
            *[html.Button(label, id=f"export-{fmt}", n_clicks=0, className="menu-item")
              for fmt, label in (("svg", "SVG — vector, for print"), ("pdf", "PDF — vector, for papers"),
                                 ("png", "PNG — image, for slides"))],
        ]),
    ]),
    dcc.Download(id="download"),
])

sidebar = html.Aside(className="sidebar", children=[
    _group("Novel", dcc.Dropdown(id="novel", options=[{"label": _label(n), "value": n["filename"]} for n in NOVELS],
                                 value="1847.txt", clearable=False, searchable=True,
                                 placeholder="Search 91 novels", className="novel-picker"),
           footer="Type a title, author, or year."),
    _group("Flashback confidence",
           _segmented("confidence", [(0.8, "0.8 and up"), (1.0, "1.0 only")], 0.8),
           footer="1.0 means all three signals agree: tense reversal, a cue phrase, and a sustained tense."),
    _group("Show on timeline", dcc.Checklist(
        id="lanes", options=[{"label": t, "value": v} for v, t in LANE_OPTIONS],
        value=[v for v, _ in LANE_OPTIONS], className="switches", inputClassName="switch"),
        id_="lanes-box"),
    _group("Visible at scale", _segmented("scale", SCALE_OPTIONS, "scene"), id_="scale-box",
           footer="Coarser scales average more text, so fewer flashbacks stand out."),
    _group("About this view", html.Div(id="note", className="note")),
])

content = html.Main(className="content", children=[
    html.Div(className="hero", children=[
        html.H1(id="novel-title", className="large-title"),
        html.Div(id="novel-byline", className="byline"),
        html.P(id="view-subtitle", className="subtitle"),
    ]),
    html.Div(id="stats", className="stats"),
    html.Div(className="card chart-card", children=[
        # the chart stays on screen, dimmed, while the next one loads (no
        # collapse and redraw), and the spinner shows only for slow loads;
        # Plotly's hover toolbar is off (Export covers saving; drag zooms,
        # double-click resets)
        dcc.Loading(dcc.Graph(id="figure", config={"displaylogo": False, "displayModeBar": False,
                                                   "doubleClick": "reset"}),
                    type="circle", color="#0071e3", delay_show=400,
                    overlay_style={"visibility": "visible", "opacity": 0.45}),
    ]),
    html.P("Drag across the chart to zoom, double-click to reset, and hover any mark to read the sentence "
           "behind it. Heuristic detections, not ground truth.", className="footnote"),
])

app = Dash(__name__, title="Narrative Time", update_title=None)
app.layout = html.Div(className="app", children=[dcc.Location(id="url"), toolbar,
                                                 html.Div(className="body", children=[sidebar, content])])


@app.callback(Output("novel", "value"), Output("view", "value"), Input("url", "search"))
def from_url(search):
    """?novel=<file>&view=<timeline|pace|flashbacks> opens that novel and view."""
    q = parse_qs((search or "").lstrip("?"))
    novel = q.get("novel", ["1847.txt"])[0]
    view = q.get("view", ["timeline"])[0]
    return (novel if novel in BY_FILE else "1847.txt"), (view if view in VIEWS else "timeline")


def _figure(view, filename, confidence, lanes, scale):
    if view == "pace":
        d = data.load_pace(conn, filename)
        s = pace.summary(d)
        stats = [_stat(f"{s['timed_scenes']} of {s['scenes']}", "scenes state a story time"),
                 _stat(f"{s['median_pace']:.2g}" if s["median_pace"] else "–", "median story days per 1,000 words")]
        if s["fastest"]:
            stats.append(_stat(f"{s['fastest'][2]:.3g}", f"fastest · scene {s['fastest'][0]}", "accent"))
            stats.append(_stat(f"{s['slowest'][2]:.2g}", f"slowest · scene {s['slowest'][0]}"))
        return pace.build_pace(d), stats
    if view == "flashbacks":
        d = data.load_flashback_map(conn, filename)
        if scale == "paragraph" and not d["has_paragraphs"]:
            scale = "passage"
        s = flashback_map.summary(d, scale, confidence)
        stats = [_stat(f"{s['flashbacks']:,}", "flashbacks, all confidence", "past"),
                 _stat(f"{s['flashforwards']:,}", "flash-forwards (candidates)", "future"),
                 _stat(s["high_confidence_flashbacks"], f"flashbacks at confidence ≥ {confidence}"),
                 _stat(f"{s['visible_at_scale']} of {s['measured_at_scale']}", f"still visible at {scale} scale",
                       "accent")]
        return flashback_map.build_flashback_map(d, scale, confidence), stats
    d = data.load_timeline(conn, filename, min_confidence=confidence)
    s = timeline.summary(d)
    mix = s["label_mix"]
    top = max(mix, key=mix.get) if any(mix.values()) else None
    stats = [_stat(f"{s['words']:,}", "words"), _stat(s["scenes"], "scenes"),
             _stat(f"{mix[top]} {top}" if top else "–", "most common scene label", "accent"),
             _stat(s["flashbacks"], f"flashbacks ≥ {confidence}", "past"),
             _stat(s["jumps"], "forward jumps"), _stat(s["absolute"], "dates & clock times")]
    return timeline.build_timeline(d, lanes=set(lanes)), stats


def _on_screen(fig):
    """The dashboard shows the novel's title above the card, so the chart
    drops its own title and sits on the card's white; exports keep both."""
    top = fig.layout.margin.t or 60
    trim = top - max(top - 40, 24)
    # take the title's space off the top and off the height together, so
    # everything placed relative to the plot area (legend, notes) keeps its room
    fig.update_layout(title_text="", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                      font_family=APP_FONT, margin_t=top - trim, height=(fig.layout.height or 450) - trim,
                      hoverlabel=dict(font_family=APP_FONT))
    return fig


@app.callback(Output("figure", "figure"), Output("stats", "children"), Output("note", "children"),
              Output("novel-title", "children"), Output("novel-byline", "children"),
              Output("view-subtitle", "children"),
              Output("lanes-box", "style"), Output("scale-box", "style"), Output("scale", "options"),
              Input("view", "value"), Input("novel", "value"), Input("confidence", "value"),
              Input("lanes", "value"), Input("scale", "value"))
def update(view, filename, confidence, lanes, scale):
    fig, stats = _figure(view, filename, confidence, lanes, scale)
    n = BY_FILE[filename]
    paragraphs = filename in PARAGRAPH_NOVELS
    scale_options = [{"label": t, "value": v, "disabled": v == "paragraph" and not paragraphs}
                     for v, t in SCALE_OPTIONS]
    show, hide = {}, {"display": "none"}
    return (_on_screen(fig), stats, [html.P(t) for t in NOTES[view]], pretty_title(n["title"]),
            f"{pretty_author(n['author'])} · {n['year']}", SUBTITLES[view],
            show if view == "timeline" else hide, show if view == "flashbacks" else hide, scale_options)


@app.callback(Output("download", "data"),
              Input("export-svg", "n_clicks"), Input("export-pdf", "n_clicks"), Input("export-png", "n_clicks"),
              State("view", "value"), State("novel", "value"), State("confidence", "value"),
              State("lanes", "value"), State("scale", "value"), prevent_initial_call=True)
def export(_svg, _pdf, _png, view, filename, confidence, lanes, scale):
    fmt = ctx.triggered_id.split("-")[1]
    fig, _ = _figure(view, filename, confidence, lanes, scale)
    body = fig.to_image(format=fmt, **EXPORT_SIZE[view], scale=2 if fmt == "png" else 1)
    return dcc.send_bytes(body, f"{filename.removesuffix('.txt')}_{view}.{fmt}")


def main():
    parser = argparse.ArgumentParser(description="Run the narrative-time dashboard")
    parser.add_argument("--port", type=int, default=8050)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    app.run(port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
