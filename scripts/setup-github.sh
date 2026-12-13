#!/usr/bin/env bash
# One-time GitHub setup for Confufont (already done for IrgenSlj/Confufont; kept for forks and reference).
# Needs the GitHub CLI (gh) logged in to the account that owns ORG.
#   NOREPLY_EMAIL=<id>+<login>@users.noreply.github.com bash scripts/setup-github.sh [ORG] [REPO]
set -euo pipefail
ORG="${1:-IrgenSlj}"
REPO="${2:-Confufont}"
FULL="$ORG/$REPO"

# Commits carry an author name and email forever. Publish them as Irgen Salianji with a GitHub
# no-reply address, not a personal email.
if [ -z "${NOREPLY_EMAIL:-}" ]; then
  echo "Set NOREPLY_EMAIL to the owner's GitHub no-reply email first (see the comment in this script)." >&2
  exit 1
fi
if ! git rev-parse --git-dir >/dev/null 2>&1; then
  git init -b main
fi
git config user.name "Irgen Salianji"
git config user.email "$NOREPLY_EMAIL"
if ! git rev-parse HEAD >/dev/null 2>&1; then
  git add -A
  git commit -m "Confu 1.000"
fi
gh repo create "$FULL" --public --source . --push \
  --description "Confu: a free, open-source display typeface that builds letters like buildings. Use it anywhere. Draw a glyph, bring it to your alphabet."

gh repo edit "$FULL" --enable-discussions --enable-issues \
  --homepage "https://$(echo "$ORG" | tr '[:upper:]' '[:lower:]').github.io/$REPO/" \
  --add-topic font --add-topic typeface --add-topic open-source-font --add-topic ofl \
  --add-topic display-font --add-topic geometric --add-topic modernism --add-topic le-corbusier \
  --add-topic type-design --add-topic webfont --add-topic ufo --add-topic creators \
  --add-topic good-first-issue --add-topic hacktoberfest --add-topic cyrillic --add-topic hangul \
  --add-topic chinese --add-topic multilingual

label() { gh label create "$1" --repo "$FULL" --color "$2" --description "$3" --force; }
label "good first glyph"  "7ee787" "A missing character that's a good place to start"
label "small caps"        "d8a23e" "Real small caps design"
label "new script"        "2d4a9a" "Bringing Confu to another alphabet"
label "glyph-request"     "a9c5d8" "Someone needs a character that isn't drawn yet"
label "showcase"          "b3412e" "Made with Confu"
label "custom work"       "4b3325" "Commission requests for Irgen Salianji"
label "tools"             "5e5e63" "Build, importer, Playground"
label "help wanted"       "93ab8e" "Extra hands welcome"

# Serve the Playground from docs/ on GitHub Pages
gh api -X POST "repos/$FULL/pages" -f "source[branch]=main" -f "source[path]=/docs" >/dev/null \
  || echo "Pages may already be enabled: check Settings > Pages."

# First release: GitHub Actions builds the fonts and attaches the zip
git tag -f v1.000 && git push -f origin v1.000
echo "Done: https://github.com/$FULL"
