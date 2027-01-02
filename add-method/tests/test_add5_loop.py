"""ADD 5: the six-beat loop with secure SDLC and an evidence ladder (.add/tasks/add-5-loop-skill.md)."""
import re
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
SKILL = PKG / "skill" / "add"


def _flat(name: str = "SKILL.md") -> str:
    return " ".join((SKILL / name).read_text(encoding="utf-8").split())


def _beat(head: str) -> str:
    flat = _flat()
    assert head in flat, f"no {head!r} section"
    return re.split(r" ##+ ", flat.split(head, 1)[1], maxsplit=1)[0]


def test_six_beats_in_order():
    flat = _flat()
    assert "Frame → Direct → Seal → Build → Prove → Ship" in flat
    at = [flat.find(h) for h in ("### 1 · Frame", "### 2 · Direct", "### 3 · Seal", "### 4 · Build",
                                 "### 5 · Prove", "### 6 · Ship")]
    assert all(i >= 0 for i in at) and at == sorted(at), at


def test_frame_picks_a_tier():
    frame = _beat("### 1 · Frame")
    for phrase in ("**T0**", "**T1**", "**T2**", "security", "authorization", "privacy", "money",
                   "data loss", "migration"):
        assert phrase in frame, phrase


def test_direct_writes_threats_as_reject_rules():
    direct = _beat("### 2 · Direct")
    assert "(from: threat:" in direct and "T2" in direct and "R:" in direct
    assert ".add/specs/security.md" in direct
    assert re.search(r"^deps: ", (SKILL / "SKILL.md").read_text(), re.M), "the template has no deps: line"


def test_build_adds_no_unplanned_dependency():
    build = _beat("### 4 · Build")
    assert "deps:" in build and "permission" in build and "secret" in build and "refreeze" in build
    assert "`weakens`" in build and "`gates:`" in build


def test_prove_runs_the_project_gates():
    prove = _beat("### 5 · Prove")
    assert "gates:" in prove
    assert re.search(r"not run[^.]*RISK-ACCEPTED", prove), "a gate that did not run must cap the verdict"
    assert re.search(r"finding[^.]*HARD-STOP", prove)
    assert re.search(r"\*\*T2\*\*[^.]*not run[^.]*HARD-STOP", prove), "an unrun security gate on T2 must stop"


def test_the_verdict_says_what_green_does_not_show():
    prove = _beat("### 5 · Prove")
    assert "`trust:`" in prove and "HARD-STOP outranks RISK-ACCEPTED" in prove


def test_a_refreeze_says_whether_it_weakened():
    assert "`keeps`" in _flat() and "`weakens`" in _flat()


def test_escapes_and_findings_feed_the_next_direct():
    ship = _beat("### 6 · Ship")
    for phrase in ("fixes:", ".add/specs/security.md", "digest", "SBOM", "observes:"):
        assert phrase in ship, phrase


def test_the_bundle_format_documents_the_new_fields():
    fmt = _flat("references/format.md")
    for phrase in ("gates:", "deps:", "trust:", "specs/security.md"):
        assert phrase in fmt, phrase


def test_the_evidence_reference_maps_the_ssdf_practices_without_claiming_compliance():
    ev = _flat("references/evidence.md")
    for phrase in ("PW.1", "PW.4", "PS.2", "RV.1", "not a compliance claim"):
        assert phrase in ev, phrase


def test_the_changelog_says_what_changed():
    log = (PKG / "CHANGELOG.md").read_text(encoding="utf-8").split("## [Unreleased]", 1)[1].split("\n## [", 1)[0]
    for phrase in ("Frame", "seal.sh", "gates:", "Lean"):
        assert phrase in log, phrase


def test_every_tier_two_risk_gets_the_reader_probes_and_rollback_the_audit_asks_for():
    """The refuter: a migration task done as the skill said passed verify and then failed the audit."""
    flat = _flat()
    assert re.search(r"^rollback: ", (SKILL / "SKILL.md").read_text(), re.M), "no rollback: line in the template"
    reader = flat.split("**Second reader", 1)[1].split("### 3 · Seal", 1)[0]
    assert "**T2**" in reader and "fresh subagent" in reader
    refute = flat.split("5. **Refute**", 1)[1].split("6. **Verdict**", 1)[0]
    assert "**T2**" in refute
    assert re.search(r"explore[^.]*by hand", _beat("### 5 · Prove"), re.I)
