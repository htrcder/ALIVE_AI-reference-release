from __future__ import annotations

import ast
from pathlib import Path
from typing import Iterable, List, Tuple


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


KEYWORDS = {
    "reason", "reasoner", "answer", "respond", "inference",
    "kernel", "run", "execute", "solve", "query"
}


def _iter_py_files() -> Iterable[Path]:
    for p in SRC.rglob("*.py"):
        # __pycache__ etc skip
        if "__pycache__" in p.parts:
            continue
        yield p


def _name_hit(name: str) -> bool:
    n = name.lower()
    return any(k in n for k in KEYWORDS)


def _argcount(node: ast.FunctionDef) -> int:
    # ignore self/cls when present
    args = list(node.args.args)
    if args and args[0].arg in ("self", "cls"):
        args = args[1:]
    return len(args)


def _looks_like_exportv5_arg(node: ast.FunctionDef) -> bool:
    # heuristic: has 1 positional arg (after self/cls), often named exportv5/payload/data
    args = list(node.args.args)
    if args and args[0].arg in ("self", "cls"):
        args = args[1:]
    if len(args) != 1:
        return False
    nm = args[0].arg.lower()
    return nm in ("exportv5", "payload", "data", "graph", "bundle", "req", "input")


def _returns_status_detail(node: ast.FunctionDef) -> bool:
    # heuristic: contains "status" or "detail" string literals or attribute access
    class V(ast.NodeVisitor):
        def __init__(self) -> None:
            self.hit = False

        def visit_Constant(self, n: ast.Constant) -> None:
            if isinstance(n.value, str) and n.value in ("status", "detail", "UNKNOWN", "OK"):
                self.hit = True

        def visit_Attribute(self, n: ast.Attribute) -> None:
            if n.attr in ("status", "detail"):
                self.hit = True
            self.generic_visit(n)

        def visit_Subscript(self, n: ast.Subscript) -> None:
            # dict["status"] style
            if isinstance(n.slice, ast.Constant) and n.slice.value in ("status", "detail"):
                self.hit = True
            self.generic_visit(n)

    v = V()
    v.visit(node)
    return v.hit


def scan_file(path: Path) -> List[Tuple[str, str]]:
    src = path.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []

    results: List[Tuple[str, str]] = []

    # top-level functions
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            if _name_hit(n.name) and (_looks_like_exportv5_arg(n) or _returns_status_detail(n)):
                results.append(("function", n.name))
        elif isinstance(n, ast.ClassDef):
            # methods inside classes
            for m in n.body:
                if isinstance(m, ast.FunctionDef):
                    fullname = f"{n.name}.{m.name}"
                    if _name_hit(m.name) and (_looks_like_exportv5_arg(m) or _returns_status_detail(m)):
                        results.append(("method", fullname))

    return results


def main() -> int:
    if not SRC.exists():
        print("[FAIL] src/ not found")
        return 1

    hits = []
    for p in _iter_py_files():
        found = scan_file(p)
        for kind, name in found:
            rel = p.relative_to(ROOT).as_posix()
            hits.append((rel, kind, name))

    if not hits:
        print("[WARN] no candidates found")
        return 0

    print("[OK] reasoner entry candidates:")
    for rel, kind, name in sorted(hits):
        print(f"- {rel} :: {kind} :: {name}")

    print("\n[HINT] pick one that accepts ExportV5-like arg and produces status/detail or OK/UNKNOWN.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
