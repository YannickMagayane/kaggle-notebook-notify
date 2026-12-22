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
ruff check scripts tests   # lint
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

1. Fork the repository and create a branch from `main`.
2. Keep the change focused, and add or update a test when you change `watch.py`.
3. Run the checks above; CI runs the same ones on Python 3.10, 3.12 and 3.13.
4. Explain what changes for the user in the pull request description.

Rules that keep the tool safe and easy to trust:

- `watch.py` stays on the Python standard library; the only tools it calls are `kaggle` and `gh`.
- Nothing may print, log or upload a key anywhere other than GitHub's secret store.
- The workflow keeps the smallest permissions it needs.

## Code of conduct

Be kind and assume good intent. Harassment or personal attacks are not accepted, and the maintainer may remove such content.
