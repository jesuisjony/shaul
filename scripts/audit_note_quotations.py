#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lookup_verse import lookup
from normalize_verse_tags import normalize_names

TAG = re.compile(r"#([a-z0-9_]+?)_(\d+)_(\d+)(?:-(\d+))?\b")
HEBREW_RUN = re.compile(r"[א-ת֑-ׇ/״׳\"'־]+(?:[\s־]+[א-ת֑-ׇ/״׳\"'־]+)*")
GUILLEMETS = re.compile(r"«([^»]+)»")
ELLIPSIS = re.compile(r"\s*(?:…|\.\.\.)\s*")
TTH_LABEL = re.compile(r"TTH (\d+):(\d+)(?:[-–](\d+))?")


@dataclass(frozen=True)
class Quote:
    tag: str
    corpus: str
    text: str
    status: str


def hebrew_tokens(text: str) -> list[str]:
    text = re.sub(r"[֑-ׇ/״׳\"']", "", text)
    text = re.sub(r"[־׀׃]", " ", text)
    return [t for t in re.findall(r"[א-ת]+", text)]


def spanish_tokens(text: str) -> list[str]:
    return re.findall(r"[\wáéíóúüñא-ת]+", normalize_names(text)[0].lower())


def contains(haystack: list[str], needle: list[str]) -> bool:
    if not needle:
        return True
    n = len(needle)
    return any(haystack[i : i + n] == needle for i in range(len(haystack) - n + 1))


def segments_match(haystack: list[str], text: str, tokenize) -> bool:
    return all(contains(haystack, tokenize(part)) for part in ELLIPSIS.split(text) if tokenize(part))


def verse_texts(tag: str) -> tuple[str, dict[str, str]]:
    match = TAG.search(tag)
    book, chapter, first = match.group(1), int(match.group(2)), int(match.group(3))
    last = int(match.group(4) or first)
    texts: dict[str, list[str]] = {"oe": [], "tth": [], "delitzsch": []}
    unnumbered_superscription = lookup(f"{book}_{chapter}_1")["tag"].startswith("#salmos_")
    for verse in range(first - unnumbered_superscription, last + 1):
        found = lookup(f"{book}_{chapter}_{verse}") if verse else {}
        for corpus in texts:
            if found.get(corpus) and (verse >= first or corpus == "tth"):
                texts[corpus].append(found[corpus])
    return match.group(0), {k: " ".join(v) for k, v in texts.items() if v}


def split_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def audit_rows(lines: list[str]) -> list[Quote]:
    quotes: list[Quote] = []
    header: list[str] = []
    for line in lines:
        if not line.lstrip().startswith("|"):
            header = []
            continue
        cells = split_row(line)
        if not header:
            header = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        tag_match = TAG.match(cells[0])
        if not tag_match or len(cells) < 3:
            continue
        tag, texts = verse_texts(cells[0])
        hebrew = hebrew_tokens(" ".join(filter(None, (texts.get("oe"), texts.get("delitzsch")))))
        tth = spanish_tokens(texts.get("tth", ""))
        book = tag_match.group(1)
        for index, cell in enumerate(cells[1:-1], start=1):
            column = header[index] if index < len(header) else ""
            hebrew_cell = "" if "TTH" in column else GUILLEMETS.sub(" ", cell)
            for run in HEBREW_RUN.findall(hebrew_cell):
                if hebrew_tokens(run) in ([], ["יהוה"]):
                    continue
                status = "no-corpus" if not hebrew else "match" if segments_match(hebrew, run, hebrew_tokens) else "mismatch"
                quotes.append(Quote(tag, "hebrew", run.strip(), status))
            if "TTH" not in cell and "TTH" not in column:
                continue
            label = TTH_LABEL.search(cell)
            tth_cell = tth
            if label:
                chapter, first = int(label.group(1)), int(label.group(2))
                labeled = [lookup(f"{book}_{chapter}_{v}").get("tth", "") for v in range(first, int(label.group(3) or first) + 1)]
                tth_cell = spanish_tokens(" ".join(filter(None, labeled)))
            candidates = GUILLEMETS.findall(cell) if "«" in cell else [cell] if "TTH" in column else []
            for candidate in candidates:
                if not spanish_tokens(re.sub(r"[א-ת]+", "", candidate)):
                    continue
                status = "no-corpus" if not tth_cell else "match" if segments_match(tth_cell, candidate, spanish_tokens) else "mismatch"
                quotes.append(Quote(tag, "tth", candidate.strip(), status))
    return quotes


def main() -> int:
    paths = sys.argv[1:]
    if not paths:
        print("Usage: audit_note_quotations.py <note.md> [...]", file=sys.stderr)
        return 2
    totals = {"match": 0, "mismatch": 0, "no-corpus": 0}
    for path in paths:
        for quote in audit_rows(Path(path).read_text(encoding="utf-8").splitlines()):
            totals[quote.status] += 1
            if quote.status != "match":
                print(f"{path}: {quote.tag} {quote.corpus} {quote.status}: {quote.text}")
    print(f"quotations_matched={totals['match']} mismatch_candidates={totals['mismatch']} no_corpus={totals['no-corpus']}")
    return 1 if totals["mismatch"] else 0


if __name__ == "__main__":
    sys.exit(main())
