"""
The reading page behind every mark (Weeks 15-16, from the supervisor
meeting): a whole chapter of the novel, scrolled to the sentence a
detection came from, with that sentence highlighted and its cue words
marked, so a reader can check the detection in context.

The dashboard serves it at /read/<novel>?s=<sentence>&c=<cue> (or ?d=<chapter
id> for a chapter alone). It is plain HTML: it prints, or saves as PDF,
from the browser, with the highlight kept.
"""
import html
from urllib.parse import quote

from . import data

CSS = """
:root { --label:#1d1d1f; --label2:#6e6e73; --label3:#8e8e93; --accent:#0071e3; --hairline:#e3e3e8;
        --past:#eb6834; }
* { box-sizing: border-box; }
html { scrollbar-gutter: stable; }
body { margin:0; background:#f5f5f7; color:var(--label); font-size:17px; line-height:1.6;
       font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI Variable Text","Segoe UI",Roboto,sans-serif;
       -webkit-font-smoothing:antialiased; }
header { position:sticky; top:0; z-index:5; background:#fbfbfd; border-bottom:1px solid var(--hairline);
         padding:12px 24px; display:flex; align-items:center; gap:16px; flex-wrap:wrap; }
header .what { flex:1; min-width:240px; }
header .novel { font-weight:600; font-size:15px; }
header .where { font-size:13px; color:var(--label2); }
a.btn, button.btn { display:inline-flex; align-items:center; height:30px; padding:0 14px; border-radius:999px;
       font:inherit; font-size:13px; font-weight:600; text-decoration:none; cursor:default; border:0; }
a.btn.secondary { background:#e8e8ed; color:var(--label); }
button.btn { background:var(--accent); color:#fff; }
a.btn.disabled { opacity:.35; pointer-events:none; }
main { max-width:760px; margin:28px auto 80px; padding:36px 48px; background:#fff; border:1px solid var(--hairline);
       border-radius:16px; }
h1 { font-size:26px; letter-spacing:-.01em; margin:0 0 4px; }
.byline { color:var(--label2); margin-bottom:22px; }
.notice { font-size:13px; color:var(--label2); background:#f5f5f7; border-radius:10px; padding:10px 14px;
          margin-bottom:22px; }
p { margin:0 0 1em; font-family:"New York","Iowan Old Style",Georgia,"Times New Roman",serif; font-size:18px;
    line-height:1.65; }
.s { scroll-margin-top:40vh; }
.s:target, .s.target { background:#fdebd3; border-radius:4px; box-shadow:0 0 0 3px #fdebd3; }
.cue { background:var(--past); color:#fff; border-radius:3px; padding:0 3px; font-weight:600; }
.num { font-size:11px; color:var(--label3); vertical-align:super; margin-right:2px; user-select:none; }
@media print {
  header { position:static; border:0; }
  header a, header button { display:none; }
  body { background:#fff; }
  main { border:0; margin:0 auto; padding:0; max-width:none; }
  .s.target { box-shadow:none; }
}
"""


def _sentence_html(index: int, text: str, target: bool, cue: str) -> str:
    body = "".join(f'<span class="cue">{html.escape(t)}</span>' if is_cue else html.escape(t)
                   for t, is_cue in (data.cue_spans(text, cue) if target else [(text, False)]))
    cls = "s target" if target else "s"
    return f'<span id="s{index}" class="{cls}"><span class="num">{index}</span>{body}</span>'


def render(chapter: dict, target: int | None = None, cue: str = "") -> str:
    """The reading page for one chapter (from viz.data.chapter_text)."""
    fn = chapter["filename"]
    nav = []
    for key, label in (("previous", "‹ Previous chapter"), ("next", "Next chapter ›")):
        did = chapter[key]
        href = f"/read/{quote(fn)}?d={did}" if did is not None else "#"
        nav.append(f'<a class="btn secondary{"" if did is not None else " disabled"}" href="{href}">{label}</a>')
    paras = "".join("<p>" + " ".join(_sentence_html(i, t, i == target, cue) for i, t in para) + "</p>"
                    for para in chapter["paragraphs"])
    notice = "" if chapter["paragraphs_survive"] else (
        '<div class="notice">This novel\'s transcription lost its paragraph breaks, so the chapter is shown as '
        "one block. Sentence numbers are the database's, as in the dashboard.</div>")
    where = html.escape(chapter["chapter"] or "the whole text") + (
        f" · sentence {target} highlighted" + (f" · cue: <b>{html.escape(cue)}</b>" if cue else "")
        if target is not None else "")
    title = html.escape(f"{chapter['title']} — {chapter['chapter']}")
    # centre the sentence once the page has laid out (the link's #s<n> jump
    # alone would leave it under the sticky header)
    scroll = (f"<script>addEventListener('load',()=>{{const t=document.getElementById('s{target}');"
              "if(t){t.scrollIntoView({block:'center'});}});</script>") if target is not None else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{CSS}</style></head>
<body><header><div class="what"><div class="novel">{html.escape(chapter['title'])}
<span style="font-weight:400;color:var(--label2)">({html.escape(chapter['author'])}, {chapter['year']})</span></div>
<div class="where">{where}</div></div>
{nav[0]}{nav[1]}<a class="btn secondary" href="/?novel={quote(fn)}">Back to the chart</a>
<button class="btn" onclick="window.print()">Save as PDF</button></header>
<main><h1>{html.escape(chapter['chapter'] or chapter['title'])}</h1>
<div class="byline">{html.escape(chapter['title'])} · {html.escape(chapter['author'])}, {chapter['year']}</div>
{notice}{paras}</main>{scroll}</body></html>"""
