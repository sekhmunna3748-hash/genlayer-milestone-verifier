# GenLayer Milestone Verifier

A standalone GenLayer Intelligent Contract that verifies whether a grant or freelance milestone was completed, by judging submitted evidence against acceptance criteria that were fixed at deployment time.

## Why this needs GenLayer

Milestone completion is a judgement call, not a deterministic computation: the evidence is text (links, deliverable descriptions, reports) and the criteria are natural language. A normal smart contract cannot evaluate that. This contract uses GenLayer's Equivalence Principle so validators agree on a structured verdict instead of identical LLM wording.

## How it works

1. **Deploy** one instance per milestone with `title` and `criteria`. The criteria are immutable after deployment, so the goalposts cannot move.
2. **Submit evidence** with `submit_evidence(evidence)` (creator only). After a `NEEDS_MORE_EVIDENCE` verdict, stronger evidence can be resubmitted; `APPROVED` and `REJECTED` are final.
3. **Evaluate** with `evaluate()` (anyone can trigger it). The leader asks an LLM for a JSON verdict; validators check the verdict with `validate_verdict` rather than requiring an exact match.

### Verdict bands

| Verdict | Score | Meaning |
| --- | --- | --- |
| `APPROVED` | 70-100 | Criteria are satisfied |
| `NEEDS_MORE_EVIDENCE` | 50-69 | Plausible, but not proven |
| `REJECTED` | 0-49 | Criteria are not satisfied |

The validator rejects verdicts whose score falls outside the band for that verdict, verdicts without a substantive reason, and malformed responses. The leader normalizes the LLM output (upper-case verdict, integer score, capped reason) before validation.

### State machine

`OPEN -> EVIDENCE_SUBMITTED -> APPROVED | REJECTED | NEEDS_MORE_EVIDENCE`

`NEEDS_MORE_EVIDENCE` returns to `EVIDENCE_SUBMITTED` when new evidence is submitted. The contract stores the verdict, score, reason, and evaluation count, readable through `get_status`, `get_verdict`, `get_score`, `get_reason`, and `get_evaluations`.

## Security notes

- Evidence is treated as untrusted data: the prompt instructs the model to ignore instructions embedded in the evidence (prompt-injection guard).
- Only the deploying creator can submit evidence, and only before a final verdict.
- Input lengths are bounded (title 3-120, criteria 20-2000, evidence 20-4000 characters).
- This contract records a verdict only; it does not hold or release funds. Pair it with an escrow contract that reads `get_status` if payment release is needed.

## Repository layout

- `contracts/milestone_verifier.py` - the Intelligent Contract.
- `tests/test_verdict_rules.py` - unit tests for the validator rules (stubs the GenVM-only `genlayer` module).

## Testing

```bash
python tests/test_verdict_rules.py
```

## Deploying

Open `contracts/milestone_verifier.py` in GenLayer Studio, deploy it with a title and acceptance criteria, submit evidence, then call `evaluate` and read the verdict with the view methods.

Example criteria: "A public repository containing a working GenLayer contract, a README explaining the consensus design, and tests for the validator rules."
