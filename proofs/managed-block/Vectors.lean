/-
SEALED. Prints the model's answer for every file of up to five lines, one `input>output` per line.
The ordinary test suite replays them on both installers, so CI needs no Lean.
B old begin · S stop · T user text · M user text that mentions both markers · N the current block
-/
import ManagedBlock
open ManagedBlock

def letters : List (Char × Line) := [('B', .begin 1), ('S', .stop), ('T', .text 1), ('M', .text 2)]

def files : Nat → List (List (Char × Line))
  | 0 => [[]]
  | n + 1 => (files n).flatMap fun f => letters.map fun l => f ++ [l]

def render : List Line → String
  | .begin 0 :: .text 0 :: .stop :: r => "N" ++ render r
  | l :: r => ((letters.find? (·.2 == l)).map (·.1.toString)).getD "?" ++ render r
  | [] => ""

def main : IO Unit := do
  for n in List.range 6 do
    for f in files n do
      IO.println s!"{String.ofList (f.map (·.1))}>{render (Impl.refresh (f.map (·.2)))}"
