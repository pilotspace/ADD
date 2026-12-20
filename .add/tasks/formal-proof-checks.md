---
type: Task
title: can a machine-checked proof (Lean 4, or Rattle + AnTT) be an ADD sealed check — define it, prove it on a spike, say where it lands
status: build
kind: explore
risks: [method-drift, false-green]
scope: [.add/tasks/formal-proof-checks.md, spikes/formal-proof-checks/]
gives: []
---
## CARD
goal: decide whether ADD gains a `proof` check kind (a sealed theorem the build must prove), backed by Lean 4 today and Rattle + AnTT later, and what exactly "proof green" must mean before a verdict may trust it
why: a test samples behavior; a proof covers every input of its statement. ADD's seal already forbids weakening a check — a theorem statement is the strongest check there is, if its green cannot be faked (`sorry`, a new axiom, a silently edited statement)

## QUESTIONS
- Q1 Does a Lean 4 theorem behave as an ADD sealed check: red when the proof is absent, green when proven, and is a weakened statement caught by the seal diff? → feeds: whether to add the check kind at all
- Q2 What makes a proof green untrustworthy (sorry, admit, extra axioms, `native_decide`, statement drift, unsealed imports) and which mechanical gate rejects each? → feeds: the Verify step for proof checks
- Q3 Can ADD's own lifecycle rules (seal, verdict, refreeze, status) be stated and proven in Lean 4, and does stating them expose a gap in SKILL.md? → feeds: whether to formalize the method itself
- Q4 Does Rattle + AnTT map onto Direction → Build → Verify (requires/ensures, proof obligations, trusted base), and can it run here? → feeds: adopt now, spike later, or wait
- Q5 Where does the enhancement land without breaking PROJECT.md invariants (no engine code, SKILL.md + four references, ≤ 200 lines, three identical trees)? → feeds: the follow-up Task's scope
- Q6 Lean 4 vs Rattle + AnTT: which backs which kind of project? → feeds: the recommendation to the owner

## BUDGET
≤ 60 tool calls · ≤ 8 sources · 1 spike (`spikes/formal-proof-checks/`, throwaway, labelled as such — never shipped, not in any skill tree)

## FINDINGS
<written at verify>

## EVIDENCE
<written at verify>
