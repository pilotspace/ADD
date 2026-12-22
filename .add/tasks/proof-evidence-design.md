---
type: Task
title: Design how machine-checked proof (Lean 4, ideas from Rattle) enters ADD
status: done
kind: explore
risks: [method-drift, turn-cost, false-assurance]
scope: [.add/tasks/proof-evidence-design.md, ADD-proof-design.md]
---
## CARD
goal: decide whether and where a Lean proof becomes a kind of evidence in ADD, as a thesis plus an SDLC the owner can accept, cut or reject · why: owner asked 2026-12-22 for a thesis and an SDLC that improve ADD for AI-written code with Lean 4 and Anthropic's Rattle

## QUESTIONS
- Q1 Which Rattle ideas survive without Rattle itself (a research preview, x86-64 Linux only)? → feeds: what ADD borrows
- Q2 What does a proof catch that ADD's sealed checks do not, and what does it still miss? → feeds: the thesis
- Q3 Can the seal, the falsifier and the verdict be held by plain Lean files and `lake build`, with no ADD engine? → feeds: whether `invariants:` survive
- Q4 Which ways can an agent get a green without a proof, and which gate stops each one? → feeds: the gate in Verify
- Q5 How is a proof about a Lean model tied to production code in Python or TypeScript? → feeds: what the verdict may claim
- Q6 What does it cost, and what would show it is not worth it? → feeds: the trigger, the rollout and the kill criteria

## BUDGET
≤ 60 tool calls · ≤ 12 sources · ≤ 1 spike (Lean + Python, outside the repo, thrown away)

## LOG
- read before this seal, to find out what "Rattle" is: anthropics/rattle@3237c149 README, GUIDE, THREAT_MODEL, skills/, examples/zlib; web searches on Rattle, Cedar and spec quality. No experiment was run before the seal.

## FINDINGS
- Q1 Six ideas survive without the tool: read the contract and the trusted base, not the proof; specs may not depend on proofs; print what is trusted; an executable reference as the spec, tested against the real world; heuristics outside the proof behind a small checked interface; break the body on purpose. The tool itself does not: "Not maintained", not security audited, x86-64 Linux only · confidence: high · evidence: anthropics/rattle@3237c149 README.md, rattle/docs/THREAT_MODEL.md, skills/rattle/SKILL.md, skills/rattle/references/large.md, rattle/examples/zlib/README.md
- Q2 A proof closes code-vs-spec for every input and leaves spec-vs-intent open. On 9 seeded Python bugs: example checks 4, Hypothesis property test 8, Lean oracle 9, a 12-line Python reference on the same traces 9 — so the gain came from comparing over traces, not from Lean · confidence: medium (one fixture; bugs and checks by one author) · evidence: spike runs mut.py, fair.py; table in ADD-proof-design.md §3
- Q3 Yes: seal = the same git diff, falsifier = a theorem `¬ Spec bad`, red = `sorryAx` under the main theorem, green = a 27-line Lean file plus `leanchecker`. No ADD engine · confidence: high · evidence: spike `lake build` red on sorryAx → green; ADD-proof-design.md appendix, run as printed (honest → exit 0, sorry → exit 1)
- Q4 Seven shortcuts tried. No single gate stops them all: an audit inside the build can be disarmed, `debug.skipKernelTC` passes both audits and falls only to leanchecker, `@[implemented_by]` passes every proof gate and falls only to the differential run. Weakening the spec five ways: four caught by falsifiers, one escaped because its falsifier was missing · confidence: high for Lean 4.32.0; the list of shortcuts is not complete · evidence: spike cheats.py; ADD-proof-design.md §3
- Q5 By differential runs on random traces; the verdict must state both halves (model proved, code sampled). Same shape as AWS Cedar (4 bugs from proof, 21 from DRT and property tests) and Rattle's zlib reference · confidence: medium (Cedar numbers from a search summary; arxiv.org is blocked here) · evidence: https://arxiv.org/abs/2407.01688; rattle/examples/zlib/README.md "What is Trusted"
- Q6 Spike: 147 Lean lines for 23 of Python, 50 of them for the human; ~4 s clean build; 2.8 GB toolchain unpacked. Whether that buys fewer false PASSes is not measured · confidence: low · what it would take: milestone parts A and C in ADD-proof-design.md §8

## EVIDENCE
freeze: 69fbe8c · head: 69fbe8c (findings and design are committed with this verdict)
seal: git diff 69fbe8c HEAD -- .add/tasks/proof-evidence-design.md → empty
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 202 passed, 2 skipped
budget: within — under 60 tool calls, under 12 sources, one spike, kept outside the repo
residue: security — documents only, no credential or user data; method-drift — the shipped skill is untouched; false-assurance — the design forbids calling code "proved" when only its model is
probes: none — no security surface
lens: build=self with method-steward (simplest baseline) · refute=self cold reread · found: 1 (the baseline removed the claim that Lean itself catches more bugs)
verdict: RISK-ACCEPTED — Q1–Q5 are answered well enough to decide on part A; Q6 rests on one fixture. Owner to accept: the repository owner, by approving or rejecting ADD-proof-design.md §10
