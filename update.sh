#!/usr/bin/env bash
# Clones every public, non-fork repository of the owner (history only), then redraws the cards.
set -euo pipefail
owner=${1:-bumblebee26}
work=$(mktemp -d)
names=${REPOS:-$(gh api --paginate "users/$owner/repos?type=owner&per_page=100" --jq '.[] | select(.fork or .private | not) | .name')}
for name in $names; do
  [ "$name" = "$owner" ] && continue          # this profile repo is not counted
  git clone --quiet --no-checkout "https://github.com/$owner/$name" "$work/$name"
done
python3 collect.py "$work"
python3 build.py
rm -rf "$work"
