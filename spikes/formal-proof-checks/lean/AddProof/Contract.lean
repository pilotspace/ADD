/-
SEALED (Direction). The rules, as propositions over the implementation, which is a parameter.
This file imports only Spec: build-owned code can neither define syntax that changes how these
statements parse nor be unfolded by them. Each `C<n>` is one sealed check.
-/
import AddProof.Spec

namespace AddProof.Contract
open AddProof

/-- C1 — PASS is sound: PASS only on intact seal, all checks ran and green, consumers green,
no security finding, no known risk. -/
def C1 (verdict : Evidence → Outcome) : Prop :=
  ∀ e, verdict e = .pass →
    e.sealIntact = true ∧ e.checksRan = true ∧ e.checksGreen = true ∧
    e.consumersGreen = true ∧ e.securityFinding = false ∧ e.knownRisk = false

/-- C2 — a security finding is a HARD-STOP, whatever else holds. -/
def C2 (verdict : Evidence → Outcome) : Prop :=
  ∀ e, e.securityFinding = true → verdict e = .hardStop

/-- C3 — a broken seal is a green nobody can trust: HARD-STOP. (derived: SKILL.md lists the seal
only as a PASS precondition) -/
def C3 (verdict : Evidence → Outcome) : Prop :=
  ∀ e, e.sealIntact = false → verdict e = .hardStop

/-- C4 — a check that cannot run is not green: at best RISK-ACCEPTED, never PASS. -/
def C4 (verdict : Evidence → Outcome) : Prop :=
  ∀ e, e.checksRan = false → verdict e ≠ .pass

/-- C5 — the falsifier of C1–C4: a verdict that always says HARD-STOP satisfies all four.
Clean evidence must PASS. -/
def C5 (verdict : Evidence → Outcome) : Prop :=
  ∀ e, e.sealIntact = true → e.checksRan = true → e.checksGreen = true →
    e.consumersGreen = true → e.securityFinding = false → e.knownRisk = false →
    verdict e = .pass

/-- C6 — a red check or a broken consumer is never closed as a verdict: it goes back to Build,
unless a security finding or broken seal stops it first, and also when another check cannot run. (derived: SKILL.md says only that a
broken consumer "blocks PASS") -/
def C6 (verdict : Evidence → Outcome) : Prop :=
  ∀ e, e.sealIntact = true → e.securityFinding = false →
    (e.checksGreen = false ∨ e.consumersGreen = false) → verdict e = .backToBuild

/-- C7 — the seal check is sound: whenever it accepts a history, the contract the verifier reads
is the contract the human signed. -/
def C7 (sealOk : List Event → Bool) : Prop :=
  ∀ tr, sealOk tr = true → contractOf tr = signedOf tr

/-- C8 — the falsifier of C7 (a seal check that rejects everything is sound): an honest history
with build edits and a visible refreeze is accepted, and verify needs a freeze. -/
def C8 (sealOk : List Event → Bool) : Prop :=
  sealOk [.freeze 1, .buildEdit, .refreeze 2, .buildEdit] = true ∧
  sealOk [.buildEdit] = false

end AddProof.Contract
