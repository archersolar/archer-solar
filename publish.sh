#!/usr/bin/env bash
# One command: rebuild the site from src/, commit, push. Netlify does the rest.
set -e
cd "$(dirname "$0")"

echo "→ building pages from src/ ..."
python3 build.py

echo "→ committing ..."
git add -A
if git diff --cached --quiet; then
  echo "  nothing changed — no commit needed"
  exit 0
fi
git commit -m "${1:-site update}"

echo "→ pushing ..."
git push
echo "✓ pushed. Netlify will publish in about 30 seconds."
