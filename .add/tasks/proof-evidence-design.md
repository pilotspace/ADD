---
type: Task
title: Design how machine-checked proof (Lean 4, ideas from Rattle) enters ADD
status: build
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
