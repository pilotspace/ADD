/- BUILD-OWNED. The model of `_write_pointer` / `writePointer`. -/
import ManagedBlock.Spec

namespace ManagedBlock.Impl
open ManagedBlock

/-- After a begin: what follows its stop, if no other marker comes first. -/
def afterStop : List Line → Option (List Line)
  | [] => none
  | .text _ :: r => afterStop r
  | .stop :: r => some r
  | .begin _ :: _ => none

/-- The lines before and after the last whole block. -/
def split : List Line → Option (List Line × List Line)
  | [] => none
  | l :: r => match split r with
    | some (before, after) => some (l :: before, after)
    | none => match l with
      | .begin _ => (afterStop r).map ([], ·)
      | _ => none

def refresh (file : List Line) : List Line :=
  match split file with
  | some (before, after) => before ++ block ++ after
  | none => file ++ block

end ManagedBlock.Impl
