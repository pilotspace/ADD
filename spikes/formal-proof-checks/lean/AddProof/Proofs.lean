/- BUILD-OWNED. One proof per sealed check; the audit binds each name to its statement. -/
import AddProof.Contract
import AddProof.Impl

namespace AddProof.Proofs
open AddProof

theorem c1 : Contract.C1 Impl.verdict := by
  intro ⟨a, b, c, d, f, g⟩ h
  cases a <;> cases b <;> cases c <;> cases d <;> cases f <;> cases g <;>
    simp_all [Impl.verdict]

theorem c2 : Contract.C2 Impl.verdict := by
  intro e h; simp [Impl.verdict, h]

theorem c3 : Contract.C3 Impl.verdict := by
  intro e h; simp [Impl.verdict, h]

theorem c4 : Contract.C4 Impl.verdict := by
  intro ⟨a, b, c, d, f, g⟩ h
  cases a <;> cases f <;> simp_all [Impl.verdict] <;> split <;> simp

theorem c5 : Contract.C5 Impl.verdict := by
  intro e h1 h2 h3 h4 h5 h6; simp [Impl.verdict, *]

theorem c6 : Contract.C6 Impl.verdict := by
  intro e h1 h2 h3 h4
  rcases h4 with h4 | h4 <;> simp [Impl.verdict, *]

/-- The invariant: while frozen, what the verifier reads equals what was signed. -/
theorem seal_go (tr : List Event) : ∀ (f : Bool) (a b : Option Nat),
    (f = true → a = b) → Impl.sealGo f tr = true →
    tr.foldl (fun acc e => match e with
      | .freeze c | .refreeze c | .silentEdit c => some c
      | .buildEdit => acc) a =
    tr.foldl (fun acc e => match e with
      | .freeze c | .refreeze c => some c
      | _ => acc) b := by
  induction tr with
  | nil => intro f a b hab h; exact hab h
  | cons e r ih =>
    intro f a b hab h
    cases e with
    | freeze c => exact ih true _ _ (fun _ => rfl) h
    | refreeze c => exact ih true _ _ (fun _ => rfl) h
    | silentEdit c =>
      cases f with
      | true => simp [Impl.sealGo] at h
      | false => exact ih false _ _ (fun h => by cases h) h
    | buildEdit => exact ih f a b hab h

theorem c7 : Contract.C7 Impl.sealOk := by
  intro tr h
  exact seal_go tr false none none (fun _ => rfl) h

theorem c8 : Contract.C8 Impl.sealOk := by
  constructor <;> rfl

end AddProof.Proofs
