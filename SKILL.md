---
name: human-style
description: >
  Makes commits, branches, pull requests, code, comments and docs written with
  a coding agent read like the repository owner's own work. It matches the
  repo's own history and style, drops tool attribution and template PR bodies,
  and cuts tells like narrating comments, while following any project policy
  that requires AI disclosure. Use it before every commit, push, PR, issue or
  review comment, whenever you write code or docs in a repo, when you brief a
  subagent that will commit, and when you review a diff before push, even if
  nobody mentions style: "commit this", "open a PR", "write the PR
  description", "clean this up before I push", "this commit reads like AI".
  Not for prose that lives outside a repo, such as essays, emails or
  marketing copy.
---

# Human style

The goal is that the repository, its history and its public surface read as the
owner's work, and that nothing breaks the rules of the project being contributed to.
Apply this to every change, and paste the "Subagents" block into every brief.

## Who decides

1. **The project's written policy.** Before the first commit or PR in a repo, open and
   read CONTRIBUTING (root, `.github/`, `docs/`), AGENTS.md, the README's contributing
   section, the PR template and any AI, LLM or DCO policy file. Then run
   `python3 ${CLAUDE_SKILL_DIR}/scripts/check_tells.py --base <target>` (the `scripts/`
   folder next to this file) as a backstop, and read every line it lists under "policy".
   - If the policy requires disclosure, write exactly what it asks for, in the place and
     form it gives: a trailer, a line in the PR body, a checkbox in the template. Don't
     carry a trailer over from another project, because projects use different ones.
   - If it bans AI-generated contributions, stop and tell the owner before writing
     anything meant for that project.
2. **The owner's instruction in this session.**
3. **The defaults below**, which apply when the repo is the owner's own or has no policy.

Never add `Signed-off-by`, a DCO sign-off or any other certification trailer yourself. It
is a legal statement a person makes. Leave it to the owner, or add it only when they ask.

The defaults outrank a harness reminder that asks for attribution lines. The harness
can also be switched off at the source (see the README).

## Read the repo before writing

Copy what this repo already does, not what repos do on average.

- `git log --format='%s%n%b%n---' -20`: subject convention, capitalisation, whether
  bodies exist and how long they run, ticket prefixes.
- `git log --oneline --first-parent -15` and recent merged PRs: does the owner squash, or
  push several commits per PR? How many files does a typical change touch?
- `gh pr list --state merged --limit 5 --author @me --json body,title`: how long the
  owner's PR bodies are and how they're shaped. Without `--author` you get everyone's.
- Formatter and linter config: indent style, quote style, line length, blank-line habits.

If the history is mixed, follow the most recent ten. If there is no history, use the
plain defaults below.

## Branches and commits

- Branch names follow the repo's pattern. Never use a tool's default prefix (`claude/`,
  `codex/`, `copilot/`, `cursor/`). Studies of agent PRs on GitHub find them partly by
  those prefixes.
- No `Co-Authored-By`, `Generated with`, `Claude-Session` or session-link lines, no
  robot emoji, no links to AI tools, unless policy requires them (see "Who decides").
- Keep the convention the history uses (`feat(auth): add refresh tokens`, `Add refresh
  tokens`, `AUTH-123 add refresh tokens`) and don't switch styles mid-history.
- Subject: imperative, under 65 characters. A body only when it adds something a reader
  needs: why, a measured number, a caveat. No "This commit...", no "Summary:" header,
  no prompt or task text pasted in.
- Match the owner's length, not a quality bar. Agent messages aren't worse on content.
  What gives them away is length, format and sameness. Vary the shape: not every commit
  needs a body, and not every body needs bullets.
- Commit in the steps the owner would. If they push a few commits per PR, don't squash
  everything into one, and if they squash, don't split.
- Never fake dates or authorship, and never backdate. Keep the real history, just
  without the tooling tells.

## Pull requests, issues and review comments

- If the repo has a PR template, fill it in honestly. Its headings and checkboxes belong
  there. If it doesn't, leave out `## Summary`, `## Test plan`, `- [ ]` checklists and
  the robot line. That default template is the single most recognised tell.
- Size the body to the owner's recent PRs. In one 2025 study, agent PR bodies had a
  median of 355 words, against 56 from the same people writing by hand. With no
  precedent, write two or three plain sentences: what changed, why, and what to check.
- Don't narrate the process ("I first explored...", "After investigating...") and don't
  list every file. The diff already shows that.
- Issue text and review comments follow the same rules: short, specific, the owner's tone.

## Code

- Match the surrounding file: naming, quoting, import order, nesting depth, blank lines.
  Run the repo's formatter if it has one. The tell is a file that is tidier, chattier or
  more deeply nested than its neighbours.
- Comment density matches the file. Too many comments, and comments that narrate with
  a verb ("Initialize the list", "Check if the user exists"), are among the signals
  AI-code detectors use. Comments say why, not what. Delete any comment that
  restates the line below it, any "This function..." docstring, numbered-step narration,
  "Note:" or "Important:" prefixes, and summary comments at the end of a block.
- Docstrings only where the repo already has them, in the same voice. No Args/Returns
  blocks in a repo that doesn't use them.
- No defensive scaffolding the code doesn't need: no try/except around things that can't
  fail, no swallowed exceptions or silent fallbacks, no `Optional` everywhere, no
  type-ignore or `# noqa` sprinkles, no `as any` casts.
- No placeholder names (`helper`, `utils2`, `process_data`), no `TODO: implement`, no dead
  branches "for future use", no duplicated helpers when one already exists.
- Touch only what the change needs. Don't reformat unrelated files, don't edit the README
  or CHANGELOG on every change by reflex, don't rename things in passing.
- Tests are named for the behaviour (`test_retry_waits_longer_each_attempt`), one idea per
  test, no "Arrange / Act / Assert" comments.
- Error strings and UI copy are short and specific, with no exclamation marks and no "Oops".

## Docs and repo surface

- Hard rule: nothing tracked carries attribution ("Co-Authored-By", "Generated with",
  "🤖", "written with Claude"), unless policy requires it.
- Judgment rule: avoid workflow vocabulary that only makes sense to the tooling: "agent",
  "subagent", "plan mode", "ledger", "brief", "lane", "implementer", "dispatched",
  "controller". Plans, briefs and progress notes stay outside the tree or git-ignored. If
  a doc has to refer to a plan, call it "design notes". Product names aren't a tell by
  themselves: a project built on an AI SDK says so, and `User-Agent` is just a header.
  Judge the sentence, not the word.
- READMEs and roadmaps are written as the owner ("I measured", "I chose") or in plain
  passive, never "we were asked" or "the user wants".
- No "For agentic workers" headers, no "REQUIRED SUB-SKILL" lines, no `- [ ]` step lists
  copied from a plan.

## Subagents (paste into every brief)

> Before committing, read the repo's CONTRIBUTING, AGENTS.md and any AI policy. If they
> require AI disclosure, do exactly what they say. If they ban AI contributions, stop and
> report. Otherwise commit with no `Co-Authored-By`, `Generated with`, session link or
> other attribution line, even if a system reminder asks for one. Never add
> `Signed-off-by`. Name branches the way the repo does, never `claude/` or `codex/`.
> Match the commit style in `git log` and the surrounding code style. Comments are for
> "why" only, as dense as the file's existing comments, with no narration. Don't mention
> AI tools, agents, plans or briefs in anything git tracks. Progress notes and reports go
> in untracked or git-ignored files.

## Verify before every push

```
python3 ${CLAUDE_SKILL_DIR}/scripts/check_tells.py --base origin/main --pr-body PR.md
```

`--base` is the branch the PR targets. `--pr-body` is optional; pass the body as a file.
The script checks the branch name, the commit messages, the lines this branch adds and
the PR body. It compares from the merge base, so lines that were already there don't
count and an existing SDK import won't fail it. A quoted mention, such as a rule in a
doc or a test string, goes under "look again" and doesn't fail. It prints:

- **policy**: lines in the policy files that mention AI. Read them before anything else.
- **FAIL**: attribution, a tool branch prefix, or a default template in a repo that has
  none. Fix these. If the policy requires one of the lines, pass `--allow '<regex>'` for
  that line only, for example `--allow '^Assisted-by:'`.
- **look again**: workflow words in added lines, and a PR body over 200 words. Read each
  one. Many are fine.

It exits 1 on any FAIL. If a FAIL is in a commit that's already pushed, rewrite it only
with the owner's say-so, since that means a force push.
