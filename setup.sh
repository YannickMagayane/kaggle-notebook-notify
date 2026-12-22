#!/usr/bin/env bash
# Creates your own private copy of this template, stores the Kaggle key found on this computer as a GitHub secret
# (straight from the file to GitHub, never printed), lists the notebooks to watch and starts a first check.
#
# Usage: ./setup.sh owner/notebook-slug [owner/other-notebook ...]
# Needs: gh (logged in with `gh auth login`) and a Kaggle key in ~/.kaggle or in $KAGGLE_API_TOKEN.
set -euo pipefail

TEMPLATE="YannickMagayane/kaggle-notebook-notify"
NAME="${KAGGLE_NOTIFY_REPO:-kaggle-notify}"

die() { echo "error: $*" >&2; exit 1; }
[ $# -ge 1 ] || die "give at least one notebook, for example: ./setup.sh yourname/my-notebook"
command -v gh >/dev/null || die "install the GitHub CLI first: https://cli.github.com"
gh auth status >/dev/null 2>&1 || die "log in first: gh auth login"

for nb in "$@"; do
  nb="${nb#https://www.kaggle.com/code/}"; nb="${nb%/}"
  [[ "$nb" =~ ^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$ ]] || die "'$nb' is not owner/notebook-slug"
done

OWNER="$(gh api user --jq .login)"
REPO="$OWNER/$NAME"

if gh repo view "$REPO" >/dev/null 2>&1; then
  echo "using your existing repository $REPO"
else
  gh repo create "$REPO" --private --template "$TEMPLATE" --description "Emails me when my Kaggle notebooks finish"
  for _ in $(seq 1 20); do gh api "repos/$REPO/contents/notebooks.txt" >/dev/null 2>&1 && break; sleep 3; done
fi

if [ -f "$HOME/.kaggle/credentials.json" ]; then
  gh secret set KAGGLE_CREDENTIALS -R "$REPO" < "$HOME/.kaggle/credentials.json"
elif [ -f "$HOME/.kaggle/kaggle.json" ]; then
  gh secret set KAGGLE_JSON -R "$REPO" < "$HOME/.kaggle/kaggle.json"
elif [ -n "${KAGGLE_API_TOKEN:-}" ]; then
  printf '%s' "$KAGGLE_API_TOKEN" | gh secret set KAGGLE_API_TOKEN -R "$REPO"
else
  die "no Kaggle key found: run 'kaggle auth login', or create a token at https://www.kaggle.com/settings and export KAGGLE_API_TOKEN"
fi
echo "Kaggle key stored as a secret of $REPO"

list="# One Kaggle notebook per line: owner/notebook-slug."$'\n'
for nb in "$@"; do nb="${nb#https://www.kaggle.com/code/}"; list+="${nb%/}"$'\n'; done
sha="$(gh api "repos/$REPO/contents/notebooks.txt" --jq .sha)"
gh api -X PUT "repos/$REPO/contents/notebooks.txt" -f message="chore: watch $*" \
  -f content="$(printf '%s' "$list" | base64 | tr -d '\n')" -f sha="$sha" --jq .commit.sha >/dev/null

gh workflow enable watch.yml -R "$REPO" >/dev/null 2>&1 || true
gh workflow run watch.yml -R "$REPO"
echo
echo "Done. $REPO checks your notebooks every 10 minutes."
echo "When one finishes, an issue mentions you and GitHub emails you."
echo "Runs: https://github.com/$REPO/actions"
