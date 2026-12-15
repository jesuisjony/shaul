#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
npm ci
npm run check
node --test scripts/source-ownership.test.mjs
npm run verse-index:test
npm run scriptures:check
npm run scriptures:lookup:test
python3 scripts/test_source_audit.py
python3 scripts/test_normalize_verse_tags.py
python3 scripts/test_caption_coverage.py
python3 scripts/test_check_verse_tag_conventions.py
npm run verse-tags:check
npm run youtube:check
npm run verse-index:build
git diff --check

# Validate transcript notes changed versus the PR base or origin/main when
# that commit is available. Skip rather than fail when history is missing.
base=""
if [[ -n ${GITHUB_EVENT_PATH:-} ]]; then
  base="$(python3 -c 'import json, os
event = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
print(event.get("pull_request", {}).get("base", {}).get("sha") or event.get("before") or "")')"
fi
if [[ -z $base || $base =~ ^0+$ ]]; then
  if git rev-parse --verify origin/main >/dev/null 2>&1; then
    base=$(git rev-parse origin/main)
  fi
fi
if [[ -n $base && ! $base =~ ^0+$ ]] && ! git cat-file -e "$base^{commit}" 2>/dev/null; then
  git fetch --no-tags --depth=1 origin "$base" || base=""
fi
if [[ -z $base || $base =~ ^0+$ ]] || ! git cat-file -e "$base^{commit}" 2>/dev/null; then
  echo "Skipping changed-note transcript quality (no base history)."
  exit 0
fi
BASE_SHA=$base python3 - <<'PY'
import os
from pathlib import Path
import subprocess

base = os.environ["BASE_SHA"]
changed = subprocess.check_output(
    ["git", "diff", "--name-only", "--diff-filter=ACMR", "-z", base, "HEAD", "--", "content/"],
).decode().split("\0")
notes = [p for p in changed if p.endswith(".md") and Path(p).is_file()]
if notes:
    subprocess.run(["python3", "scripts/check_transcript_note_quality.py", *notes], check=True)
else:
    print(f"No content notes changed versus {base}.")
PY
