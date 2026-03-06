# src/goal2/engine/v4_minimal_io.py
from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
from typing import List


def sent_v1(text: str, abbreviation_list: List[str]) -> List[str]:
    """
    Minimal deterministic sentence splitter for Step3-A gates.
    - respects abbreviations (e.g., "Dr.")
    - preserves decimals (e.g., 3.14)
    - splits on . ! ? and also respects blank lines
    """
    t = (text or "").replace("\r\n", "\n").strip()
    if not t:
        return []

    # protect abbreviations: "Dr." -> "Dr<ABBR_DOT>"
    protected = {}
    for i, abbr in enumerate(abbreviation_list or []):
        key = f"<ABBR{i}>"
        protected[key] = abbr
        t = t.replace(abbr, abbr.replace(".", "<ABBR_DOT>"))

    # protect decimals: 3.14 -> 3<DEC_DOT>14
    out_chars = []
    n = len(t)
    i = 0
    while i < n:
        ch = t[i]
        if ch == "." and i > 0 and i + 1 < n and t[i - 1].isdigit() and t[i + 1].isdigit():
            out_chars.append("<DEC_DOT>")
        else:
            out_chars.append(ch)
        i += 1
    t = "".join(out_chars)

    # split by sentence enders, also treat blank lines as separators
    sentences: List[str] = []
    buf: List[str] = []
    for ch in t:
        buf.append(ch)
        if ch in ".!?":
            s = "".join(buf).strip()
            buf = []
            if s:
                sentences.append(s)
    tail = "".join(buf).strip()
    if tail:
        sentences.append(tail)

    # additionally split by blank lines (if any sentence contains them)
    final: List[str] = []
    for s in sentences:
        parts = [p.strip() for p in s.split("\n\n") if p.strip()]
        final.extend(parts)

    # restore protected tokens
    final2: List[str] = []
    for s in final:
        s = s.replace("<DEC_DOT>", ".").replace("<ABBR_DOT>", ".")
        final2.append(s)
    return final2


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip_stack = []  # script/style
        self._chunks: List[str] = []
        self._block_break = False

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in ("script", "style", "head"):
            self._skip_stack.append(tag)
            return
        if tag in ("p", "div", "br", "h1", "h2", "h3", "h4", "h5", "h6", "li"):
            self._chunks.append("\n\n")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if self._skip_stack and tag == self._skip_stack[-1]:
            self._skip_stack.pop()

    def handle_data(self, data):
        if self._skip_stack:
            return
        s = (data or "").strip()
        if not s:
            return
        self._chunks.append(s)

    def text(self) -> str:
        # normalize: collapse excessive whitespace but keep double-newline blocks
        raw = "".join(self._chunks)
        raw = raw.replace("\r\n", "\n")
        # collapse spaces
        lines = [ln.strip() for ln in raw.split("\n")]
        # rebuild while preserving blank-line separators from "\n\n"
        rebuilt = "\n".join(lines)
        # collapse multiple blank lines
        while "\n\n\n" in rebuilt:
            rebuilt = rebuilt.replace("\n\n\n", "\n\n")
        return rebuilt.strip()


def dom_canonical_v1(html: str) -> str:
    """
    Minimal deterministic DOM->text canonicalizer for Step3-A gates.
    - strips script/style
    - extracts visible text
    - keeps block separation as blank lines
    """
    p = _TextExtractor()
    p.feed(html or "")
    return p.text()
