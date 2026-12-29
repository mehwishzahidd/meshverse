#!/bin/sh
# Get the newest course content, rebuild, and update the live site.
set -e
cd "$(dirname "$0")"
[ -d .venv ] || { python3 -m venv .venv && .venv/bin/pip -q install -r requirements.txt; }
.venv/bin/python build.py --pull
remote=$(git remote get-url origin)
name=$(git config user.name); email=$(git config user.email)
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cp -R dist/. "$out"
cd "$out"
git init -q -b gh-pages
git add -A
git -c user.name="$name" -c user.email="$email" commit -q -m "Publish site"
git push -q --force "$remote" gh-pages   # this branch only ever holds the built site
echo "Published. The live site updates in a minute or two."
