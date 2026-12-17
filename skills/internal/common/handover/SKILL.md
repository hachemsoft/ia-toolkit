---
name: handover
description: "Compact the current conversation into a handoff document for another agent to pick up. Use when the user types /handoff or explicitly asks for this step; do not activate on your own for unrelated requests."
argument-hint: "What will the next session be used for?"
metadata:
  aikit-default: "false"
  aikit-version: "1.1.1"
  aikit-origin: "upstream"
  aikit-license: "skills/LICENSE-UPSTREAM-MIT"
  aikit-summary: "Compact the conversation into a handover document for another agent or another session."
  aikit-category: "tool"
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save it where the command or the repo says; otherwise in the temporary directory of the user's OS (`$TMPDIR`, else `/tmp`; `%TEMP%` on Windows) - not the current workspace.

Include a "suggested skills" section in the document, naming which skills the next agent should call the Skill tool for.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.
