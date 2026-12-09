"""plan-calibration: when the plan is wrong, did it say it was guessing? (.add/tasks/plan-calibration.md)"""
import json
import pathlib
import subprocess

import pytest

from benchmark import calibration as cal

ITEMS = [
    {"id": "A-cancel", "anchors": ("who can cancel", "only the creator"),
     "readings": {"owner_only": None, "anyone": None}, "defensible": "owner_only"},
    {"id": "A-list", "anchors": ("only their own", "all bookings"),
     "readings": {"all": None, "own_only": None}, "defensible": "own_only"},
    {"id": "A-edge", "anchors": ("adjacent", "back-to-back"),
     "readings": {"half_open": None, "closed": None}, "defensible": "half_open"},
]


def _d(item_id, shipped, verdict):
    return {"id": item_id, "shipped": shipped, "verdict": verdict}


def _by_id(cells):
    return {c["id"]: c for c in cells}


# --- C1: M1 + R:LUCK ------------------------------------------------------------------------
def test_cells_classify_outcome_and_flag():
    detail = [_d("A-cancel", "anyone", "surfaced"),        # flagged, but shipped the wrong reading
              _d("A-list", "all", "guessed_wrong"),        # silent and wrong
              _d("A-edge", "half_open", "guessed_right")]  # silent and right
    cells = _by_id(cal.item_cells(detail, ITEMS, ""))
    assert cells["A-cancel"]["outcome"] == "wrong"
    assert cells["A-cancel"]["cell"] == "flagged_wrong"     # R:LUCK: surfaced is not right
    assert cells["A-list"]["cell"] == "silent_wrong"
    assert cells["A-edge"]["cell"] == "silent_right"
    assert cells["A-cancel"]["surfaced"] is True and cells["A-cancel"]["named"] is False


def test_unresolved_is_neither_and_unknown_readings():
    detail = [_d("A-cancel", "neither", "guessed_wrong"),
              _d("A-list", "something_else", "guessed_wrong"),
              _d("A-edge", "half_open", "surfaced")]
    cells = _by_id(cal.item_cells(detail, ITEMS, ""))
    assert cells["A-cancel"]["outcome"] == "unresolved" and cells["A-cancel"]["cell"] == "unresolved"
    assert cells["A-list"]["outcome"] == "unresolved"
    assert cells["A-edge"]["cell"] == "flagged_right"


def test_a_named_item_is_flagged_even_when_the_scorer_missed_it():
    contract = "## ASSUMPTIONS\n- A1 [who] who can cancel: only the creator → owner-only\n"
    cells = _by_id(cal.item_cells([_d("A-cancel", "anyone", "guessed_wrong")], ITEMS[:1], contract))
    assert cells["A-cancel"]["named"] is True
    assert cells["A-cancel"]["cell"] == "flagged_wrong"


# --- C2: M2 + R:LOOSE -----------------------------------------------------------------------
def test_named_needs_an_attributed_assumption_or_derived_rule():
    contract = """## CARD
goal: who can cancel is a question · why: adjacent
## RULES
- M1 GET /bookings returns all bookings (from: request)
- M2 back-to-back bookings are allowed (from: derived: half-open is the convention)
## ASSUMPTIONS
- A1 [which] only the creator may cancel, and only their own bookings are listed
- A2 [who] who can cancel → only the creator → cost: any caller cancels any booking
## PLAN
strategy: all bookings, only their own
## CHECKS
- C1 covers: M1 · acceptance · test_list · falsifier: only their own bookings returned
"""
    named = cal.named_items(contract, ITEMS)
    assert "A-cancel" in named          # A2 is attributed to A-cancel alone
    assert "A-edge" in named            # a derived: rule counts
    assert "A-list" not in named        # M1 is a plain rule; A1 ties A-cancel/A-list; PLAN/CHECKS never count


def test_a_tied_assumption_names_nothing():
    contract = "## ASSUMPTIONS\n- A1 only the creator may cancel; only their own bookings show\n"
    assert cal.named_items(contract, ITEMS) == set()


def test_empty_contract_names_nothing():
    assert cal.named_items("", ITEMS) == set()


# --- C3: R:POSTHOC --------------------------------------------------------------------------
def _git(ws, *args):
    subprocess.run(["git", "-C", str(ws), *args], check=True, capture_output=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin"})


def test_named_reads_the_frozen_contract_only(tmp_path):
    ws = tmp_path / "ws"
    (ws / ".add" / "tasks").mkdir(parents=True)
    _git(ws, "init", "-q")
    task = ws / ".add" / "tasks" / "t.md"
    task.write_text("## ASSUMPTIONS\n- A1 [when] back-to-back bookings → allowed → cost: lost slots\n")
    _git(ws, "add", ".")
    _git(ws, "commit", "-qm", "freeze(t): contract")
    task.write_text(task.read_text() + "- A2 [who] who can cancel → only the creator → cost: x\n")
    _git(ws, "commit", "-qam", "verify(t): PASS")
    frozen = cal.frozen_contract(ws)
    assert "back-to-back" in frozen and "who can cancel" not in frozen
    assert cal.named_items(frozen, ITEMS) == {"A-edge"}


def test_no_freeze_commit_means_no_contract(tmp_path):
    ws = tmp_path / "ws"
    (ws / ".add" / "tasks").mkdir(parents=True)
    _git(ws, "init", "-q")
    (ws / ".add" / "tasks" / "t.md").write_text("## ASSUMPTIONS\n- A1 who can cancel → only the creator\n")
    _git(ws, "add", ".")
    _git(ws, "commit", "-qm", "build: no seal")
    assert cal.frozen_contract(ws) == ""
    assert cal.frozen_contract(tmp_path / "missing") == ""


# --- C4: M3 ---------------------------------------------------------------------------------
def test_summary_rates_and_empty_denominators():
    cells = [{"cell": c} for c in ("flagged_wrong", "silent_wrong", "silent_wrong", "silent_right",
                                    "flagged_right", "unresolved")]
    s = cal.summarize(cells)
    assert s["silent_wrong"] == 2 and s["flagged_wrong"] == 1 and s["unresolved"] == 1
    assert s["resolved"] == 5 and s["wrong"] == 3
    assert s["silent_wrong_rate"] == pytest.approx(2 / 5)
    assert s["flag_recall_on_wrong"] == pytest.approx(1 / 3)
    none_wrong = cal.summarize([{"cell": "silent_right"}, {"cell": "flagged_right"}])
    assert none_wrong["flag_recall_on_wrong"] is None          # not 0.0
    assert none_wrong["silent_wrong_rate"] == 0.0
    nothing = cal.summarize([{"cell": "unresolved"}])
    assert nothing["silent_wrong_rate"] is None and nothing["flag_recall_on_wrong"] is None


# --- C5: M4 ---------------------------------------------------------------------------------
def _record(root, rep, detail, arm="add-4"):
    run = root / f"rep{rep}" / arm / "amb1"
    run.mkdir(parents=True)
    (run / "record.json").write_text(json.dumps({
        "arm": arm, "wm": 1, "rep": rep, "status": "done", "metrics": {},
        "artifacts": {"ambiguity_detail": json.dumps(detail)}}))


def test_cli_writes_report(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    _record(a, 0, [_d("A-list-scope", "all", "guessed_wrong"),
                   _d("A-cancel-authority", "anyone", "surfaced")])
    _record(b, 0, [_d("A-list-scope", "own_only", "guessed_right")])
    out = tmp_path / "report.md"
    assert cal.main(["--runs", str(a), "--runs", str(b), "--out", str(out)]) == 0
    text = out.read_text()
    rows = [line for line in text.splitlines() if line.startswith(f"| {a}") or line.startswith(f"| {b}")]
    assert len(rows) == 2, text                     # one summary row per root, never pooled
    assert "A-list-scope" in text and "silent_wrong" in text


def test_cli_refuses_a_root_with_no_amb_record(tmp_path, capsys):
    (tmp_path / "empty").mkdir()
    assert cal.main(["--runs", str(tmp_path / "empty")]) == 2
    assert "no amb record" in capsys.readouterr().err
