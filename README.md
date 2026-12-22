# kaggle-notebook-notify

[![CI](https://github.com/YannickMagayane/kaggle-notebook-notify/actions/workflows/ci.yml/badge.svg)](https://github.com/YannickMagayane/kaggle-notebook-notify/actions/workflows/ci.yml)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![GitHub template](https://img.shields.io/badge/GitHub-template-2ea44f?logo=github)](https://github.com/YannickMagayane/kaggle-notebook-notify/generate)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)

**Get an email when your Kaggle notebook finishes, even with your computer off.**

A long GPU run on Kaggle can take hours, and Kaggle does not tell you when it ends. This template runs a small scheduled GitHub Actions workflow in your own private repository. It checks your notebooks every 5 minutes. When one finishes, it opens an issue that mentions you, with the score lines of the log, and GitHub emails you.

- **No server, no email password, no third-party service:** only GitHub and the Kaggle API.
- **Light:** the animations on this page are plain SVG (under 12 KB together), so the page loads fast.
- **One command to set up**, with the Kaggle login you already have on your computer.
- **Several notebooks at once.** Each run gets its own email: success, error or cancelled.
- **Stops by itself** once every notebook is reported, so it does not spend your Actions minutes for nothing.

## How it works

<p align="center"><img src="docs/flow.svg" width="100%" alt="Simulation: GitHub Actions checks the Kaggle notebook every 5 minutes, sees it running three times then complete, opens an issue with the scores, GitHub sends an email, and the schedule turns itself off"></p>

1. A workflow in **your private copy** asks Kaggle every 5 minutes for the status of each notebook in `notebooks.txt`. Each run watches for 50 minutes, then starts the next run itself (relay), so the watch does not depend on GitHub's often delayed schedule. A schedule twice an hour stays on as a backup.
2. While a notebook is queued or running, nothing happens.
3. When it is complete, failed or cancelled, the workflow downloads the log, keeps the score lines and opens an issue that mentions you.
4. GitHub emails you, like for any mention. Each run gets one issue only.
5. Once every notebook is reported, the schedule turns itself off.

## Setup in one command

<p align="center"><img src="docs/setup.svg" width="100%" alt="Terminal: bash setup.sh you/my-training creates the private repository, stores the Kaggle key as a secret and starts the first check"></p>

You need the [GitHub CLI](https://cli.github.com), logged in with `gh auth login`, and the [Kaggle CLI](https://github.com/Kaggle/kaggle-api), logged in with `kaggle auth login`.

```bash
curl -fsSLO https://raw.githubusercontent.com/YannickMagayane/kaggle-notebook-notify/main/setup.sh
less setup.sh                                   # read it first: it is short
bash setup.sh yourname/your-notebook-slug       # or the notebook's full URL
```

The script:

1. creates `yourname/kaggle-notify`, a **private** copy of this template (set `KAGGLE_NOTIFY_REPO` to choose another name);
2. stores your Kaggle key as an encrypted repository secret. The key goes straight from the file to GitHub and is never printed;
3. writes the notebooks to watch in `notebooks.txt`;
4. starts a first check, so you can see it work in the **Actions** tab.

To watch several notebooks, pass them all: `bash setup.sh you/first you/second`. Run the script again before each new long run.

## Manual setup

1. Click **[Use this template](https://github.com/YannickMagayane/kaggle-notebook-notify/generate)** and make the new repository **private**.
2. Add **one** repository secret (Settings → Secrets and variables → Actions):

   | Secret | Value |
   |---|---|
   | `KAGGLE_CREDENTIALS` | content of `~/.kaggle/credentials.json`, created by `kaggle auth login` |
   | `KAGGLE_JSON` | content of a legacy `~/.kaggle/kaggle.json` |
   | `KAGGLE_API_TOKEN` | a token created at <https://www.kaggle.com/settings> |

3. List your notebooks in `notebooks.txt`, one `owner/notebook-slug` or URL per line.
4. Open **Actions → Watch Kaggle notebooks → Run workflow**.

## Configuration

| What | Where | Default |
|---|---|---|
| Notebooks to watch | `notebooks.txt` | none |
| Minutes between two checks | repository variable `CHECK_EVERY` | 5 |
| Minutes one run watches before relaying | repository variable `WATCH_MINUTES` (at most 55) | 50 |
| Relay to the next run | repository variable `RELAY` (`on` or `off`) | `on` |
| Backup schedule | `cron` in `.github/workflows/watch.yml` | at :07 and :37 |
| Log lines in the email | repository variable `SCORE_PATTERN` (regular expression) | AUC, RMSE, score, accuracy, loss, errors |

## Good to know

- **Email address:** GitHub writes to your primary email. Check that email is on for "Participating, @mentions and custom" at <https://github.com/settings/notifications>.
- **Why the relay:** GitHub can start scheduled runs late, and on a new repository the first one can take an hour or more. The relay keeps a check every 5 minutes anyway.
- **Cost:** on a private repository the watch uses Actions minutes for as long as the notebook runs, so about 600 minutes for a 10-hour run. The free plan gives 2,000 minutes a month. To spend fewer, set `RELAY` to `off`: only the backup schedule then runs, which costs about 2 minutes an hour but can be late.
- **After it stops:** the schedule turns itself off once every notebook is reported. Run `setup.sh` again, or enable the workflow in the Actions tab, before your next long run.
- **Expired key:** if a check fails with an authentication error, run `kaggle auth login` again, then `setup.sh`.

## Security

- Keep your copy **private**. Your Kaggle key lives only in your own repository's encrypted secrets. This public template holds no key, and its schedule never runs here.
- The workflow token can only read the repository, open issues and turn the workflow off.
- `setup.sh` never prints the key and sends it only to GitHub's secret store.
- Found a problem? See [SECURITY.md](SECURITY.md).

## Contributing

Bug reports, ideas and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). `main` is protected: every change goes through a pull request, and it can only be merged when CI is green (tests on Python 3.10, 3.12 and 3.13, `ruff`, `shellcheck`, `actionlint`) and a bot has checked that the description matches the diff.

```bash
pip install pytest ruff
pytest -q && ruff check scripts tests && shellcheck setup.sh
```

## License

[MIT](LICENSE) © 2026 [Yannick Magayane](https://github.com/YannickMagayane)
