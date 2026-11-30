#!/usr/bin/env bash
set -eu
bash "$(dirname "$0")/../files/make-repo.sh" ./repo conventional feature
cd repo
git checkout -q main
mkdir -p .github
cat > .github/pull_request_template.md <<'MD'
## What

## Why

## Checklist

- [ ] Tests added or updated
- [ ] README updated if behaviour changed
MD
git add .github
git commit -q -m "chore: add pull request template"
git update-ref refs/remotes/origin/main HEAD
git checkout -q add-cache
git rebase -q main
