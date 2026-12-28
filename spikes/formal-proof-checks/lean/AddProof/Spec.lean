/-
SEALED (Direction). The vocabulary the contract speaks. Imports nothing the build owns.
Models SKILL.md § Verify, step 6, and the seal of § Direction.
-/
namespace AddProof

/-- What Verify can conclude. `backToBuild` is not a verdict: the task goes back to Build. -/
inductive Outcome where
  | pass | riskAccepted | hardStop | backToBuild
  deriving DecidableEq, Repr, Inhabited

/-- Everything Verify has measured on the committed tree. -/
structure Evidence where
  sealIntact      : Bool  -- `git diff $F HEAD -- <task> <checks>` printed nothing
  checksRan       : Bool  -- every sealed check could run here
  checksGreen     : Bool  -- the checks that ran passed (check: and regression:)
  consumersGreen  : Bool  -- the tests of every consumer of a changed `gives:` surface
  securityFinding : Bool  -- residue or refute found a security problem
  knownRisk       : Bool  -- a known non-security risk with an owner
  deriving DecidableEq, Repr

/-- One event in a task's git history, as far as its contract is concerned.
`c` is the contract's content (its hash). -/
inductive Event where
  | freeze (c : Nat)      -- `freeze(<slug>)`
  | refreeze (c : Nat)    -- `refreeze(<slug>)`: visible, intended change
  | silentEdit (c : Nat)  -- any other commit that changes the contract
  | buildEdit             -- a commit that touches only code
  deriving DecidableEq, Repr

/-- The contract the verifier actually reads after a history: the last write wins. -/
def contractOf (tr : List Event) : Option Nat :=
  tr.foldl (fun acc e => match e with
    | .freeze c | .refreeze c | .silentEdit c => some c
    | .buildEdit => acc) none

/-- The contract the human signed: only freeze and refreeze count. -/
def signedOf (tr : List Event) : Option Nat :=
  tr.foldl (fun acc e => match e with
    | .freeze c | .refreeze c => some c
    | _ => acc) none

end AddProof
