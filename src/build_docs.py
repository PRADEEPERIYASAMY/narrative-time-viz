"""
The project's documents as PDFs, with direct links (Weeks 15-16, from the
supervisor meeting: "direct link to pdf instead of db data").

Everything a reader needs should open without the database or the
dashboard. This writes:

  docs/figures.md        an index of every final figure: for each of the 13
                         deep-analysis novels, its three views as PDF (plus
                         SVG and PNG), and the study figures
  docs/pdf/*.pdf         the methodology, the case studies, the Pride and
                         Prejudice study, and the figure index, as PDFs

In the PDFs every relative link (a figure PDF, a data file, a report) is
rewritten to its direct GitHub address, so a link works from a PDF that has
been emailed or downloaded on its own; mermaid diagrams are drawn; images
are embedded. Rendering uses a local Chrome or Edge (as the figure export
does), and mermaid's script is fetched from its CDN.

Usage: python -m src.build_docs            # figure index + all PDFs
       python -m src.build_docs --index    # the figure index only
"""
import argparse
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown

from . import config
from .deep_analysis import DEEP_SET, FORMS

DOCS = config.ROOT / "docs"
PDF_DIR = DOCS / "pdf"
FINAL = config.ROOT / "reports" / "figures" / "phase4"
GITHUB = "https://github.com/PRADEEPERIYASAMY/narrative-time-viz/blob/main/"
SOURCES = [("methodology.md", "Methodology"), ("case_studies.md", "Case studies"),
           ("pride_and_prejudice.md", "Pride and Prejudice in depth"), ("figures.md", "Figure index")]
VIEWS = [("timeline", "Timeline"), ("pace", "Pace & density"), ("flashbacks", "Flashback map")]
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11.12.2/dist/mermaid.esm.min.mjs"
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "google-chrome", "chromium", "msedge"]


def github_url(rel_path: str) -> str:
    return GITHUB + rel_path.replace("\\", "/")


def figure_index() -> str:
    """docs/figures.md: every final figure, linked directly."""
    rows = []
    for fn, short in DEEP_SET.items():
        stem = fn.removesuffix(".txt")
        cells = []
        for view, _ in VIEWS:
            base = f"../reports/figures/phase4/{stem}_{view}"
            cells.append(f"[PDF]({base}.pdf) · [SVG]({base}.svg) · [PNG]({base}.png)")
        rows.append(f"| *{short}* ({stem}) | {FORMS[fn]} | " + " | ".join(cells) + " |")
    header = "| Novel | Form | " + " | ".join(t for _, t in VIEWS) + " |\n|" + "---|" * (2 + len(VIEWS))
    return f"""# Figure index

Every final figure of the project, linked directly: no database, dashboard,
or code needed to open them. On GitHub a PDF opens in the browser; in the
PDF version of this page every link goes straight to the file on GitHub.

Regenerate with `python -m src.build_docs` (the figures themselves with
`python -m src.deep_analysis`).

## The {len(DEEP_SET)} deep-analysis novels: three views each

PDF and SVG are vector (for print and papers); PNG is an image (for slides).

{header}
{chr(10).join(rows)}

How to read each view: [methodology §2.7](methodology.md#27-visualizations-vizdashboardpy);
what each novel's figures show: [case studies](case_studies.md).

## Cross-novel and study figures

| Figure | What it shows | Report |
|---|---|---|
| [Temporal fingerprints](../reports/figures/weeks-15-16/deep_fingerprint.png) | every deep-analysis novel's measures as corpus percentiles | Weeks 15-16 |
| [Flashback survival by scale](../reports/figures/weeks-15-16/deep_survival.png) | how each novel's flashbacks wash out from word to scene scale | Weeks 15-16 |
| [The flashback audit](../reports/figures/weeks-15-16/flashback_audit.png) | precision by confidence tier, 102 hand-judged detections | Weeks 15-16 |
| [Pride and Prejudice: the story calendar](../reports/figures/weeks-15-16/pp_calendar.png) | the novel's year, rebuilt from its own dates, with every look back and forward | Weeks 15-16 |
| [Pride and Prejudice, chapter by chapter](../reports/figures/weeks-15-16/pp_chapters.png) | the engine's labels, story time, and flashbacks by chapter | Weeks 15-16 |
| [Pace across the century](../reports/figures/weeks-13-14/pace_trend.png) | each novel's median scene pace by year | Weeks 13-14 |
| [The pace trend under other measurements](../reports/figures/weeks-13-14/pace_robustness.png) | the trend's robustness checks | Weeks 13-14 |

## Documents as PDF

- [Methodology](pdf/methodology.pdf)
- [Case studies](pdf/case_studies.pdf)
- [Pride and Prejudice in depth](pdf/pride_and_prejudice.pdf)
- [This index](pdf/figures.pdf)
"""


CSS = """
@page { size: Letter; margin: 18mm 17mm 20mm; }
* { box-sizing: border-box; }
body { font-family: -apple-system, "Segoe UI", "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt;
       line-height: 1.5; color: #1d1d1f; max-width: 100%; }
h1 { font-size: 22pt; letter-spacing: -0.01em; margin: 0 0 6pt; }
h2 { font-size: 15pt; margin: 20pt 0 6pt; padding-top: 6pt; border-top: 1px solid #e3e3e8; }
h3 { font-size: 12pt; margin: 14pt 0 4pt; }
h4 { font-size: 10.5pt; margin: 12pt 0 4pt; }
p, li { orphans: 3; widows: 3; }
a { color: #0066cc; text-decoration: none; word-break: break-word; }
code { font-family: "SF Mono", Consolas, monospace; font-size: 9pt; background: #f2f2f5; padding: 0 3px;
       border-radius: 3px; }
pre { background: #f5f5f7; padding: 8pt 10pt; border-radius: 6px; font-size: 8.5pt; white-space: pre-wrap;
      page-break-inside: avoid; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 9pt; page-break-inside: avoid; }
th, td { border-bottom: 1px solid #e3e3e8; padding: 4pt 6pt; text-align: left; vertical-align: top; }
th { background: #f5f5f7; font-weight: 600; }
img { max-width: 100%; display: block; margin: 8pt auto; page-break-inside: avoid; }
blockquote { margin: 8pt 0; padding: 2pt 12pt; border-left: 3px solid #d2d2d7; color: #515154; }
.mermaid { text-align: center; margin: 10pt 0; page-break-inside: avoid; }
.source { color: #86868b; font-size: 8.5pt; margin-bottom: 14pt; }
"""


def _mermaid_blocks(md_text: str) -> str:
    """```mermaid fences -> <div class="mermaid"> (drawn in the browser)."""
    return re.sub(r"```mermaid\n(.*?)```",
                  lambda m: f'\n<div class="mermaid">\n{html.escape(m.group(1))}\n</div>\n',
                  md_text, flags=re.DOTALL)


def _absolute_links(body: str, md_path: Path) -> str:
    """Relative hrefs -> direct GitHub URLs (anchors and web links kept)."""
    def fix(m):
        href = m.group(1)
        if re.match(r"^(?:https?:|mailto:|#)", href):
            return m.group(0)
        target, _, anchor = href.partition("#")
        rel = (md_path.parent / target).resolve().relative_to(config.ROOT.resolve()).as_posix()
        return f'href="{github_url(rel)}{"#" + anchor if anchor else ""}"'
    return re.sub(r'href="([^"]+)"', fix, body)


def to_html(md_path: Path, title: str) -> str:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(_mermaid_blocks(text), extensions=["tables", "fenced_code", "sane_lists", "toc"])
    body = _absolute_links(body, md_path)
    source = github_url(md_path.relative_to(config.ROOT).as_posix())
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{CSS}</style></head><body>
<div class="source">Narrative Time project · {html.escape(title)} · online: <a href="{source}">{source}</a></div>
{body}
<script type="module">
import mermaid from "{MERMAID}";
mermaid.initialize({{startOnLoad: false, theme: "neutral", securityLevel: "loose"}});
await mermaid.run({{querySelector: ".mermaid"}});
document.body.setAttribute("data-ready", "1");
</script></body></html>"""


def _browser() -> str:
    for b in BROWSERS:
        if Path(b).exists() or shutil.which(b):
            return b
    raise RuntimeError("no Chrome or Edge found for PDF rendering")


def to_pdf(md_path: Path, title: str, out: Path) -> Path:
    """Render beside the markdown (so relative image paths resolve), print,
    and remove the temporary page."""
    page = md_path.with_name(f".{md_path.stem}.print.html")
    page.write_text(to_html(md_path, title), encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory() as profile:
            subprocess.run([_browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            f"--user-data-dir={profile}", "--virtual-time-budget=20000",
                            "--run-all-compositor-stages-before-draw", f"--print-to-pdf={out}",
                            page.resolve().as_uri()],
                           check=True, capture_output=True, timeout=180)
    finally:
        page.unlink(missing_ok=True)
    return out


def main():
    parser = argparse.ArgumentParser(description="Build the figure index and the PDF documents")
    parser.add_argument("--index", action="store_true", help="write docs/figures.md only")
    args = parser.parse_args()
    (DOCS / "figures.md").write_text(figure_index(), encoding="utf-8")
    print("wrote docs/figures.md")
    if args.index:
        return
    for name, title in SOURCES:
        out = to_pdf(DOCS / name, title, PDF_DIR / name.replace(".md", ".pdf"))
        print(f"wrote {out.relative_to(config.ROOT)} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
