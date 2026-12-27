"""goal metrics — task goal quality and its effect on plan and build.

Task: .add/tasks/goal-metrics.md · milestone: .add/milestones/goal-setup.md.

Reads a run's `.add/tasks/*.md` and git history and answers, per task:

    plan       G1 kind (outcome | deliverable | activity) · G2 observable · G3 bounded · G4 single,
               done-when coverage by CHECKS, RULES that name an `out:` item
    execution  files changed outside the task's frozen `scope:` (housekeeping excluded),
               goal drift after the freeze, refreeze count, done-when answered in EVIDENCE

Both CARD forms parse: the one-line `goal: X · why: Y` and the goal block
(`goal:` · `why:` · `out:` · `done-when:`). The G1–G4 lint is a keyword heuristic (the one
goal-baseline used): a trend meter, not a judge, so the report prints every goal for audit.

Read-only: it reads record.json files and workspace git history, and writes one report.
"""
from __future__ import annotations

import argparse
import fnmatch
import pathlib
import re
import statistics
import subprocess
import sys

PLACEHOLDER = "<written once, at verify>"
HOUSEKEEPING = (".gitignore",)
HOUSE_PARTS = ("__pycache__", ".pytest_cache")

_VERB_START = re.compile(
    r"^(implement|build|add|create|make|write|run|compare|fix|cut|move|put|route|measure|define|"
    r"ship|bootstrap|scaffold|set up|deliver|refactor|update|support|enable|introduce)\b", re.I)
_STATE = re.compile(
    r"\b(is|are|returns?|refuses?|stays?|holds?|runs?|keeps?|has|have|works?|answers?|serves?|"
    r"rejects?|exists?|gets?|shows?|lists?|reports?|fails?|passes?|succeeds?|accepts?)\b")
# case-sensitive on purpose: "GET /bookings" is a route, not the verb "gets"
_THRESHOLD = re.compile(r"(≥|≤|>=|<=)\s*\d")
_CHECK_ID = re.compile(r"\bC\d+\b")
_STOP = frozenset("""
the and for with from that this into onto than then when where what which who whom whose will
are is was were been being has have had not but any all each every only its their our your
can may must should would could per via also more most less least one two request derived
""".split())


# --- parsing --------------------------------------------------------------------------------
def _section(text: str, name: str) -> str:
    """Every `## <name>` body in `text`, joined (a contract may hold several task files)."""
    return "\n".join(m.group(1) for m in
                     re.finditer(rf"^## {name}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S))


def _items(value: str, following: list[str]) -> list[str]:
    """Inline `a; b · c` items, or the `  - item` lines that follow an empty value."""
    if value.strip():
        return [p.strip() for p in re.split(r"\s*[;·]\s*", value) if p.strip()]
    out = []
    for line in following:
        m = re.match(r"^\s+[-*]\s+(.*\S)", line)
        if not m:
            break
        out.append(m.group(1).strip())
    return out


_FIELD = re.compile(r"^\s*(?:[·-]\s*)?(goal|why|out|limits|done-when):")


def _join_wrapped(lines: list[str]) -> list[str]:
    """Fold a wrapped field value's continuation lines into it; `  · why:` starts a field."""
    out: list[str] = []
    for line in lines:
        s = line.strip()
        field = _FIELD.match(line)
        if field and s.startswith("·") and out:
            out[-1] += " " + s                      # `goal: X` / `  · why: Y` is the one-line form
        elif field:
            out.append(s)
        elif s and out and not re.match(r"^\s+[-*]\s", line) and not out[-1].rstrip().endswith(":"):
            out[-1] += " " + s
        else:
            out.append(line)
    return out


def parse_card(text: str) -> dict:
    """The CARD fields of one task file; an absent field is None or []."""
    card = {"goal": None, "why": None, "out": [], "out_none": False, "done_when": [],
            "checks": set(re.findall(r"^\s*-\s*(C\d+)\b", _section(text, "CHECKS"), re.M))}
    m = re.search(r"^## CARD\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return card
    lines = _join_wrapped(m.group(1).splitlines())
    for i, line in enumerate(lines):
        field = re.match(r"^(goal|why|out|limits|done-when):\s*(.*)$", line.strip())
        if not field:
            continue
        key, value = field.group(1), field.group(2).strip()
        if key == "goal":
            goal, _, why = value.partition(" · why:")
            card["goal"] = goal.strip() or None
            if why.strip():
                card["why"] = why.strip()
        elif key == "why":
            card["why"] = value or None
        elif key in ("out", "limits"):
            if re.match(r"^none\b", value, re.I):
                card["out_none"] = bool(re.match(r"^none\s*[—–:-]+\s*\S", value, re.I))
            else:
                card["out"] = _items(value.replace("·", ";"), lines[i + 1:])
        else:
            card["done_when"] = _items(value, lines[i + 1:])
    return card


# --- plan metrics ---------------------------------------------------------------------------
def _covered(item: str, checks: set) -> bool:
    ids = _CHECK_ID.findall(item)
    return all(i in checks for i in ids) if ids else bool(_THRESHOLD.search(item))


def _coverage(card: dict) -> float | None:
    items = card["done_when"]
    if not items:
        return None
    return sum(_covered(it, card["checks"]) for it in items) / len(items)


def lint(card: dict) -> dict:
    """G1 kind, G2 observable, G3 bounded, G4 single for one parsed CARD."""
    goal = re.sub(r"stdlib[- ]only|standard library only|stdlib", "", card.get("goal") or "",
                  flags=re.I).strip()
    if _VERB_START.match(goal):
        kind = "activity"
    elif _STATE.search(goal):
        kind = "outcome"
    else:
        kind = "deliverable"
    listy = goal.count(",") + len(re.findall(r"\band\b", goal, re.I))
    return {"kind": kind,
            "observable": _coverage(card) == 1.0,
            "bounded": bool(card["out"]) or card["out_none"],
            "single": bool(goal) and listy < 2}


def done_when_coverage(text: str) -> float | None:
    """Share of done-when items whose check ids all exist in CHECKS, or that state a threshold."""
    return _coverage(parse_card(text))


def done_when_answered(text: str) -> float | None:
    """Share of done-when items whose check ids all appear in EVIDENCE."""
    items = parse_card(text)["done_when"]
    evidence = _section(text, "EVIDENCE").replace(PLACEHOLDER, "").strip()
    if not items or not evidence:
        return None
    seen = set(_CHECK_ID.findall(evidence))
    answered = 0
    for item in items:
        ids = _CHECK_ID.findall(item)
        answered += bool(ids) and all(i in seen for i in ids)
    return answered / len(items)


def _words(text: str) -> set[str]:
    words = set()
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if len(w) < 3 or w in _STOP:
            continue
        words.add(w[:-1] if len(w) > 3 and w.endswith("s") else w)
    return words


def out_of_limit_rules(text: str) -> int:
    """RULES lines that name an `out:` item: two of its content words, or its only one."""
    heads = [_words(item.split("→")[0]) for item in parse_card(text)["out"]]
    heads = [h for h in heads if h]
    count = 0
    for line in re.findall(r"^\s*-\s.*$", _section(text, "RULES"), re.M):
        words = _words(re.sub(r"\((from|derived):.*?\)\s*$", "", line))
        count += any(len(h & words) >= min(2, len(h)) for h in heads)
    return count


# --- execution metrics ----------------------------------------------------------------------
def _git(ws: pathlib.Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(ws), *args], capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else ""


def _log(ws: pathlib.Path) -> list[tuple[str, str]]:
    """(sha, subject) oldest first."""
    rows = _git(ws, "log", "--reverse", "--format=%H%x09%s").splitlines()
    return [tuple(r.split("\t", 1)) for r in rows if "\t" in r]


def _slugs(log: list[tuple[str, str]]) -> list[str]:
    seen = []
    for _, subject in log:
        m = re.match(r"^freeze\(([^)]+)\)", subject)
        if m and m.group(1) not in seen:
            seen.append(m.group(1))
    return seen


def _first(log, prefix: str, after: int = -1) -> int | None:
    for i, (_, subject) in enumerate(log):
        if i > after and subject.startswith(prefix):
            return i
    return None


def _task_text(ws: pathlib.Path, sha: str, slug: str) -> str:
    text = _git(ws, "show", f"{sha}:.add/tasks/{slug}.md")
    if text:
        return text
    for f in _git(ws, "show", "--name-only", "--format=", sha).split():
        if f.startswith(".add/tasks/") and f.endswith(".md"):
            return _git(ws, "show", f"{sha}:{f}")
    return ""


def _housekeeping(path: str) -> bool:
    parts = path.split("/")
    return (path.startswith(".add/") or parts[-1] in HOUSEKEEPING or path.endswith(".pyc")
            or any(p in HOUSE_PARTS for p in parts))


def _in_scope(path: str, scope: list[str]) -> bool:
    for s in scope:
        s = s.strip().strip("`'\"")
        if s and (path == s or path.startswith(s.rstrip("/") + "/") or fnmatch.fnmatch(path, s)):
            return True
    return False


def _scope(text: str) -> list[str]:
    m = re.search(r"^scope:\s*\[(.*)\]", text, re.M)
    return [s for s in (m.group(1).split(",") if m else []) if s.strip()]


def task_scope(ws: pathlib.Path) -> list[dict]:
    """Per slug: files changed from its first freeze to its verify (else HEAD), and those outside scope."""
    log = _log(ws)
    rows = []
    for slug in _slugs(log):
        start = _first(log, f"freeze({slug})")
        end = _first(log, f"verify({slug})", start)
        f_sha = log[start][0]
        e_sha = log[end][0] if end is not None else "HEAD"
        scope = _scope(_task_text(ws, f_sha, slug))
        changed = [p for p in _git(ws, "diff", "--name-only", f_sha, e_sha).split()
                   if not _housekeeping(p)]
        outside = [p for p in changed if scope and not _in_scope(p, scope)]
        rows.append({"slug": slug, "changed": len(changed), "outside": outside, "scoped": bool(scope)})
    return rows


def _goal_fields(card: dict) -> tuple:
    return card["goal"], tuple(card["out"]), card["out_none"], tuple(card["done_when"])


def goal_drift(ws: pathlib.Path) -> dict:
    """Per slug: did goal, out or done-when change after the first freeze; how many refreezes."""
    log = _log(ws)
    drift = {}
    for slug in _slugs(log):
        frozen = _task_text(ws, log[_first(log, f"freeze({slug})")][0], slug)
        head = _git(ws, "show", f"HEAD:.add/tasks/{slug}.md") or frozen
        drift[slug] = {
            "changed": _goal_fields(parse_card(frozen)) != _goal_fields(parse_card(head)),
            "refreezes": sum(s.startswith(f"refreeze({slug})") for _, s in log),
        }
    return drift


# --- aggregation ----------------------------------------------------------------------------
def _mean(values) -> float | None:
    vals = [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return round(statistics.mean(vals), 3) if vals else None


def _share(values) -> float | None:
    vals = list(values)
    return round(sum(bool(v) for v in vals) / len(vals), 3) if vals else None


def freeze_shas(ws: pathlib.Path) -> set[str]:
    """The first-freeze commit of every task in a workspace's history."""
    log = _log(pathlib.Path(ws))
    return {log[_first(log, f"freeze({slug})")][0] for slug in _slugs(log)}


def score_workspace(ws: pathlib.Path, skip: frozenset = frozenset()) -> dict:
    """One run: per-task goals and their plan and execution numbers, plus run-level aggregates.

    `skip` holds first-freeze shas already scored in an earlier workload of the same rep: a wm2
    workspace replays wm1's history, and its tasks belong to wm1."""
    ws = pathlib.Path(ws)
    log = _log(ws)
    slugs = [s for s in _slugs(log) if log[_first(log, f"freeze({s})")][0] not in skip]
    scope = {r["slug"]: r for r in task_scope(ws)}
    drift = goal_drift(ws)
    tasks = []
    for slug in slugs:
        frozen = _task_text(ws, log[_first(log, f"freeze({slug})")][0], slug)
        head = _git(ws, "show", f"HEAD:.add/tasks/{slug}.md") or frozen
        card = parse_card(frozen)
        tasks.append({"slug": slug, "goal": card["goal"], **lint(card),
                      "done_when_items": len(card["done_when"]), "out_items": len(card["out"]),
                      "done_when_coverage": _coverage(card),
                      "done_when_answered": done_when_answered(head),
                      "out_of_limit_rules": out_of_limit_rules(frozen),
                      "files_outside_scope": len(scope[slug]["outside"]),
                      "outside": scope[slug]["outside"],
                      "goal_drift": drift[slug]["changed"], "refreezes": drift[slug]["refreezes"]})
    return {
        "tasks": len(tasks),
        "g1_outcome": _share(t["kind"] == "outcome" for t in tasks),
        "g2_observable": _share(t["observable"] for t in tasks),
        "g3_bounded": _share(t["bounded"] for t in tasks),
        "g4_single": _share(t["single"] for t in tasks),
        "done_when_coverage": _mean(t["done_when_coverage"] for t in tasks),
        "done_when_answered": _mean(t["done_when_answered"] for t in tasks),
        "out_of_limit_rules": sum(t["out_of_limit_rules"] for t in tasks),
        "files_outside_scope": sum(t["files_outside_scope"] for t in tasks),
        "goal_drift": sum(t["goal_drift"] for t in tasks),
        "refreezes": sum(t["refreezes"] for t in tasks),
        "per_task": tasks,
    }


def score_root(root: pathlib.Path) -> list[dict]:
    rows = []
    for rec in sorted(pathlib.Path(root).glob("**/record.json")):
        if "workspace" in rec.relative_to(root).parts:
            continue
        ws = rec.parent / "workspace"
        if not (ws / ".git").exists():
            continue
        rows.append({"run": str(rec.parent.relative_to(root)), **score_workspace(ws)})
    return rows


SUMMARY = ("tasks", "g1_outcome", "g2_observable", "g3_bounded", "g4_single", "done_when_coverage",
           "done_when_answered", "out_of_limit_rules", "files_outside_scope", "goal_drift", "refreezes")


def render(results: dict[str, list[dict]]) -> str:
    out = ["# Goal metrics", "",
           "G1–G4 are a keyword heuristic (a trend meter): every goal is printed below for audit.", "",
           "| root | runs | " + " | ".join(SUMMARY) + " |",
           "|---|---|" + "---|" * len(SUMMARY)]
    for root, rows in results.items():
        cells = [str(_mean(r[k] for r in rows)) for k in SUMMARY]
        out.append(f"| {root} | {len(rows)} | " + " | ".join(cells) + " |")
    for root, rows in results.items():
        out += ["", f"## {root}", "", "| run | task | kind | obs | bounded | single | outside | drift | goal |",
                "|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            for t in r["per_task"]:
                goal = (t["goal"] or "").replace("|", "\\|")
                out.append(f"| {r['run']} | {t['slug']} | {t['kind']} | {t['observable']} | {t['bounded']} | "
                           f"{t['single']} | {t['files_outside_scope']} | {t['goal_drift']} | {goal} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", action="append", required=True, help="a runs root (repeatable)")
    ap.add_argument("--out", required=True, help="markdown report path")
    args = ap.parse_args(argv)
    results = {}
    for root in args.runs:
        rows = score_root(pathlib.Path(root))
        if not rows:
            print(f"no scored run under {root}", file=sys.stderr)
            return 2
        results[root] = rows
    pathlib.Path(args.out).write_text(render(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
