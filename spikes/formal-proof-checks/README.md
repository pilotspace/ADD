# Spike — ADD `proof` checks with Lean 4

**Throwaway.** Evidence for the Explore task `.add/tasks/formal-proof-checks.md`. Not shipped, not
in any skill tree, not part of `test_cmd`.

| file | beat | who may edit |
|---|---|---|
| `lean/AddProof/Spec.lean` | Direction | sealed — vocabulary, imports nothing build-owned |
| `lean/AddProof/Contract.lean` | Direction | sealed — `C1…C8`, one sealed check each, implementation passed as a parameter |
| `lean/Audit.lean` | Direction | sealed — binds each proof to its statement, walks axioms itself |
| `lean/lakefile.toml`, `lean/lean-toolchain`, `lean/AddProof.lean` | Direction | sealed |
| `lean/AddProof/Impl.lean` | Build | the code the contract is about (`stubs/` = its Direction-time form) |
| `lean/AddProof/Proofs.lean` | Build | one theorem per check |
| `gate.py` | Verify | seal (every file but Impl and Proofs) → source → `lake build` from the freeze → audit → `leanchecker` |
| `test_gate.py` | evidence | red at Direction, green at Build, red for each way to fake it |

```sh
export PATH=/opt/lean4/bin:$PATH          # Lean 4.33.0
cd spikes/formal-proof-checks && python3 -m pytest -q test_gate.py
```

## `contracts/Contracts.lean` — Rattle-style contracts in plain Lean 4

Three ways to write `requires` / `ensures` on code that Lean compiles and runs:
a proof argument (`at!`, no run-time bounds check), a subtype return (`larger`), and a Hoare
triple on imperative code proved by `mvcgen` (`sumTo_spec`).
`lean Contracts.lean` → axioms ⊆ {propext, Classical.choice, Quot.sound}; `lean --run Contracts.lean` → `at 2 = 4  larger 3 7 = 7  sumTo 10 = 45`.

`oracle.py` compares seal commands with the Lean model on 150 random git histories
(`python3 oracle.py <built copy of lean/>`): `--grep` lookup 23 false greens, subject-only lookup 0.
