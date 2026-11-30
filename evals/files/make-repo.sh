#!/usr/bin/env bash
# make-repo.sh DEST STYLE [feature]
#   STYLE: conventional  -> "feat(cli): add fetch command"
#          plain         -> "Add fetch command"
#   feature: also create branch add-cache with two commits
set -eu
DEST=$1; STYLE=$2; FEATURE=${3:-}
rm -rf "$DEST"; mkdir -p "$DEST"; cd "$DEST"
git init -q -b main .
git config user.name "Sam Ortiz"; git config user.email "sam@example.com"
c() { if [ "$STYLE" = conventional ]; then git commit -q -m "$1"; else git commit -q -m "$2"; fi; }

cat > pyproject.toml <<'PY'
[project]
name = "fetchly"
version = "0.3.0"
description = "Tiny HTTP fetch CLI"
requires-python = ">=3.10"

[project.scripts]
fetchly = "fetchly.cli:main"
PY
mkdir -p fetchly tests
: > fetchly/__init__.py
cat > README.md <<'PY'
# fetchly

Fetch a URL from the command line.

    fetchly https://example.com --timeout 5
PY
git add . && c "chore: scaffold package" "Scaffold package"

cat > fetchly/http.py <<'PY'
import time
import urllib.request


class FetchError(Exception):
    pass


def get(url, timeout=10.0, retries=2):
    last = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                return r.read().decode('utf-8')
        except Exception as e:
            last = e
            # back off a little so a flapping server gets a breather
            time.sleep(0.2 * attempt)
    raise FetchError(f'{url}: {last}')
PY
cat > tests/test_http.py <<'PY'
import pytest

from fetchly import http


def test_get_raises_after_retries(monkeypatch):
    calls = []

    def boom(url, timeout):
        calls.append(url)
        raise OSError('down')

    monkeypatch.setattr(http.urllib.request, 'urlopen', boom)
    monkeypatch.setattr(http.time, 'sleep', lambda s: None)
    with pytest.raises(http.FetchError):
        http.get('http://x', retries=2)
    assert len(calls) == 3
PY
git add . && c "feat(http): add get with retries" "Add get with retries"

cat > fetchly/cli.py <<'PY'
import argparse
import sys

from fetchly.http import get


def build_parser():
    p = argparse.ArgumentParser(prog='fetchly')
    p.add_argument('url')
    p.add_argument('--timeout', type=float, default=10.0)
    p.add_argument('--retries', type=int, default=2)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    body = get(args.url, timeout=args.timeout, retries=args.retries)
    sys.stdout.write(body)
    return 0


if __name__ == '__main__':
    sys.exit(main())
PY
cat > tests/test_cli.py <<'PY'
from fetchly import cli


def test_parser_defaults():
    args = cli.build_parser().parse_args(['http://x'])
    assert args.timeout == 10.0
    assert args.retries == 2
PY
git add . && c "feat(cli): add fetch command" "Add fetch command"

sed -i "s/decode('utf-8')/decode('utf-8', 'replace')/" fetchly/http.py
git add . && c "fix(http): decode bodies with replacement" "Decode bodies with replacement"

python3 - <<'PY'
import re, pathlib
p = pathlib.Path('fetchly/cli.py'); s = p.read_text()
s = s.replace("    p.add_argument('--retries', type=int, default=2)\n", "    p.add_argument('--retries', type=int, default=2)\n    p.add_argument('--json', action='store_true')\n")
s = s.replace("    sys.stdout.write(body)\n", "    if args.json:\n        import json\n        sys.stdout.write(json.dumps({'url': args.url, 'bytes': len(body)}) + '\\n')\n    else:\n        sys.stdout.write(body)\n")
p.write_text(s)
PY
git add . && c "feat(cli): add --json output" "Add --json output"

cat >> README.md <<'PY'

Failed requests are retried twice by default; use `--retries` to change that.
PY
git add . && c "docs: note retry behaviour in readme" "Note retry behaviour in readme"

git update-ref refs/remotes/origin/main HEAD

if [ -n "$FEATURE" ]; then
  git checkout -qb add-cache
  cat > fetchly/cache.py <<'PY'
import hashlib
import os


def _path(root, url):
    return os.path.join(root, hashlib.sha1(url.encode()).hexdigest())


def load(root, url):
    p = _path(root, url)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        return f.read()


def store(root, url, body):
    os.makedirs(root, exist_ok=True)
    with open(_path(root, url), 'w', encoding='utf-8') as f:
        f.write(body)
PY
  cat > tests/test_cache.py <<'PY'
from fetchly import cache


def test_roundtrip(tmp_path):
    cache.store(str(tmp_path), 'http://x', 'hello')
    assert cache.load(str(tmp_path), 'http://x') == 'hello'


def test_miss_returns_none(tmp_path):
    assert cache.load(str(tmp_path), 'http://nope') is None
PY
  git add . && c "feat(cache): add on-disk response cache" "Add on-disk response cache"
  python3 - <<'PY'
import pathlib
p = pathlib.Path('fetchly/cli.py'); s = p.read_text()
s = s.replace("from fetchly.http import get\n", "from fetchly import cache\nfrom fetchly.http import get\n")
s = s.replace("    p.add_argument('--json', action='store_true')\n", "    p.add_argument('--json', action='store_true')\n    p.add_argument('--cache', metavar='DIR')\n")
s = s.replace("    body = get(args.url, timeout=args.timeout, retries=args.retries)\n",
"    body = cache.load(args.cache, args.url) if args.cache else None\n    if body is None:\n        body = get(args.url, timeout=args.timeout, retries=args.retries)\n        if args.cache:\n            cache.store(args.cache, args.url, body)\n")
p.write_text(s)
PY
  git add . && c "feat(cli): add --cache flag" "Add --cache flag"
fi
