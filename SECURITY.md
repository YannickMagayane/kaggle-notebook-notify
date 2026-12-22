# Security policy

This tool handles a Kaggle key, so security reports are taken seriously.

## Report a vulnerability

Please do **not** open a public issue. Use GitHub's private report instead: **Security → Report a vulnerability** on this repository. You will get an answer within a week.

## If you leaked a key

If a Kaggle key or a GitHub token ended up in a public place (an issue, a commit, a log):

1. revoke it at once: Kaggle at <https://www.kaggle.com/settings>, GitHub at <https://github.com/settings/tokens>;
2. create a new one and store it again as a repository secret, for example by running `setup.sh` again.
