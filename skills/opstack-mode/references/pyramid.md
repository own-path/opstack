# Poteto’s inverted pyramid

Spend the most effort where a future caller gets the right behavior automatically.
Use this order for prevention. Continue to run required checks and obtain required reviews.

| Priority | Where the protection lives | Decision |
| --- | --- | --- |
| 1 | Codebase | Can we remove the unsafe path, narrow the API, derive redundant state, or validate once at the owning boundary? Trace callers and external inputs before changing a contract. |
| 2 | Static analysis and automated verification | What can catch a violation without a person remembering? Use the existing type checker or lint rule for source constraints. Use a behavioral test or runtime check for facts that depend on execution. |
| 3 | Prose | What context would a maintainer still lack? Preserve the reason, exception or tradeoff once, near the decision. Skip redundant reminders. |
| 4 | Human review | Which judgment still changes the outcome? Show the alternatives, evidence and unresolved consequence to the appropriate decision maker. |

Choose the smallest effective intervention within scope. A structural fix still needs evidence. A test can be the right first artifact for reproducing a defect. Avoid broad rewrites, extra CI services or new rules for a one-off change. In read-only work, identify the gap and recommend a remedy without editing.

## Worked example

A cancelled export finishes after its replacement starts. A comment asking each worker to check cancellation leaves every caller responsible. Give the job owner a single conditional completion operation keyed by run and attempt. Check ownership and commit the result atomically. Migrate reachable writers and check for bypasses. Replay the old completion after replacement and assert that the new job remains active, then finish the current attempt successfully. If cancellation semantics are disputed, ask who should receive the old result. Keep mandatory approvals intact.

## Make the evidence reusable

- For repeated mechanical changes, try one representative case, then use an existing tool or a small rerunnable transformation. Check its diff and confirm a second pass makes no changes.
- For recurring checks, find the project’s existing verification command. When in scope, extend it with a failing example and a valid control. Record prerequisites, observable output and cleanup where future contributors will find them.
- For a narrow judgment call such as brand tone, a concrete example may be enough. Avoid an unreliable lint rule.
- Report the protection, the evidence and any residual risk in ordinary language. Skip empty categories.

Adapted from [Lauren Tan’s inverted pyramid](https://x.com/poteto/status/2111133080526495985) and [PStack’s engineering principles](https://github.com/cursor/plugins/tree/65f7ce609b20660d4aee5dd5bd748df433459a0c/pstack/skills).
