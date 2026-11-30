# human-style

A Claude Code skill that keeps commits, branches, pull requests, code comments and docs written with a coding agent in the repository owner's own style. It copies the repo's commit and PR history, drops tool attribution and template PR bodies, and cuts tells like narrating comments. Where a project's written policy requires AI disclosure, it follows the policy.

## Install

```
git clone git@github.com:allegedlyskilled/human-style.git ~/.claude/skills/human-style
```

The skill is picked up on the next session.

Claude Code adds attribution lines itself, so turn them off at the source as well. Merge this into `~/.claude/settings.json`:

```json
{
  "attribution": {
    "commit": "",
    "pr": "",
    "sessionUrl": false
  }
}
```

Make a test commit and a test PR afterwards to check that no attribution line appears.

## Pre-push check

```
python3 ~/.claude/skills/human-style/scripts/check_tells.py --base origin/main --pr-body PR.md
```

It lists policy lines that mention AI, then hard failures (attribution, tool branch prefixes such as `claude/` or `codex/`, a default PR template in a repo that has none), then things worth a second look. It exits 1 on any failure. Use `--allow '<regex>'` to keep a line the project's policy requires. It needs only Python 3 and git. The tests are in `scripts/test_check_tells.py`.

## Projects with an AI policy

Disclosure rules differ from project to project: some want an `Assisted-by:` trailer, some a line in the PR body, some forbid `Co-Authored-By`, and a few refuse AI-generated code altogether. The skill reads CONTRIBUTING, AGENTS.md, any AI policy file and the PR template before the first commit, and their rules come before its own defaults. It never adds `Signed-off-by` for the agent.

## Evals

`evals/` holds test cases in the `claude plugin eval` layout. They cover commit style against two kinds of history, a PR body, and a repo whose policy requires a disclosure trailer. `evals/trigger-queries.json` has 20 prompts, 10 that should load the skill and 10 near misses that shouldn't.

## License

GPL-3.0, see LICENSE.
