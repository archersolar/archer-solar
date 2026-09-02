#!/usr/bin/env bash
# One command: rebuild the site from src/, commit, push. Netlify publishes it.
#   ./publish.sh "what you changed"
set -e
cd "$(dirname "$0")"

echo "→ building pages from src/ ..."
python3 build.py > /dev/null
echo "  built $(ls -1 *.html | wc -l | tr -d ' ') pages"

git add -A
if git diff --cached --quiet; then
  echo "✓ nothing changed — already up to date"
  exit 0
fi
git commit -qm "${1:-site update}"
echo "  committed: ${1:-site update}"

if ! git remote get-url origin > /dev/null 2>&1; then
  echo "! no GitHub remote yet — commit saved locally."
  echo "  Connect one with:  git remote add origin <your-repo-url> && git push -u origin main"
  exit 0
fi

git push -q
echo "✓ pushed. Netlify publishes in about 30 seconds."
