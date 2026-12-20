import Std.Tactic.Do
open Std.Do

/-! Rattle-style contracts in Lean 4. The human reviews only what is marked CONTRACT. -/

-- 1 · `requires` as a proof argument (Rattle's `Vec::at`): no run-time bounds check.
--     CONTRACT: the caller must prove `i < xs.size`.
def at! (xs : Array Nat) (i : Nat) (h : i < xs.size) : Nat := xs[i]

-- 2 · `ensures` as the return type (a subtype): the result carries its own proof.
--     CONTRACT: the result is ≥ both inputs and is one of them.
def larger (x y : Nat) : { r : Nat // x ≤ r ∧ y ≤ r ∧ (r = x ∨ r = y) } :=
  if h : x ≤ y then ⟨y, h, Nat.le_refl y, Or.inr rfl⟩
  else ⟨x, Nat.le_refl x, by omega, Or.inl rfl⟩

-- 3 · imperative code + Hoare triple, proved by `mvcgen` (requires ⦃P⦄ · ensures ⦃Q⦄).
def sumTo (n : Nat) : Id Nat := do
  let mut acc := 0
  let mut i := 0
  for _ in [0:n] do
    acc := acc + i
    i := i + 1
  return acc

-- CONTRACT: twice the sum of 0..n-1, plus n, is n² (i.e. n·(n-1)/2, stated without truncated subtraction).
theorem sumTo_spec (n : Nat) : ⦃⌜True⌝⦄ sumTo n ⦃⇓r => ⌜2 * r + n = n * n⌝⦄ := by
  mvcgen [sumTo]
  case inv1 => exact ⇓⟨xs, acc, i⟩ => ⌜i = xs.prefix.length ∧ 2 * acc + i = i * i⌝
  all_goals simp_all
  all_goals grind

def main : IO Unit := do
  let xs := #[3, 1, 4]
  IO.println s!"at 2 = {at! xs 2 (by decide)}  larger 3 7 = {(larger 3 7).val}  sumTo 10 = {Id.run (sumTo 10)}"

#print axioms larger
#print axioms sumTo_spec
