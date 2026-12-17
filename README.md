# Milestone Verdict — GenLayer Intelligent Contract

**Grant milestones judged by AI validators, on-chain.**

## Problem
Grant programs pay for milestones described in plain language ("publish a
working demo", "release the source code", "write the documentation").
Checking whether the evidence really matches the promise is subjective:
a normal smart contract cannot read a report or a web page, so programs
rely on slow manual review or trust the grantee's word.

## How it works
1. **Grantor** calls `create_milestone(grantee, title, deliverables_json)`
   with 1–5 plain-language deliverables.
2. **Grantee** calls `submit_evidence(id, evidence_url, report)` with a
   public evidence link and a short report.
3. **Anyone** calls `judge(id)`. GenLayer validators independently fetch
   the evidence URL and judge every deliverable **MET / PARTIAL / MISSING**
   with an LLM.
4. Consensus uses the **Equivalence Principle** with a custom validator
   (`gl.vm.run_nondet_unsafe`): each validator re-runs the whole judging
   and accepts the leader only if the verdict matches and the score is
   within 25 points. Consensus is on the decision, never on exact wording.
5. The stored score is deterministic: MET = 100, PARTIAL = 50,
   MISSING = 0. Verdict: ≥80 DELIVERED, ≥40 PARTIAL, else MISSING.

The contract custodies no funds. It is a neutral verdict registry that
grant programs, escrows, or reputation systems can read via
`get_milestone(id)` and `stats()`.

## Why GenLayer
The core question — "does this evidence show the promised work was done?"
— needs natural-language judgment over live web content. That is exactly
what Intelligent Contracts add: native web access + LLM calls inside
non-deterministic blocks, made trustless by validator consensus.
Evidence and reports are wrapped as UNTRUSTED data in the prompt to
resist prompt injection.

## Files
- `contracts/milestone_verdict.py` — Intelligent Contract (pinned runner
  `py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6`)
- `demo/index.html` — offline demo of the judging flow (local simulation)
- `tests/test_logic.py` — offline logic tests (SDK stubbed)
- `SUBMIT.md` — ready-to-paste Portal submission text
- `TESTING.md` — test commands and results

## Run the demo
Open `demo/index.html` in any browser. Edit deliverables/report and press
**Judge milestone**. The demo uses a keyword heuristic to simulate the
validator judgment offline; on GenLayer the judging is done by validator
LLMs fetching the real evidence URL.

## Deploy (GenLayer Studio)
Paste `contracts/milestone_verdict.py` into GenLayer Studio
(studio.genlayer.com), deploy, then call `create_milestone`,
`submit_evidence`, and `judge` in order.

## Sources (checked 17 Dec 2026)
- docs.genlayer.com — Intelligent Contracts introduction, Collection
  Types, Calling LLMs, Equivalence Principle, Code Snippets
- portal.genlayer.foundation/builders/resources — builder resources
- Runner version pinned from a live contract on explorer-studio.genlayer.com
