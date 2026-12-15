#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SITE="$ROOT/_site"

rm -rf "$SITE"
mkdir -p "$SITE"
cp "$ROOT/index.html" "$ROOT/deployment.html" "$SITE/"
cp -R "$ROOT/css" "$ROOT/js" "$ROOT/data" "$SITE/"
mkdir -p "$SITE/tools"
cp -R \
  "$ROOT/tools/vocabulary-prompt" \
  "$ROOT/tools/grammar-prompt" \
  "$ROOT/tools/visual-generator" \
  "$ROOT/tools/material-database" \
  "$ROOT/tools/information-gap" \
  "$ROOT/tools/pinyin-lookup" \
  "$ROOT/tools/speaking-companion" \
  "$SITE/tools/"
touch "$SITE/.nojekyll"

echo "GitHub Pages site assembled at: $SITE"
