# The managed block, proved

What re-running the installer does to a user's `CLAUDE.md` or `AGENTS.md`, for every file:

- **C1** the last whole block is replaced, and every line before and after it is kept;
- **C2** with no whole block, nothing is removed and the block is added at the end;
- **C3** running it again changes nothing.

The proofs are about the model in `ManagedBlock/Impl.lean`. `Vectors.lean` prints the model's answer
for every file of up to five lines into `add-method/tests/managed_block_vectors.txt`, and
`add-method/tests/test_managed_block.py` replays those on both real installers. CI needs no Lean.

```sh
cd proofs/managed-block && lake build && lake env lean --run Audit.lean          # the proofs
lake env lean --run Vectors.lean > ../../add-method/tests/managed_block_vectors.txt
```

Not shipped in either package. Contract: `.add/tasks/keep-user-text.md`.
