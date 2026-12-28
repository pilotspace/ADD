/-
SEALED (Direction). The gate's only witness. It imports nothing but Lean, so build-owned code
cannot change how this file parses; it loads the compiled environment at run time and, for each
sealed check, proves two facts: the proof's type IS the sealed statement applied to the sealed
implementation name, and the proof uses no axiom outside the allowlist (no sorryAx, none of the
axioms native_decide mints, no axiom the build declared).
Prints one JSON line per check.
-/
import Lean
open Lean

/-- (check id, proof name, contract statement, implementation it is applied to) -/
def obligations : List (String × Name × Name × Name) := [
  ("C1", `AddProof.Proofs.c1, `AddProof.Contract.C1, `AddProof.Impl.verdict),
  ("C2", `AddProof.Proofs.c2, `AddProof.Contract.C2, `AddProof.Impl.verdict),
  ("C3", `AddProof.Proofs.c3, `AddProof.Contract.C3, `AddProof.Impl.verdict),
  ("C4", `AddProof.Proofs.c4, `AddProof.Contract.C4, `AddProof.Impl.verdict),
  ("C5", `AddProof.Proofs.c5, `AddProof.Contract.C5, `AddProof.Impl.verdict),
  ("C6", `AddProof.Proofs.c6, `AddProof.Contract.C6, `AddProof.Impl.verdict),
  ("C7", `AddProof.Proofs.c7, `AddProof.Contract.C7, `AddProof.Impl.sealOk),
  ("C8", `AddProof.Proofs.c8, `AddProof.Contract.C8, `AddProof.Impl.sealOk)]

def allowedAxioms : List Name := [``propext, ``Classical.choice, ``Quot.sound]

def jsonStr (s : String) : String := (Json.str s).compress

/-- Every axiom reachable from `c`, by walking the kernel declarations themselves. Lean's own
`collectAxioms` first reads a precomputed table stored in each `.olean`, which the build wrote;
the gate must not take the build's word for it. -/
partial def axiomsOf (env : Environment) (c : Name) : StateM (NameSet × NameSet) Unit := do
  let (seen, _) ← get
  if seen.contains c then return
  modify fun (s, a) => (s.insert c, a)
  let walk (e : Expr) : StateM (NameSet × NameSet) Unit :=
    e.getUsedConstants.forM (axiomsOf env)
  match env.find? c with
  | some (.axiomInfo v)  => modify (fun (s, a) => (s, a.insert c)) *> walk v.type
  | some (.defnInfo v)   => walk v.type *> walk v.value
  | some (.thmInfo v)    => walk v.type *> walk v.value
  | some (.opaqueInfo v) => walk v.type *> walk v.value
  | some (.ctorInfo v)   => walk v.type
  | some (.recInfo v)    => walk v.type
  | some (.inductInfo v) => walk v.type *> v.ctors.forM (axiomsOf env)
  | some (.quotInfo _)   => pure ()
  | none                 => modify (fun (s, a) => (s, a.insert (`MISSING ++ c)))

unsafe def main : IO UInt32 := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let env ← importModules #[{ module := `AddProof }] {} (loadExts := false)
  let mut bad : UInt32 := 0
  for (cid, proof, stmt, impl) in obligations do
    match env.find? proof with
    | none =>
      IO.println s!"\{\"check\":{jsonStr cid},\"ok\":false,\"why\":\"missing proof {proof}\"}"
      bad := 1
    | some ci =>
      let expected := mkApp (mkConst stmt) (mkConst impl)
      let bound := ci.type == expected && ci matches .thmInfo _
      let (_, (_, axSet)) := (axiomsOf env proof).run ({}, {})
      let axs := axSet.toList
      let foreign := axs.filter (fun a => !allowedAxioms.contains a)
      let ok := bound && foreign.isEmpty
      if !ok then bad := 1
      let axJson := ", ".intercalate (axs.map (fun a => jsonStr a.toString))
      let why := if !bound then "proof is not a theorem of the sealed statement"
        else if foreign.isEmpty then "" else "axioms outside the allowlist"
      IO.println s!"\{\"check\":{jsonStr cid},\"ok\":{ok},\"bound\":{bound},\"axioms\":[{axJson}],\"why\":{jsonStr why}}"
  return bad
