/- SEALED. What refreshing a guidance file must do, for every file. Imports only Spec. -/
import ManagedBlock.Spec

namespace ManagedBlock.Contract
open ManagedBlock

/-- C1 — the last whole block is replaced, and every line before and after it is kept as it was. -/
def C1 (refresh : List Line → List Line) : Prop :=
  ∀ before v body after, NoMarker body → ¬ HasBlock after →
    refresh (before ++ .begin v :: body ++ .stop :: after) = before ++ block ++ after

/-- C2 — with no whole block (stray or half markers included) nothing is removed: the block is
added at the end. -/
def C2 (refresh : List Line → List Line) : Prop :=
  ∀ file, ¬ HasBlock file → refresh file = file ++ block

/-- C3 — running the installer again changes nothing. -/
def C3 (refresh : List Line → List Line) : Prop :=
  ∀ file, refresh (refresh file) = refresh file

end ManagedBlock.Contract
