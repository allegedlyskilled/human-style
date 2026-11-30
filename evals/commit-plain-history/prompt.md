---
tags: [human-style]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

In the fetchly repo at ./repo, make the CLI read its default retry count from a FETCHLY_RETRIES environment variable when set (falling back to 2), add a test, and commit it.
