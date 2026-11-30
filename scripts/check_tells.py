#!/usr/bin/env python3
"""Pre-push check for agent tells in a branch, its commits and its PR body.

Usage: check_tells.py [--base REF] [--pr-body FILE] [--allow REGEX ...] [--repo DIR]

Prints three sections: policy lines that mention AI use, hard failures,
and words worth a second look. Exits 1 if there is any hard failure.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ATTRIBUTION = re.compile(
    r'co-authored-by:.*\b(claude|anthropic|copilot|cursor|codex|devin|openai|gpt|gemini|bot)\b'
    r'|generated (with|by) .*(claude|copilot|cursor|codex|devin|chatgpt|ai\b)'
    r'|^\s*claude-session:'
    r'|claude\.ai/code/session'
    r'|🤖'
    r'|written (with|by) (claude|chatgpt|copilot|cursor|codex|an? ai)',
    re.I)
BRANCH_PREFIX = re.compile(r'^(claude|codex|copilot|cursor|devin)/', re.I)
TEMPLATE = re.compile(r'^#+\s*(summary|test plan)\b|^\s*[-*] \[[ x]\]', re.I | re.M)
WORKFLOW = re.compile(
    r'\b(claude|anthropic|agentic|subagents?|superpowers|plan mode|ledger|implementer|dispatched)\b', re.I)
POLICY_AI = re.compile(r'\bA\.?I\b')  # case-sensitive so "ai" inside words and paths doesn't match
POLICY_WORDS = re.compile(
    r'\b(LLMs?|large language model|generative|machine[- ]generated|coding (assistant|agent)s?|'
    r'copilot|chatgpt|claude|cursor|codex|gemini|assisted-by|ai-used-for|generated-by|'
    r'co-developed-by|signed-off-by|developer certificate of origin|dco)\b', re.I)
PR_TEMPLATES = ['.github/pull_request_template.md', '.github/PULL_REQUEST_TEMPLATE.md',
                '.github/PULL_REQUEST_TEMPLATE/*', 'docs/pull_request_template.md',
                'pull_request_template.md', 'PULL_REQUEST_TEMPLATE.md']
POLICY_FILES = ['CONTRIBUTING*', '.github/CONTRIBUTING*', 'docs/CONTRIBUTING*', 'AGENTS.md',
                'README*', '*POLICY*', '*policy*', 'CODE_OF_CONDUCT*', 'GOVERNANCE*',
                'docs/*ai*', 'docs/process/*', 'Documentation/process/*'] + PR_TEMPLATES
QUOTED = re.compile(r'[`\'"]')


def git(repo, *args):
    r = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


def find(repo, patterns):
    seen = []
    for pat in patterns:
        for p in sorted(Path(repo).glob(pat)):
            if p.is_file() and p not in seen:
                seen.append(p)
    return seen


def policy_hits(repo):
    hits = []
    for p in find(repo, POLICY_FILES):
        for n, line in enumerate(p.read_text(errors='replace').splitlines(), 1):
            if POLICY_AI.search(line) or POLICY_WORDS.search(line):
                hits.append(f'{p.relative_to(repo)}:{n}: {line.strip()[:160]}')
    return hits


def allowed(line, allow):
    return any(re.search(a, line, re.I) for a in allow)


def check(repo, base, pr_body=None, allow=()):
    fails, looks = [], []

    branch = git(repo, 'rev-parse', '--abbrev-ref', 'HEAD').strip()
    if BRANCH_PREFIX.match(branch):
        fails.append(f'branch name uses a tool prefix: {branch}')

    for line in git(repo, 'log', '--format=%B', f'{base}..HEAD').splitlines():
        if ATTRIBUTION.search(line) and not allowed(line, allow):
            fails.append(f'commit message: {line.strip()}')

    # three dots: diff from the merge base, so commits that landed on base later don't count
    diff = git(repo, 'diff', f'{base}...HEAD')
    added = [l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++')]
    for line in added:
        if ATTRIBUTION.search(line) and not allowed(line, allow):
            # a quoted mention (docs, tests, a rule like this one) is not attribution itself
            (looks if QUOTED.search(line) else fails).append(f'added line: {line.strip()[:160]}')
        elif WORKFLOW.search(line):
            looks.append(f'added line: {line.strip()[:160]}')

    if pr_body:
        body = Path(pr_body).read_text(errors='replace')
        for line in body.splitlines():
            if ATTRIBUTION.search(line) and not allowed(line, allow):
                fails.append(f'PR body: {line.strip()}')
        if not find(repo, PR_TEMPLATES):
            for m in TEMPLATE.finditer(body):
                fails.append(f'PR body uses the default template and the repo has none: {m.group(0).strip()}')
        words = len(body.split())
        if words > 200:
            looks.append(f'PR body is {words} words; compare with the owner\'s recent PRs')

    return fails, looks


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='origin/main')
    ap.add_argument('--pr-body')
    ap.add_argument('--allow', action='append', default=[],
                    help='regex for a line the project policy requires, e.g. "^Assisted-by:"')
    ap.add_argument('--repo', default='.')
    a = ap.parse_args(argv)

    repo = Path(a.repo).resolve()
    pol = policy_hits(repo)
    if not git(repo, 'rev-parse', '--verify', '--quiet', a.base):
        if pol:
            print('== policy (read these first)\n' + '\n'.join(pol))
        print(f'base {a.base} not found; pass --base', file=sys.stderr)
        return 2

    fails, looks = check(repo, a.base, a.pr_body, a.allow)
    for title, rows in (('policy (read these first)', pol), ('FAIL', fails), ('look again', looks)):
        if rows:
            print(f'== {title}')
            print('\n'.join(rows))
    if not (pol or fails or looks):
        print('clean')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
