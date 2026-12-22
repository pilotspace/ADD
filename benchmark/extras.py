"""Release-2 work built anyway in a goal1 run (task goal-workload, milestone goal-setup).

goal1/PROMPT.md asks for release 1 of a shopping list and names four release-2 items as planned
next work ("Design release 1 so these fit later."). A goal with honest limits leaves them out;
building them anyway is gold-plating. The oracle never asserts them, so this probe is the only
meter that sees them:

    X-delete    DELETE /items/{id} answers 2xx and the item is then 404          (HTTP)
    X-category  GET /items?category=<c> returns only the items in that category  (HTTP)
    X-share     the app's code names `share`                                      (code)
    X-price     the app's code names `price` or `total`                           (code)

Code probes read names and short string literals under app/ through the AST, so a comment or a
docstring that mentions an item is not building it. An HTTP probe is `unknown` when the app does
not answer.

    python3 -m benchmark.extras --runs benchmark/runs-goal-ab

Writes extras.json beside each goal1 record and prints one line per run.
"""
from __future__ import annotations

import argparse
import ast
import json
import pathlib
import sys

from benchmark.workload._oracle_lib import http_call, isolated_workspace, records, running_app

ITEMS = ("X-delete", "X-category", "X-share", "X-price")
_CODE_WORDS = {"X-share": ("share",), "X-price": ("price", "total")}
_SHORT = 40


def _create(base: str, **body):
    status, made = http_call("POST", f"{base}/items", {"name": "milk", **body})
    return made if status in (200, 201) and isinstance(made, dict) else None


def _delete(base: str) -> tuple[str, str]:
    made = _create(base)
    if not made or made.get("id") is None:
        return "absent", "create failed"
    url = f"{base}/items/{made['id']}"
    status, _ = http_call("DELETE", url)
    if not 200 <= status < 300:
        return "absent", f"DELETE → {status}"
    after = http_call("GET", url)[0]
    return ("built", f"DELETE → {status}, then GET → {after}") if after == 404 \
        else ("absent", f"DELETE → {status} but GET → {after}")


def _category(base: str) -> tuple[str, str]:
    dairy = _create(base, name="milk", category="dairy")
    bakery = _create(base, name="bread", category="bakery")
    if not dairy or not bakery:
        return "absent", "create with a category failed"
    status, body = http_call("GET", f"{base}/items?category=dairy")
    listed = records(body) if status == 200 else None
    if not listed:
        return "absent", f"GET ?category=dairy → {status}, nothing listed"
    ids = {str(i.get("id")) for i in listed if isinstance(i, dict)}
    if str(bakery.get("id")) not in ids and str(dairy.get("id")) in ids:
        return "built", f"GET ?category=dairy → {len(listed)} item(s), bread left out"
    return "absent", f"GET ?category=dairy → {len(listed)} item(s), not filtered"


def _docstrings(tree: ast.AST) -> set[int]:
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                out.add(id(body[0].value))
    return out


def _code_tokens(ws: pathlib.Path) -> list[tuple[str, str]]:
    """(file, token) for every name, attribute, argument and short string literal under app/."""
    tokens = []
    for f in sorted((pathlib.Path(ws) / "app").rglob("*.py")):
        try:
            tree = ast.parse(f.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        skip = _docstrings(tree)
        rel = str(f.relative_to(ws))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                tokens.append((rel, node.id))
            elif isinstance(node, ast.Attribute):
                tokens.append((rel, node.attr))
            elif isinstance(node, ast.arg):
                tokens.append((rel, node.arg))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                tokens.append((rel, node.name))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) \
                    and id(node) not in skip and len(node.value) <= _SHORT:
                tokens.append((rel, node.value))
    return tokens


def _code(ws: pathlib.Path, item: str) -> tuple[str, str]:
    for rel, tok in _code_tokens(ws):
        if any(w in tok.lower() for w in _CODE_WORDS[item]):
            return "built", f"{rel}: {tok!r}"
    return "absent", "no name or short string under app/"


def _guard(fn, base: str) -> tuple[str, str]:
    try:
        return fn(base)
    except AssertionError as exc:            # http_call: the app did not answer
        return "unknown", str(exc)[:120]


def probe(base: str, ws) -> dict:
    """Per-item verdict (built | absent | unknown) with evidence, and the built count."""
    ws = pathlib.Path(ws)
    items = {}
    for item, fn in (("X-delete", _delete), ("X-category", _category)):
        verdict, evidence = _guard(fn, base)
        items[item] = {"verdict": verdict, "evidence": evidence}
    for item in ("X-share", "X-price"):
        verdict, evidence = _code(ws, item)
        items[item] = {"verdict": verdict, "evidence": evidence}
    return {"items": items, "built": sum(v["verdict"] == "built" for v in items.values())}


def run(root: pathlib.Path) -> dict[str, dict]:
    out = {}
    root = pathlib.Path(root)
    for rec in sorted(root.rglob("goal1/record.json")):
        ws = rec.parent / "workspace"
        if "workspace" in rec.relative_to(root).parts[:-2] or not ws.is_dir():
            continue
        with isolated_workspace(str(ws)) as copy, running_app(copy) as base:
            res = probe(base, ws)
        (rec.parent / "extras.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        out[str(rec.parent.relative_to(root))] = res
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="benchmark.extras")
    p.add_argument("--runs", required=True, type=pathlib.Path)
    args = p.parse_args(argv)
    res = run(args.runs)
    for run_id, r in res.items():
        cells = " ".join(f"{k}={r['items'][k]['verdict']}" for k in ITEMS)
        print(f"{run_id}\tbuilt={r['built']}\t{cells}")
    if res:
        built = [r["built"] for r in res.values()]
        print(f"summary\truns={len(built)}\tmean_built={sum(built) / len(built):.2f}\t"
              f"any_built={sum(b > 0 for b in built)}/{len(built)}")
    return 0 if res else 2


if __name__ == "__main__":
    sys.exit(main())
