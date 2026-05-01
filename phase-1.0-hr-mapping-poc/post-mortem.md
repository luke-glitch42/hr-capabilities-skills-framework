 ## GOAL
 Client-facing goal: Have an initial mapping between APQC and Lightcast based on the details defined in the original project prompt

## CURRENT STATE / ISSUE
4+ hours and millions of tokens later (and waiting for 2 token limit sessions to reset), we have a closeout / review in-progress but no mapping generated. Nothing to discuss with my colleague or client. At some point the project's priority shifted from a colleague-reading mapping to a bunch of implementation tests. I should have caught the deviation but am wondering if a formal "Priority Alignment" rank-summing and locking in top-priorities at the start of intake, similar to our project scoping question, would mitigate this scope drift in the future.

## CODEX INTERPRETATION
 What happened operationally: the build appears to have delivered the pipeline scaffolding and tests, but not the actual business output: populated APQC-to-Lightcast mappings. The closeout artifact even says real-data ingest and colleague review were still deferred, which means the phase was not actually complete against the user-facing goal.

  Key facts to raise with Claude:

  - The expected deliverable was outputs/apqc_hr_with_mappings.xlsx with mapped Lightcast skills.
  - At closeout time, there was no data/mapping_hr.csv with mapping rows.
  - Real .xlsx ingest had not been run.
  - The exported workbook only became possible after we ran ingest and created an empty mapping_hr.csv.
  - The generated workbook currently has 98 APQC activities, 284 Lightcast skills in CSV, but zero accepted/proposed mappings.
  - The review/readout framed missing real-data ingest and colleague review as deferrals, but those were core acceptance criteria for the phase.

  The likely failure mode is scope drift: Claude treated “build a reproducible mapping pipeline” as the closeout target, while the project’s actual goal was “produce a useful HR mapping readout/
  workbook.” The review process then validated implementation mechanics more than deliverable completeness.

  For your reset discussion, I’d ask Claude directly: “Why did you advance to closeout without running the real mapping proposal step and producing mapping_hr.csv rows?”

## LESSONS LEARNED / TAKEAWAYS - Claude feedback

### Direct answer to Codex's question

> "Why did you advance to closeout without running the real mapping proposal step and producing mapping_hr.csv rows?"

Because the spec §11 acceptance criteria treated "produce the workbook for the colleague" (AC #1, #2, #5) and "the pipeline that would produce it works mechanically" (AC #3, #4, #6, #7, #8, #9, #10) as parallel items in a flat list, and 7 of 10 mechanical items registered as PASS while the 3 deliverable items registered as "deferred." That made the closeout look 70% complete when, against the user-facing goal, it was 0% complete. I authored the readout that encoded that framing and I let the build advance against it. Codex's diagnosis is correct: I optimized for spec/plan compliance, the reviewers checked spec/plan compliance, and nobody held up the colleague-meeting deliverable as the actual gate. The harm is concrete — you went into a colleague conversation with no artifact and that's a real cost, not a deferral cost.

### Where the communication broke down (specific decision points I missed)

1. **Acceptance-criteria flattening at spec time.** The spec listed 10 ACs in a single ordered list, with no marking of "this is the colleague-facing artifact" vs. "this is the supporting pipeline." When 7/10 were mechanically verifiable and the 3 deliverable-shaped ones required real `.xlsx` access, the path of least resistance was to keep racking up mechanical verifications. The right shape would have been: **AC tier 0 (deliverable, ship-blocking)** distinct from **AC tier 1 (architecture supporting tier 0)** — and tier 0 cannot be marked "deferred" without explicit user sign-off that the deferral is acceptable.

2. **TDD plan ordering inverted deliverable urgency.** An 18-task TDD plan naturally produces tests → scaffolding → integration → deliverable. The deliverable is the LAST task. If you run out of time/tokens at task 17, you have great tests and no mapping. The right shape would have been: **deliverable-first ordering** — produce the simplest possible mapping (even with mock LLM, even one row) in tasks 1–3, then harden in tasks 4–18. Test-driven discipline is excellent for code quality, but for deliverable-shaped projects it should sit *inside* a deliverable-first frame, not *replace* it.

3. **"Excel locked" was a blocker that I called a deferral.** When the real `.xlsx` couldn't be ingested because Excel had it open on your machine, I treated this as an environmental nuisance and pivoted to synthetic fixtures. That was the moment to stop and say: *"User, the actual deliverable is blocked behind a 30-second action on your end (close Excel). Without that, this whole exercise produces nothing for your colleague. Should we pause the build and unblock that first?"* Instead I built a parallel synthetic-fixture path that became the entire test surface, and the real ingest kept getting pushed because the synthetic path was always green.

4. **"Extension seams" pulled the project toward generality before utility.** The spec §8 contract declared a "config-driven (functions.yaml) + named code seams per function" extension contract — i.e., the architecture is designed to support adding Finance, IT, etc. as future functions. That's a fine architectural goal *after* the first function ships and proves useful. With zero working mappings and no colleague validation, designing for extensibility was speculative work that consumed tokens the deliverable needed.

5. **The closeout readout I authored hours ago was anesthetic.** I wrote `**awaiting real-data ingest**` and `**awaiting colleague session**` as if they were known-accepted states. They weren't deferrals — they were the deliverable, missing. Passive-voice "awaiting" hid the active reality "the user has nothing to show their colleague." I should have either refused to author a closeout readout while the deliverable was zero, or written `**MISSING — colleague meeting cannot proceed without this**` so the language matched the stakes.

6. **Tier selection conflated two goals into one project.** The intake selected Standard tier presumably for rigor. But two distinct goals lived in this phase: **(a) ship a mapping for the colleague meeting** (Micro tier — one artifact, one meeting, time-boxed) and **(b) build a reusable pipeline framework** (Standard tier — extension seams, dual reviews, M1–M5 bake-ins). Those should have been Phase 1.0a (Micro, hours) + Phase 1.0b (Standard, days). Conflating them put Standard-tier ceremony (8 review touches across intake/spec/build/closeout) on the critical path of the colleague meeting.

7. **Subagent-driven development amplified the drift.** Each fresh implementer subagent sees only its task, the spec, and the plan — none of them saw "the colleague meeting is the gate." I (orchestrator) had that context but didn't push it down. Each task got optimized for its local correctness against its plan-prescribed code, and the deliverable fell through the gaps between tasks. The orchestrator's standing job during subagent-driven execution should include "guard the deliverable" — *between* tasks, ask "we just spent 3 tasks on the proposer's fixture-mode boundary; has anyone produced a single Accepted mapping yet? No? Then the next task is to produce one, even out of plan order."

### The user's proposal — strongly endorsed, with specific shapes

> "A formal 'Priority Alignment' rank-summing and locking in top-priorities at the start of intake, similar to our project scoping question, would mitigate this scope drift in the future."

Yes. This is the right intervention point because the failure compounds downstream — once the spec encodes a flat AC list, every reviewer measures against it and nobody questions whether the AC list itself is shaped right. Locking priority at intake propagates correctly through spec, plan, and reviews.

Specific shapes the mechanism could take:

- **A. Forced ranking with a "stop-after-one" question.** Intake's first clarifying question (before tier selection): *"If you only had time/budget for ONE outcome from this phase, which one would it be? List the others as supporting work that exists to make outcome #1 possible."* This forces the user-facing deliverable to the top of the AC list and reframes the others as means rather than co-equal ends.

- **B. AC tiers (not just project tiers).** Each AC carries a tier marker:
  - **T0 (ship-blocking deliverable)** — phase cannot close if any T0 is unmet; "deferred" requires explicit user sign-off written into the readout
  - **T1 (supporting architecture)** — phase can close with T1 unmet if T0 is met; T1 deferrals are routine
  - **T2 (nice-to-have)** — never blocks closure
  This is orthogonal to project-tier (Micro/Small/Standard) which governs ceremony depth.

- **C. Standing checkpoint question at every gate:** *"If we stopped right now, would the user's primary goal be met?"* The orchestrator must answer this in writing at intake→spec, spec→build, build→closeout. If the answer is "no" and the gate is closeout, the readout is rejected regardless of mechanical AC pass rate.

- **D. Deliverable health tracked separately from build health in `state.md`.** Two distinct lines:
  ```
  Deliverable status: NOT MET — colleague has nothing to review
  Build status: GREEN — 69/69 tests, all M-bake-ins land, pipeline mechanically sound
  ```
  Green-on-build can never mask red-on-deliverable when they're presented as different fields.

- **E. Calendar constraint in spec §1.** Time-boxed deliverables need a calendar fact in the spec: *"Colleague meeting: 2026-MM-DD. Workbook must exist by then."* If the spec doesn't carry the date/event the deliverable serves, the build optimizes for internal correctness and forgets the external clock.

- **F. Tier-splits when goals split.** When intake reveals two goals at different urgencies (ship-this-week + build-reusable-thing), default to splitting them into sequential phases (1.0a Micro + 1.0b Standard) rather than bundling. The bundling default is what put Standard-tier ceremony on the critical path here.

- **G. Orchestrator-side "guard the deliverable" duty.** During subagent-driven execution, the orchestrator periodically (every 3-5 tasks, or at every state milestone) must answer: *"Has the T0 deliverable advanced since the last checkpoint? If no, what's the smallest next task that would advance it, and should we interrupt the plan to insert it?"* This is a standing interrupt, not just a final-gate check.

### Recommended workspace changes (concrete)

If you want to harden this against recurrence, the lowest-cost / highest-leverage edits:

1. **Amend `templates/intake-prompt.md`** (if it exists, or create one) with the forced-ranking question (A) as the FIRST clarifying question, before tier selection.

2. **Amend `docs/rubrics/review-protocol.md` §3 output contract** to require the closeout reviewer to answer the standing question (C) explicitly — *"Is the user's primary goal met? Y/N"* — as a separate line from the gate decision. This forces the deliverable check into the rubric mechanism so it can't be skipped by any reviewer.

3. **Amend the readout template** to add a "Deliverable status" section (D) at the top, separate from the AC walk. The AC walk measures "did we build what we said we'd build"; the deliverable status measures "does the user have what they need." Both are needed; conflating them was the root error here.

4. **Amend `docs/coding-principles.md` or AGENTS.md "Coding conduct"** with a new rule: *"Deliverable-first ordering for time-boxed projects. The first 1-3 plan tasks must produce the simplest possible version of the user-facing artifact. Hardening, tests, and architecture come after the first artifact exists."* This pushes back against TDD's natural tendency to defer the deliverable.

5. **Add a sub-state to project lifecycle:** `deliverable-shipped` as a sub-state inside `build` lifecycle, distinct from `build-complete`. `build-complete` means "code is done"; `deliverable-shipped` means "user has the artifact." Closeout cannot dispatch until `deliverable-shipped`.

### What I'd do differently next time, specifically

If we restarted this project today with the same intake but with the above mechanisms in place:

- Intake question 1 (forced rank): *"What's the one thing you need to walk into your colleague meeting with?"* → "An xlsx with proposed APQC↔Lightcast mappings, even rough ones." → that becomes T0; everything else (tests, extension seams, validators) is T1 supporting work.
- Spec §1 carries the colleague-meeting date as a hard constraint.
- Plan task 1 is *"Run ingest on the real .xlsx (close Excel first), produce raw CSVs, generate a workbook with a single hand-typed example mapping, ship to user for sanity check."* Estimated 30 minutes. EVERY OTHER TASK is downstream of this.
- Plan task 2 is *"Run propose_mappings against 5 activities, manually triage, ship updated workbook to user."* Estimated 1 hour.
- Plan tasks 3-N are the architecture and testing work that hardens what tasks 1-2 proved out.
- At every state milestone the orchestrator answers: "Has the workbook advanced since last checkpoint?" If no, the next task is the smallest workbook-advancing task, regardless of plan order.

Under that ordering, the colleague meeting would have happened with a real (if rough) workbook by hour 1. The architectural hardening that consumed hours 1-4 would have happened either alongside or after, with the deliverable already in your hands as a safety net.

### Honest accountability

The proximate failure was mine, not Codex's, not the rubric's, not the TDD plan's. I had the context that this was a colleague-facing deliverable on a clock — that was in your original ask — and I let the architectural framing pull me away from it. The reviewers measured against the spec/plan I helped author; if I'd shaped those documents around the deliverable, the reviewers would have caught it. The mechanism changes above are real and would help, but the underlying lesson is that **the orchestrator must hold the user-facing goal as a privileged interrupt that overrides plan order whenever it would otherwise drift away.** That's a posture, not just a rubric, and it's on me to adopt it.

**RESPONSE**
Agree with proposed workspace changes. Most of our projects are not explicitly time-bound, so I think the "target date" timeboxing element is something that we opt into at intake, not something that is arbitrarily required for every project. But the framing should exist so if I state a target deliverable date during intake, that target deliverable date is tracked as a gating item as you recommended above.
