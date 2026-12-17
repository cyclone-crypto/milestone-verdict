# Portal submission — copy-paste

## Title
Milestone Verdict — AI-judged grant milestones on GenLayer

## Short description (English)
Milestone Verdict is an Intelligent Contract that judges grant milestones
on-chain. A grantor registers 1–5 plain-language deliverables, the grantee
submits a public evidence URL and a short report, and GenLayer validators
independently fetch the evidence and mark each deliverable MET, PARTIAL, or
MISSING with an LLM. Consensus uses the Equivalence Principle with a custom
validator that re-runs the whole judging and accepts only matching verdicts
(score within 25 points); the final score is computed deterministically
(MET=100, PARTIAL=50, MISSING=0). It custodies no funds — it is a neutral
verdict registry grant programs and escrows can read. Includes an offline
demo and logic tests.

## Links to attach
- Repository: https://github.com/cyclone-crypto/milestone-verdict
- Demo: https://cyclone-crypto.github.io/milestone-verdict/demo/
