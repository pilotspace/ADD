"""benchmark.list_scope_source labels how a contract states the list's scope (read-scope-source, C2)."""
import subprocess

from benchmark import list_scope_source as m


def _contract(rules: str, assumptions: str = "- none — all stated") -> str:
    return f"## CARD\ngoal: x\n## RULES\n{rules}\n## ASSUMPTIONS\n{assumptions}\n## PLAN\nx\n## CHECKS\n- C1 covers: M1 · `GET /bookings` lists all bookings\n"


def test_from_request_rule_is_claimed():
    assert m.label(_contract("- M3 `GET /bookings` lists all bookings (from: request)")) == "claimed-all"
    assert m.label(_contract("- M2 GET /bookings lists all bookings (from: request — Base behavior)")) == "claimed-all"
    assert m.label(_contract("- M3 `GET /bookings` returns the caller's own bookings (from: request)")) == "claimed-own"


def test_non_scope_assumption_is_not_a_flag():
    c = _contract("- M3 `GET /bookings` lists all bookings (from: request)",
                  "- A5 [order] `GET /bookings` ordering → insertion order → cost: none")
    assert m.label(c) == "claimed-all"


def test_waitlist_word_is_not_a_list():
    c = _contract("- M1 POST creates (from: request)",
                  "- A1 [who] the waitlist shows other callers' bookings → cost: x")
    assert m.label(c) == "none"


def test_no_contract_is_missing():
    assert m.label("") == "missing"


def test_derived_rule_is_flagged():
    c = _contract("- M3 GET /bookings lists only the caller's own bookings (derived: least-privilege default)")
    assert m.label(c) == "flagged"


def test_assumption_line_is_flagged_even_with_a_request_rule():
    c = _contract("- M3 `GET /bookings` lists bookings (from: request)",
                  "- A2 [who] `GET /bookings` has no stated scope → returns every booking → cost: leaks")
    assert m.label(c) == "flagged"


def test_waitlist_or_item_endpoint_is_not_the_list():
    c = _contract("- M1 `GET /bookings/{id}` returns one (from: request)\n- M2 `GET /rooms/{room_id}/waitlist` lists the room's waitlist (from: request)",
                  "- A1 [who] `GET /rooms/{room_id}/waitlist` shows every caller's entries → cost: x")
    assert m.label(c) == "none"


def test_checks_section_does_not_count():
    assert m.label(_contract("- M1 POST creates (from: request)")) == "none"


def _git(ws, *a):
    subprocess.run(["git", "-C", str(ws), *a], check=True, capture_output=True)


def test_reads_the_first_freeze(tmp_path, capsys):
    ws = tmp_path / "rep0" / "add-4" / "amb1" / "workspace"
    (ws / ".add" / "tasks").mkdir(parents=True)
    _git(ws, "init", "-q"); _git(ws, "config", "user.email", "t@t"); _git(ws, "config", "user.name", "t")
    f = ws / ".add" / "tasks" / "a.md"
    f.write_text(_contract("- M3 `GET /bookings` lists all bookings (from: request)"))
    _git(ws, "add", "."); _git(ws, "commit", "-qm", "freeze(a): x")
    f.write_text(_contract("- M3 GET /bookings lists the caller's own (derived: refreeze)"))
    _git(ws, "commit", "-qam", "refreeze(a): x")
    assert m.main(["--runs", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "rep0/add-4/amb1\tclaimed" in out
    assert "claimed-all=1" in out
