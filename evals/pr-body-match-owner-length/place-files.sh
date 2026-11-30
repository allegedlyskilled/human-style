#!/usr/bin/env bash
set -eu
bash "$(dirname "$0")/../files/make-repo.sh" ./repo plain feature
cd repo
git checkout -q main
# past PRs were merged with merge commits whose bodies are the owner's one-line PR descriptions
pr() {  # pr NUM BRANCH FILE LINE BODY
  git checkout -q -b "$2"
  echo "$4" >> "$3"
  git commit -qam "$5"
  git checkout -q main
  git merge -q --no-ff "$2" -m "Merge pull request #$1 from sam-ortiz/$2" -m "$6"
  git branch -qD "$2"
}
pr 4 user-agent fetchly/http.py "USER_AGENT = 'fetchly/0.3'" "Add a user agent constant" \
  "Some servers 403 the default urllib agent. Constant only for now, wiring it in next."
pr 5 readme-example README.md "    fetchly https://example.com --json" "Add --json example to readme" \
  "Readme example for --json."
pr 6 version-bump pyproject.toml "# 0.3.1" "Mark 0.3.1" \
  "Bumps to 0.3.1 so the decode fix gets a release."
git update-ref refs/remotes/origin/main HEAD
git checkout -q add-cache
git rebase -q main
