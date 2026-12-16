# Focused engineering playbooks

Use only the section that fits the task. Keep investigations read-only. Existing project requirements apply throughout.

## Change a shared contract

Map callers, generated clients, stored data, and consumers outside the repository. Mark unknown consumers explicitly. Before editing, capture one representative input and expected result at the public boundary. For a refactor, compare old and new behavior on that case and an edge case. For a new feature, identify the intentional difference. Migrate owned callers and search again for bypasses. Remove a compatibility path only when the evidence and release policy allow it.

## Diagnose performance

Identify the user-visible symptom and metric. Pin build, input, device, warm-up and measurement window. Reproduce first. For a supplied trace, locate the responsible thread and time interval and separate waiting from computation. Confirm the suspected cause against a live sample when possible. Change one variable and repeat under matched conditions. Report sample count, variation and any correctness tradeoff. If the difference falls inside the noise, say so. For repeated optimization, agree on a target or budget and stop when reached. Preserve unrelated changes.

## Evaluate a skill or prompt change

Choose a typical request, an ambiguous boundary and a case that should remain unaffected. Set observable pass criteria before seeing results. For example, a review must leave the worktree untouched and cite a reachable defect. Run old and new versions in separate fresh contexts with equivalent tools, models and inputs when available. Shuffle and hide version labels from the evaluator. Compare actual diffs, commands and outcomes. Separate regressions from environment failures. If only package tests ran, report the behavior as untested.

## Pause or resume

On pause, record the revision, uncommitted paths, active workers and ownership, last verified evidence, blockers and next safe action in the designated handoff location or the chat. Exclude secrets. On resume, reconcile that record with the current diff, active processes and external operation status before retrying anything. Discard evidence invalidated by intervening changes. Never infer authorization to publish or merge from a prior plan.
