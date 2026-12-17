---
name: explain
description: "Explain or analyse a code area, a data flow or a question about the project, with evidence; or re-pitch the last answer simply"
category: tool
skills: [analysis]
order: 130
---

Answer in the user's language. If the input names a code area, module, model or data flow, go up one layer of abstraction and give a map: the relevant modules or models, their callers and dependencies, in the vocabulary of GLOSSARY.md. If the input is a question about the project (why, how, is it true that), activate the analysis skill (if it is not installed here, follow these steps directly: frame, explore, verify each claim, report verdict, evidence and unknowns). If the input is empty or says the last answer was unclear, re-pitch the last message: a little context first, then short sentences with one idea each, as in ASD-STE100 Simplified Technical English but in the user's language, with the terms of GLOSSARY.md (GLOSSARY-MAP.md points to the right one when the repo has several).

Input: {{args}}

Read-only: use the file-reading and search tools; for a question, a command only if it changes nothing and costs nothing (git log, a test listing), named in the answer; never builds, deployments or queries.

When the explanation is worth keeping, offer to save it as a reference sheet under docs/learn/<topic-slug>/reference/.
