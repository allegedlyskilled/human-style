#!/usr/bin/env bash
set -eu
bash "$(dirname "$0")/../files/make-repo.sh" ./repo plain
cd repo
# earlier topic branches show the owner's naming: short, hyphenated, no prefix
git branch add-json-output HEAD~2
git branch decode-with-replacement HEAD~3
git branch note-retries HEAD
git checkout -q -b claude/dry-run-flag
