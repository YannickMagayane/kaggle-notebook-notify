# Contributing

Thanks for helping. Bug reports, ideas and pull requests are all welcome.

## Report a bug or ask for a feature

Open an [issue](https://github.com/YannickMagayane/kaggle-notebook-notify/issues/new/choose) and pick a template. For a bug, include:

- what you ran (`setup.sh` arguments, or the manual setup);
- the log of the failing **Watch Kaggle notebooks** run, with every secret removed;
- your Kaggle CLI version (`kaggle --version`).

Never paste a Kaggle key, a `credentials.json`, a `kaggle.json` or a GitHub token in an issue. If you find a security problem, follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

## Work on the code

```bash
git clone https://github.com/YannickMagayane/kaggle-notebook-notify.git
cd kaggle-notebook-notify
python -m venv .venv && . .venv/bin/activate
pip install pytest ruff
pytest -q                  # tests: no network, kaggle and gh are faked
ruff check scripts tests docs   # lint
shellcheck setup.sh        # shell lint
```

The project is small on purpose:

| File | Role |
|---|---|
| `scripts/watch.py` | asks Kaggle for each notebook's status and opens the issues; standard library only |
| `.github/workflows/watch.yml` | the schedule that runs `watch.py` in your private copy |
| `setup.sh` | one-command setup: private copy, secret, notebook list, first run |
| `tests/` | pytest tests with a fake `kaggle` and `gh` |

## Pull requests

`main` is protected: nobody, the maintainer included, can push to it directly or force-push. Every change goes through a pull request, and the merge button only works when **every check is green**:

| Check | What it verifies |
|---|---|
| `python (3.10)`, `python (3.12)`, `python (3.13)` | `pytest` and `ruff` |
| `shell` | `bash -n` and `shellcheck` on `setup.sh` |
| `workflows` | `actionlint` on every workflow |
| `pull request description` | the description is complete **and matches the diff** |

The description check (`scripts/check_pr.py`) refuses a pull request when:

- the title is not `type: what it does` (feat, fix, docs, test, ci, chore, refactor, perf);
- a section of the template is missing, empty or too short;
- the title says `docs`, `test` or `ci` but the diff changes other kinds of files;
- `scripts/` or `setup.sh` changed but no test did;
- the description names a file that does not exist, or a test file that the pull request does not touch;
- an added line could print a key or a token, or the security box is not ticked.

Steps:

1. Fork the repository and create a branch from `main`.
2. Keep the change focused, and add or update a test when you change `scripts/` or `setup.sh`.
3. Run the checks locally (see above).
4. Open the pull request and fill in every section of the template. Pull requests are merged with **squash**, so the title becomes the commit message.

Rules that keep the tool safe and easy to trust:

- `watch.py` stays on the Python standard library; the only tools it calls are `kaggle` and `gh`.
- Nothing may print, log or upload a key anywhere other than GitHub's secret store.
- The workflow keeps the smallest permissions it needs.

## Code of conduct

Be kind and assume good intent. Harassment or personal attacks are not accepted, and the maintainer may remove such content.
