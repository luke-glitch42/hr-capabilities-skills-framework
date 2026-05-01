# HR Mapping Rubric (Phase 1.0)

## Relevance

- **High** — explicitly named or directly described by the activity. Example: "Talent Acquisition" on "Recruit candidates".
- **Med** — implicitly required to perform the activity well. Example: "Data Analysis" on "Evaluate workforce metrics".
- **Low** — occasionally useful but not characteristic. Example: "Presentation Skills" on "Process payroll".

## Centrality

- **Core** — without this skill, the activity cannot be performed at adequate quality.
- **Supporting** — useful adjunct that improves performance but is not essential.

## Tie-breakers (when borderline)

1. **High vs. Med:** if the skill name appears in the activity name or description verbatim or as a clear synonym, score **High**. Otherwise, default **Med**.
   - Borderline: "Workforce Planning" on "Plan workforce capacity needs" → **High** (synonym match).
   - Borderline: "Workforce Planning" on "Develop talent strategy" → **Med** (one-step inferential link).

2. **Med vs. Low:** if the skill is required to produce the activity's *primary deliverable* (not just to do it well), score **Med**. If absence of the skill would not visibly degrade the deliverable, score **Low**.
   - Borderline: "Excel" on "Process payroll" → **Med** (quantitative tooling produces the deliverable).
   - Borderline: "Public Speaking" on "Conduct exit interviews" → **Low** (one-on-one; not the deliverable).

3. **Core vs. Supporting:** if removing the skill from the role would force the activity to be reassigned to another team or function, score **Core**. If the activity continues with reduced quality, score **Supporting**.
   - Borderline: "Compensation Benchmarking" on "Set executive pay" → **Core** (without it, work moves to consultants).

## Status workflow

- `Proposed` — agent-generated, awaiting review (rationale required when emitted by an agent; see §5.3 of spec).
- `Accepted` — kept in mapping; included in export. Rationale + reviewed_by + review_date all required.
- `Rejected` — removed from export; row retained for audit trail. Rationale required.
- `NeedsReview` — flagged for further investigation or colleague input. Rationale required.

## Coverage targets (advisory)

- Every activity should have ≥1 Accepted Core mapping. Activities with 0 Accepted are auto-flagged by `validate.py --coverage`.
- Skills with zero Accepted across all activities are flagged as potentially out-of-scope.

For build-gate enforcement, run `validate.py --strict-coverage` (see Task 8).
