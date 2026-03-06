# src/phase1/alias.py
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

_WS_RE = re.compile(r"\s+")
# ASCII punctuation만 대상으로 “공백 치환” (결정론/단순)
_PUNCT_TRANS = str.maketrans({c: " " for c in r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"""})

def canonicalize(text: str) -> str:
    """
    Phase1 W1-T1:
    - unicode normalize
    - lower
    - punctuation normalize
    - whitespace normalize
    """
    if text is None:
        return ""

    s = unicodedata.normalize("NFKC", text)
    s = s.lower()
    s = s.translate(_PUNCT_TRANS)
    s = s.strip()
    s = _WS_RE.sub(" ", s)
    return s

@dataclass
class AliasResolver:
    """
    alias는 표면형 통합(동일 개체 통합) 용도만.
    IDF/Mass/후보선정 규칙에는 관여하면 안 됨.
    """
    parent: dict[str, str] = field(default_factory=dict)

    def _find(self, x: str) -> str:
        # path compression (결정론)
        p = self.parent.get(x, x)
        if p != x:
            p = self._find(p)
            self.parent[x] = p
        return p

    def _union(self, a: str, b: str) -> str:
        ra, rb = self._find(a), self._find(b)
        if ra == rb:
            return ra
        # 대표는 사전식(lexicographic) 최소로 고정 → 결정론
        rep = ra if ra < rb else rb
        other = rb if rep == ra else ra
        self.parent[other] = rep
        return rep

    def add_alias(self, a: str, b: str) -> str:
        ca, cb = canonicalize(a), canonicalize(b)
        if not ca or not cb:
            # 빈 값은 무시(표면형 통합 불가)
            return ""
        return self._union(ca, cb)

    def resolve(self, text: str) -> str:
        c = canonicalize(text)
        if not c:
            return ""
        return self._find(c)
