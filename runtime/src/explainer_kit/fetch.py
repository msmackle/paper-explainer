"""Fetch a source document into a project folder.

    python -m explainer_kit.fetch <source> <project_dir> [--pages 12-40] [--title "..."]

`source` is any of:
  - an arXiv id (1706.03762) or an arxiv.org URL: the PDF and its metadata are downloaded;
  - any other http(s) URL that serves a PDF;
  - a path to a PDF on disk: a paper, a textbook chapter, a report, lecture
    notes, a standard, a manual.

Writes (the folder is called paper/ whatever the document is):
  paper/paper.pdf
  paper/meta.json        title, authors, source, kind, page range, outline, warnings
  paper/paper.md         full text, page by page (### Page N headers, the PDF's own page numbers)
  paper/pages/pNN.png    page renders, so figures drawn as vectors are visible
  paper/figures/*.png    embedded raster images
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pymupdf as fitz

ARXIV_ID = r"(?:\d{4}\.\d{4,5}(?:v\d+)?|[a-z\-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)"
ARXIV_BARE = re.compile(rf"(?:arxiv:)?({ARXIV_ID})", re.I)
ARXIV_URL = re.compile(rf"^https?://(?:[\w\-]+\.)?arxiv\.org/(?:abs|pdf|html)/({ARXIV_ID})", re.I)
UA = {"User-Agent": "paper-explainer/0.1"}
MAX_PAGES = 80  # past this, ask for --pages: nobody explains 300 pages in one video
JUNK_TITLE = re.compile(r"^(microsoft word|untitled|document\d*|slide \d+|powerpoint|.*\.(docx?|pptx?|tex|dvi|indd|pdf))",
                        re.I)


def _arxiv_id(src: str) -> str | None:
    """An arXiv id, only when the source is one: a bare id or an arxiv.org URL.

    A file path or some other URL that happens to contain digits like an id is
    not an arXiv paper.
    """
    if Path(src).exists():
        return None
    m = ARXIV_URL.match(src)
    if m:
        return m.group(1)
    m = ARXIV_BARE.fullmatch(src.strip())
    return m.group(1) if m else None


def _get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def _arxiv_meta(aid: str) -> dict:
    xml = _get(f"https://export.arxiv.org/api/query?id_list={aid}")
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = ET.fromstring(xml).find("a:entry", ns)
    if e is None:
        return {"arxiv_id": aid}
    clean = lambda s: re.sub(r"\s+", " ", s or "").strip()  # noqa: E731
    return {
        "arxiv_id": aid,
        "title": clean(e.findtext("a:title", namespaces=ns)),
        "authors": [clean(a.findtext("a:name", namespaces=ns)) for a in e.findall("a:author", ns)],
        "abstract": clean(e.findtext("a:summary", namespaces=ns)),
        "published": e.findtext("a:published", namespaces=ns),
    }


def _download_pdf(url: str) -> bytes:
    try:
        data = _get(url)
    except (urllib.error.URLError, TimeoutError) as ex:
        raise SystemExit(f"could not download {url}: {ex}\n"
                         "Download the PDF yourself and pass its path instead.") from ex
    if not data.lstrip()[:5].startswith(b"%PDF"):
        raise SystemExit(f"{url} did not return a PDF (it looks like a web page).\n"
                         "Open it in a browser, save or print it as a PDF, and pass that file's path.")
    return data


def _parse_pages(spec: str | None, n: int) -> tuple[int, int]:
    """'12-40', '12-' or '7' -> 1-based inclusive (first, last), clamped to the document."""
    if not spec:
        return 1, n
    m = re.fullmatch(r"\s*(\d+)\s*(?:(-|–|:|\.\.)\s*(\d*))?\s*", spec)
    if not m:
        raise SystemExit(f"--pages {spec!r}: use a range like 12-40, 12- or a single page 7")
    first = int(m.group(1))
    last = first if m.group(2) is None else (int(m.group(3)) if m.group(3) else n)
    if first < 1 or first > n or last < first:
        raise SystemExit(f"--pages {spec!r}: the document has pages 1 to {n}")
    return first, min(last, n)


def _guess_title(doc: fitz.Document, first: int) -> str | None:
    """The largest text near the top of the first page read: usually the title."""
    try:
        blocks = doc[first - 1].get_text("dict")["blocks"]
    except Exception:
        return None
    lines = []
    for b in blocks:
        for ln in b.get("lines", []):
            text = " ".join(s["text"] for s in ln["spans"]).strip()
            if len(text) >= 4 and any(c.isalpha() for c in text):
                lines.append((max(s["size"] for s in ln["spans"]), ln["bbox"][1], text))
    if not lines:
        return None
    top = max(size for size, _, _ in lines)
    title = " ".join(t for size, _, t in sorted((ln for ln in lines if ln[0] >= top - 0.5), key=lambda ln: ln[1])[:3])
    title = re.sub(r"\s+", " ", title).strip()
    return title if 4 <= len(title) <= 200 else None


def fetch(src: str, project: Path, pages: str | None = None, title: str | None = None) -> Path:
    out = project / "paper"
    pdf = out / "paper.pdf"

    aid = _arxiv_id(src)
    is_url = re.match(r"^https?://", src, re.I) is not None
    meta: dict = {}
    if not aid and not is_url:
        p = Path(src).expanduser()
        if not p.exists():
            raise SystemExit(f"{src}: no such file. Pass an arXiv id, a URL to a PDF, or a path to a PDF.")
        if p.is_dir():
            raise SystemExit(f"{src} is a folder. Pass one PDF file.")
        with open(p, "rb") as fh:
            if not fh.read(1024).lstrip()[:5].startswith(b"%PDF"):
                raise SystemExit(f"{src} is not a PDF. Export or print it to PDF first "
                                 "(Word, PowerPoint, a web page and Markdown can all do this).")

    (out / "pages").mkdir(parents=True, exist_ok=True)
    (out / "figures").mkdir(exist_ok=True)
    for old in list((out / "pages").glob("*.png")) + list((out / "figures").glob("*.png")):
        old.unlink()  # a re-fetch with a different --pages must not leave stale pages behind

    if aid:
        if not pdf.exists():
            pdf.write_bytes(_download_pdf(f"https://arxiv.org/pdf/{aid}"))
        try:
            meta = _arxiv_meta(aid)
        except Exception as ex:  # metadata is nice-to-have
            meta = {"arxiv_id": aid, "meta_error": str(ex)}
        meta.update(kind="arxiv", source=f"https://arxiv.org/abs/{aid}")
    elif is_url:
        pdf.write_bytes(_download_pdf(src))
        meta.update(kind="pdf", source=src)
    else:
        p = Path(src).expanduser()
        if p.resolve() != pdf.resolve():
            shutil.copyfile(p, pdf)
        meta.update(kind="pdf", source=str(p), file=p.name)

    doc = fitz.open(pdf)
    if doc.needs_pass:
        raise SystemExit(f"{src} is password-protected. Remove the password and try again.")
    info = doc.metadata or {}
    first, last = _parse_pages(pages, doc.page_count)
    n_read = last - first + 1
    if n_read > MAX_PAGES and not pages:
        toc = [(lvl, t, pg) for lvl, t, pg in doc.get_toc() if lvl <= 2]
        hint = "\n".join(f"    p{pg:>4}  {'  ' * (lvl - 1)}{t}" for lvl, t, pg in toc[:60])
        raise SystemExit(
            f"{src} has {doc.page_count} pages, which is too much for one video. Pick a chapter or "
            f"section with --pages a-b (up to about {MAX_PAGES} pages)."
            + (f"\n  Outline:\n{hint}" if hint else ""))

    if title:
        meta["title"] = title
    elif not meta.get("title"):
        embedded = (info.get("title") or "").strip()
        if embedded and not JUNK_TITLE.match(embedded) and not pages:
            meta["title"] = embedded
        else:  # a page range is a chapter: its own heading beats the book's title
            guess = _guess_title(doc, first)
            meta["title"] = guess or embedded or Path(urllib.parse.urlparse(src).path if is_url else src).stem
            if guess:
                meta["title_guessed"] = True
            if pages and embedded and not JUNK_TITLE.match(embedded):
                meta["from"] = embedded
    if not meta.get("authors") and (info.get("author") or "").strip():
        meta["authors"] = [a.strip() for a in re.split(r";| and |,(?! (?:Jr|Sr|PhD)\b)", info["author"]) if a.strip()]
    meta["pages"] = n_read
    meta["pdf_pages"] = doc.page_count
    if pages:
        meta["page_range"] = [first, last]
    outline = [{"level": lvl, "title": t, "page": pg} for lvl, t, pg in doc.get_toc()
               if lvl <= 3 and first <= pg <= last]
    if outline:
        meta["outline"] = outline

    width = max(2, len(str(last)))
    md = [f"# {meta.get('title', '')}\n"]
    n_fig = 0
    chars = []
    for i in range(first, last + 1):
        page = doc[i - 1]
        text = page.get_text("text")
        chars.append(len(text.strip()))
        md.append(f"\n### Page {i}\n\n{text}")
        page.get_pixmap(dpi=110).save(out / "pages" / f"p{i:0{width}}.png")
        for j, img in enumerate(page.get_images(full=True)):
            try:
                pix = fitz.Pixmap(doc, img[0])
                if pix.width < 120 or pix.height < 120:
                    continue
                if pix.n - pix.alpha >= 4:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                pix.save(out / "figures" / f"p{i:0{width}}_{j}.png")
                n_fig += 1
            except Exception:
                continue
    (out / "paper.md").write_text("".join(md))
    meta["embedded_figures"] = n_fig
    meta["words"] = len("".join(md).split())

    warnings = []
    empty = sum(c < 80 for c in chars)
    if empty == n_read:
        warnings.append("No text layer: this looks like a scanned PDF. paper.md is empty, so the analyst "
                        "must read the page images in paper/pages/. For better results run OCR first "
                        "(e.g. `ocrmypdf in.pdf out.pdf`) and fetch the result.")
    elif empty > max(2, n_read // 3):
        warnings.append(f"{empty} of {n_read} pages have almost no text (scans, slides or full-page "
                        "figures). Read those pages from paper/pages/.")
    if meta.get("title_guessed"):
        warnings.append(f"Title guessed from page {first}: check it, or pass --title.")
    if warnings:
        meta["warnings"] = warnings
    (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("project", type=Path)
    ap.add_argument("--pages", help="only read this page range of the PDF, e.g. 12-40")
    ap.add_argument("--title", help="title to use instead of the PDF's own")
    a = ap.parse_args(argv)
    out = fetch(a.source, a.project, a.pages, a.title)
    meta = json.loads((out / "meta.json").read_text())
    keys = ("title", "kind", "source", "pages", "page_range", "words", "embedded_figures", "arxiv_id", "warnings")
    print(json.dumps({k: meta[k] for k in keys if meta.get(k) is not None}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
