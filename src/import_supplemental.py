"""
Prepare a supplemental novel (SOW Draft 1: "~10-20 additional novels" --
18th-century novels, 20th-century modernists, 1-2 American novels -- to be
chosen by Dr. Ross and shared in early January 2027) for the pipeline.

Most will come from Project Gutenberg, whose plain-text files differ from
HUM19UK's in three ways this handles:

  header       Gutenberg has none in the corpus's form; this writes one
               (<Title: >, <Author: >, <Publication date: >, <Source: >,
               <Page numbers: no>) from the command line, and wraps the
               body in <text>...</text>, so preprocess.py reads the file
               exactly as it reads a HUM19UK novel
  boilerplate  the Project Gutenberg licence before *** START *** and
               after *** END *** (preprocess.py's own rule)
  front matter title page, contents, and preface before the novel begins.
               A contents list repeats the chapter headings, so the novel
               is taken to start at the first heading that is followed by
               at least MIN_OPENING_WORDS words before the next heading.
               What was cut is printed, to be read before the file is
               trusted (the Weeks 9-10 rule for apparatus).

Chapters in plain text ("CHAPTER III", "BOOK II") are already handled by
preprocess.py's plain-text division fallback. The prepared file goes to
data/raw/_supplemental/, which build_pipeline.py skips (directories
starting "_"), so nothing changes in the 91-novel corpus until the
supplemental texts are ingested on purpose; the file is listed in
data/raw/_supplemental/manifest.csv, and a QC line (words, divisions,
sentences, warnings) shows how preprocess.py will read it.

    python -m src.import_supplemental path/to/pg1234.txt --title "Tom Jones" \\
        --author "Henry Fielding" --year 1749 --source "Project Gutenberg #6593"
"""
import argparse
import csv
import re
from pathlib import Path

from . import config
from .preprocess import _normalize_encoding, _strip_gutenberg_boilerplate, parse_novel

OUT_DIR = config.RAW_DIR / "_supplemental"
MANIFEST_FIELDS = ["filename", "title", "author", "year", "source", "words", "divisions", "sentences",
                   "front_matter_words_cut", "warnings"]
MIN_OPENING_WORDS = 200
HEADING = re.compile(r"^[ \t]*(?:CHAPTER|BOOK|PART|VOLUME|LETTER)[ \t]+(?:[IVXLCDM]+|\d+|[A-Z][a-z]+)\b.*$",
                     re.IGNORECASE | re.MULTILINE)


def slug(title: str, year: int) -> str:
    """A filename in the corpus's style: the year, then a short title."""
    words = re.sub(r"[^a-z0-9 ]", "", title.lower()).split()
    return f"{year}_{'_'.join(words[:4])}.txt"


def find_opening(body: str) -> int:
    """Offset where the novel begins: the first heading followed by at
    least MIN_OPENING_WORDS words before the next heading (a contents list
    has headings a line apart). 0 if the text has no such heading."""
    heads = [m.start() for m in HEADING.finditer(body)]
    for here, nxt in zip(heads, heads[1:] + [len(body)]):
        if len(body[here:nxt].split()) >= MIN_OPENING_WORDS:
            return here
    return 0


def prepare(raw: bytes, title: str, author: str, year: int, source: str) -> tuple[str, str]:
    """The file's text in the corpus's form, and the front matter cut."""
    text = _strip_gutenberg_boilerplate(_normalize_encoding(raw)).strip("\n")
    start = find_opening(text)
    cut, body = text[:start], text[start:]
    header = "\n".join([f"<Title: {title}>", f"<Author: {author}>", f"<Publication date: {year}>",
                        f"<Source: {source}>", "<Page numbers: no>"])
    return f"{header}\n<text>\n{body.strip()}\n</text>\n", cut


def import_novel(path: Path, title: str, author: str, year: int, source: str, out_dir: Path = OUT_DIR) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    text, cut = prepare(path.read_bytes(), title, author, year, source)
    out = out_dir / slug(title, year)
    out.write_text(text, encoding="utf-8")
    novel = parse_novel(out)
    row = {"filename": out.name, "title": title, "author": author, "year": year, "source": source,
           "words": novel.word_count, "divisions": len(novel.divisions), "sentences": len(novel.sentences),
           "front_matter_words_cut": len(cut.split()), "warnings": "; ".join(novel.warnings)}
    manifest = out_dir / "manifest.csv"
    rows = [r for r in csv.DictReader(open(manifest, encoding="utf-8"))] if manifest.exists() else []
    rows = [r for r in rows if r["filename"] != out.name] + [row]
    with open(manifest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, MANIFEST_FIELDS)
        w.writeheader()
        w.writerows(rows)
    row["front_matter"] = cut
    return row


def main():
    parser = argparse.ArgumentParser(description="Prepare a supplemental (e.g. Project Gutenberg) novel")
    parser.add_argument("path", type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--year", type=int, required=True, help="year of first publication")
    parser.add_argument("--source", default="Project Gutenberg")
    args = parser.parse_args()
    row = import_novel(args.path, args.title, args.author, args.year, args.source)
    print(f"{row['filename']}: {row['words']:,} words, {row['divisions']} divisions, {row['sentences']:,} sentences"
          + (f"; warnings: {row['warnings']}" if row["warnings"] else ""))
    print(f"front matter cut ({row['front_matter_words_cut']} words) -- read it before trusting the file:")
    print("  " + " ".join(row["front_matter"].split())[:600])


if __name__ == "__main__":
    main()
