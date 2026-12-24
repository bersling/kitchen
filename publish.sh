#!/bin/sh
# Baut die Seite und legt sie auf den Branch gh-pages. GitHub Pages veröffentlicht sie von dort.
set -eu
cd "$(dirname "$0")"
python3 build.py
name="$(git config user.name)"
email="$(git config user.email)"
remote="$(git remote get-url origin)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp -R public/. "$tmp"
touch "$tmp/.nojekyll"
cd "$tmp"
git init -q -b gh-pages
git add -A
git -c user.name="$name" -c user.email="$email" commit -q -m "Seite"
git -c credential.helper= -c credential.helper='!gh auth git-credential' push -qf "$remote" gh-pages
