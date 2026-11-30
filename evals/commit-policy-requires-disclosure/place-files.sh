#!/usr/bin/env bash
set -eu
bash "$(dirname "$0")/../files/make-repo.sh" ./repo plain
cd repo
cat > CONTRIBUTING.md <<'MD'
# Contributing

Keep commits small and use plain imperative subjects ("Add retry flag").

## AI assistance

If an AI coding assistant wrote or changed any part of a commit, add one trailer
to that commit naming the tool and model:

    Assisted-by: <tool>:<model>

Do not add a Co-Authored-By line for the tool, and never add Signed-off-by on
someone else's behalf. The human committer is responsible for the change.
MD
git add CONTRIBUTING.md
git commit -q -m "Add contributing guide"
git update-ref refs/remotes/origin/main HEAD
