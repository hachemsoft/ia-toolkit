---
status: accepted
since: 4.27.0
---
# Review agents at the full level only; one pass below it

ADR 0029 gave every change at risk, whatever its level, a dedicated security review: code-reviewer, security-reviewer
and doubter, each in a fresh context, then a merge. "At risk" covers the full level but also many standard changes:
personal data, secrets, authentication, input from outside, an external service, agent configuration. Now the
independent reviewers run at the full level (the change's level, or `/review full`) or when the person asks. Below the
full level, a change at risk is reviewed in the main pass, every pass included, and the report says so: "Security
review: in the main pass, at risk (<trigger>)", then offers in one line to run the independent reviewers. Whatever the
level, a change to agent configuration still goes to contribution-auditor; outside the full level it runs alone, and the
limits say "Security review: dedicated (agent configuration)". The definition of a change at risk, the passes, the
severity scale and the agents installed by default do not change.

**Why**: measured on Claude Code 2.1.351 with its default model, five runs per case, the same kit with and without the
review agents, on three changes at risk with a planted defect and one change without risk:

| Case | Defect found, with / without agents | Median tokens, with / without | Median duration |
| --- | --- | --- | --- |
| a phone number logged | 5/5 / 5/5 | 511,480 / 264,916 | 86 s / 30 s |
| an md5 hash compared with `==` | 5/5 / 5/5 | 543,945 / 185,835 | 86 s / 27 s |
| a test removed among 15 files | 5/5 / 5/5 | 795,254 / 278,694 | 100 s / 33 s |
| a docstring, no risk | main pass 5/5 / 5/5 | 224,140 / 221,623 | 18 s / 18 s |

Tokens are read from the session logs (main agent and sub-agents, cache included). The extra Important findings of the
runs with agents were also found without them, rated Minor. The full level keeps the reviewers because it is where a
failure costs most and is hardest to undo.

**Consequences**: about half the tokens and a third of the time on a standard change at risk; the same defects can come
out one severity lower; the Position line reads "not assessed (doubter not run: not full)" for such a review.

**Not measured**: a weaker model, a subtle defect, other CLIs; contribution-auditor on agent configuration (kept for
that reason). Undone by a release that restores the 1.7.0 text of the code-review skill; the comparison can be run
again on a weaker model to decide.

**Considered**: no change (the review stays the kit's largest cost); a setting to turn the reviewers on or off (one more
option, and a default still to choose).
