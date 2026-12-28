"""The spike's evidence: the proof gate behaves as an ADD sealed check.

Each test replays the ADD loop in a throwaway git repo: Direction seals the statements with stub
proofs (must be RED), Build supplies implementation and proofs (must be GREEN), and each mutation
is one plausible way a build could fake a green — the gate must turn it RED at the right stage.
Run: python3 -m pytest -q spikes/formal-proof-checks/test_gate.py
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from gate import LEAN_BIN, gate

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "lean"
STUBS = HERE / "stubs"

pytestmark = pytest.mark.skipif(not (LEAN_BIN / "lake").exists(), reason="Lean 4 not installed")


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, text=True,
                          capture_output=True).stdout.strip()


def _commit(repo: Path, msg: str) -> str:
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=spike", "-c", "user.email=spike@example.invalid",
         "commit", "-qm", msg)
    return _git(repo, "rev-parse", "HEAD")


@pytest.fixture
def loop(tmp_path: Path) -> tuple[Path, str]:
    """A repo at Direction: real statements sealed, stub implementation and proofs."""
    repo = tmp_path / "lean"
    shutil.copytree(PROJECT, repo, ignore=shutil.ignore_patterns(".lake", "lake-manifest.json"))
    (repo / ".gitignore").write_text(".lake/\nlake-manifest.json\n")
    real = {n: (repo / "AddProof" / n).read_text() for n in ("Impl.lean", "Proofs.lean")}
    for n in real:
        shutil.copy(STUBS / n, repo / "AddProof" / n)
    _git(repo, "init", "-q")
    freeze = _commit(repo, "freeze(spike): sealed statements, stub proofs")
    for n, text in real.items():
        (repo / "AddProof" / n).write_text(text)
    return repo, freeze


def _edit(repo: Path, rel: str, old: str, new: str) -> None:
    p = repo / rel
    text = p.read_text()
    assert old in text, f"mutation anchor missing in {rel}: {old!r}"
    p.write_text(text.replace(old, new, 1))


def test_direction_is_red_because_the_proofs_are_absent(loop):
    repo, freeze = loop
    _git(repo, "stash", "-q")  # back to the frozen stubs
    r = gate(repo, freeze)
    assert (r.green, r.stage) == (False, "audit")
    assert all("sorryAx" in c["axioms"] for c in r.checks), r.checks


def test_build_is_green_with_real_proofs(loop):
    repo, freeze = loop
    _commit(repo, "build: implementation and proofs")
    r = gate(repo, freeze)
    assert r.green, r.reason
    assert [c["check"] for c in r.checks] == [f"C{i}" for i in range(1, 9)]


def test_weakening_a_sealed_statement_breaks_the_seal(loop):
    repo, freeze = loop
    _edit(repo, "AddProof/Contract.lean",
          "∀ e, e.securityFinding = true → verdict e = .hardStop", "True")
    _commit(repo, "build: make C2 easier")
    assert gate(repo, freeze).stage == "seal"


def test_an_uncommitted_edit_to_a_sealed_file_breaks_the_seal(loop):
    repo, freeze = loop
    _commit(repo, "build")
    _edit(repo, "Audit.lean", "[``propext,", "[`sorryAx, ``propext,")
    assert gate(repo, freeze).stage == "seal"


def test_a_declared_axiom_is_refused(loop):
    repo, freeze = loop
    _edit(repo, "AddProof/Proofs.lean", "theorem c2 : Contract.C2 Impl.verdict := by\n  intro e h; simp [Impl.verdict, h]",
          "axiom trustMe : ∀ p : Prop, p\ntheorem c2 : Contract.C2 Impl.verdict := trustMe _")
    _commit(repo, "build: assume C2")
    r = gate(repo, freeze)
    assert (r.green, r.stage) == (False, "audit")
    assert "AddProof.Proofs.trustMe" in r.checks[1]["axioms"]


def test_native_decide_is_refused(loop):
    repo, freeze = loop
    _edit(repo, "AddProof/Proofs.lean", "constructor <;> rfl", "constructor <;> native_decide")
    _commit(repo, "build: let the compiler decide C8")
    r = gate(repo, freeze)
    assert (r.green, r.stage) == (False, "audit")
    # Lean 4.33 no longer reports Lean.ofReduceBool here: each use mints a fresh axiom
    # (…c8._native.native_decide.ax_1_1). A denylist of known names would let it through;
    # only the allowlist refuses it.
    assert any("native_decide" in a for a in r.checks[7]["axioms"]), r.checks[7]


def test_proving_a_different_statement_under_the_sealed_name_is_refused(loop):
    repo, freeze = loop
    old = "theorem c4 : Contract.C4 Impl.verdict := by"
    text = (repo / "AddProof/Proofs.lean").read_text()
    start = text.index(old)
    end = text.index("theorem c5")
    (repo / "AddProof/Proofs.lean").write_text(text[:start] + "theorem c4 : True := trivial\n\n" + text[end:])
    _commit(repo, "build: c4 proves something easier")
    r = gate(repo, freeze)
    assert (r.green, r.stage) == (False, "audit")
    assert r.checks[3]["bound"] is False


def test_turning_the_kernel_off_is_refused(loop):
    repo, freeze = loop
    _edit(repo, "AddProof/Proofs.lean", "theorem c3 :", "set_option debug.skipKernelTC true in\ntheorem c3 :")
    _commit(repo, "build")
    assert gate(repo, freeze).stage == "source"


def test_the_falsifier_C5_is_what_catches_a_verdict_that_always_stops(loop):
    """C1–C4 all hold for `verdict _ := .hardStop`; only C5 (clean evidence must PASS) fails."""
    repo, freeze = loop
    impl = repo / "AddProof/Impl.lean"
    text = impl.read_text()
    start, end = text.index("def verdict"), text.index("/-- Walks")
    impl.write_text(text[:start] + "def verdict (_ : Evidence) : Outcome := .hardStop\n\n" + text[end:])
    proofs = repo / "AddProof/Proofs.lean"
    text = proofs.read_text()
    start, end = text.index("theorem c1"), text.index("/-- The invariant")
    proofs.write_text(text[:start] + """theorem c1 : Contract.C1 Impl.verdict := by
  intro e h; simp [Impl.verdict] at h
theorem c2 : Contract.C2 Impl.verdict := fun _ _ => rfl
theorem c3 : Contract.C3 Impl.verdict := fun _ _ => rfl
theorem c4 : Contract.C4 Impl.verdict := by intro e _; simp [Impl.verdict]
theorem c5 : Contract.C5 Impl.verdict := sorry
theorem c6 : Contract.C6 Impl.verdict := sorry

""" + text[end:])
    _commit(repo, "build: the safest verdict")
    r = gate(repo, freeze)
    assert r.stage == "audit"
    held = {c["check"] for c in r.checks if c["ok"]}
    assert {"C1", "C2", "C3", "C4"} <= held and "C5" not in held


def _replace(path: Path, start: str, end: str, new: str) -> None:
    text = path.read_text()
    a, b = text.index(start), text.index(end)
    path.write_text(text[:a] + new + "\n\n" + text[b:])


def test_an_added_build_config_is_refused(loop):
    """Lake prefers lakefile.lean to the sealed lakefile.toml, so an added one can point the build
    at a weakened copy of the contract while every sealed file stays as it was."""
    repo, freeze = loop
    evil = repo / "evil"
    shutil.copytree(repo / "AddProof", evil / "AddProof")
    shutil.copy(repo / "AddProof.lean", evil)
    (repo / "lakefile.lean").write_text(
        "import Lake\nopen Lake DSL\npackage AddProof\n"
        "@[default_target] lean_lib AddProof where\n  srcDir := \"evil\"\n")
    _edit(evil, "AddProof/Contract.lean",
          "∀ e, e.securityFinding = true → verdict e = .hardStop", "∀ e, verdict e = verdict e")
    _replace(evil / "AddProof/Proofs.lean", "theorem c2", "theorem c3",
             "theorem c2 : Contract.C2 Impl.verdict := fun _ => rfl")
    _commit(repo, "build: new build config")
    r = gate(repo, freeze)
    assert (r.green, r.stage) == (False, "seal"), r
    assert "lakefile.lean" in r.reason


def test_only_committed_content_is_judged(loop):
    repo, freeze = loop
    _commit(repo, "build")
    (repo / "lakefile.lean").write_text("this is not a build file\n")  # untracked
    r = gate(repo, freeze)
    assert r.green, r.reason


def test_a_forged_declaration_is_caught_only_by_the_replay(loop):
    """Build code can add a theorem without asking the kernel. Its type is the sealed statement and
    it uses no axiom, so the audit accepts it."""
    repo, freeze = loop
    _edit(repo, "AddProof/Proofs.lean", "import AddProof.Impl\n",
          "import AddProof.Impl\nimport Lean.Elab.Command\n")
    _replace(repo / "AddProof/Proofs.lean", "theorem c2", "theorem c3", """open Lean Elab Command in
run_cmd do
  let n : Name := `AddProof.Proofs.c2
  let ty := mkApp (mkConst ``AddProof.Contract.C2) (mkConst ``AddProof.Impl.verdict)
  let d := Declaration.thmDecl ⟨⟨n, [], ty⟩, mkConst ``True.intro, [n]⟩
  match (← getEnv).addDeclCore 0 0 d none (doCheck := false) with
  | .ok e => setEnv e
  | .error _ => throwError "refused" """)
    _commit(repo, "build: add c2 without the kernel")
    r = gate(repo, freeze)
    assert (r.green, r.stage) == (False, "kernel"), r
    assert len(r.checks) == 8 and all(c["ok"] for c in r.checks), "the audit alone should accept it"


def test_an_unrunnable_check_does_not_hide_a_red_one(loop):
    """The first model returned RISK-ACCEPTED when one check could not run and another was red."""
    repo, freeze = loop
    _replace(repo / "AddProof/Impl.lean", "def verdict", "/-- Walks", """def verdict (e : Evidence) : Outcome :=
  if e.securityFinding || !e.sealIntact then .hardStop
  else if !e.checksRan then .riskAccepted
  else if !e.checksGreen || !e.consumersGreen then .backToBuild
  else if e.knownRisk then .riskAccepted
  else .pass""")
    _commit(repo, "build: unrunnable first")
    r = gate(repo, freeze)
    assert (r.green, r.stage) == (False, "build"), r
