/-
SEALED. The vocabulary: a guidance file (CLAUDE.md, AGENTS.md) as a list of lines.
Only a line that starts with a marker is a marker; a line that mentions one is user text.
-/
namespace ManagedBlock

inductive Line where
  | begin (v : Nat)  -- a line starting with `<!-- ADD:BEGIN`; 0 = the current marker, 1 = an old one
  | stop             -- a line starting with `<!-- ADD:END -->`
  | text (n : Nat)   -- any other line; 0 = the current block's body, everything else is the user's
  deriving DecidableEq, Repr

/-- What the installer writes. -/
def block : List Line := [.begin 0, .text 0, .stop]

/-- Lines that can stand between the two markers of one block. -/
def NoMarker (ls : List Line) : Prop := ∀ l ∈ ls, ∃ n, l = .text n

/-- `file` holds a whole block: a begin, no marker in between, a stop. -/
def HasBlock (file : List Line) : Prop :=
  ∃ before v body after, file = before ++ .begin v :: body ++ .stop :: after ∧ NoMarker body

end ManagedBlock
