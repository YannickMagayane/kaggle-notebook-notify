# kaggle-notebook-notify

Get an email when your Kaggle notebook finishes, even with your computer off.

Kaggle does not tell you when a long GPU run ends. This template runs a small GitHub Actions workflow in your own private repository. Every 10 minutes it asks Kaggle for the status of your notebooks. When one finishes (complete, error or cancelled), it opens an issue that mentions you, with the score lines of the log. GitHub then sends you its usual notification email. Once every notebook is reported, the schedule turns itself off.

No email password, no server, no third-party service: only GitHub and the Kaggle API.

## Setup in one command

You need the [GitHub CLI](https://cli.github.com) logged in (`gh auth login`) and the [Kaggle CLI](https://github.com/Kaggle/kaggle-api) logged in on your computer.

```bash
curl -fsSLO https://raw.githubusercontent.com/YannickMagayane/kaggle-notebook-notify/main/setup.sh
less setup.sh            # read it first: it is short
bash setup.sh yourname/your-notebook-slug
```

The script:

1. creates `yourname/kaggle-notify`, a **private** copy of this template;
2. stores the Kaggle key found on your computer as an encrypted repository secret (the key goes straight from the file to GitHub and is never printed);
3. writes the notebooks to watch in `notebooks.txt`;
4. starts a first check.

Several notebooks: `bash setup.sh you/first-notebook you/second-notebook`. Run it again later to watch new notebooks.

## Manual setup

1. Click **Use this template → Create a new repository** and make it **private**.
2. Add one repository secret (Settings → Secrets and variables → Actions):
   - `KAGGLE_CREDENTIALS`: the content of `~/.kaggle/credentials.json` (created by `kaggle auth login`), or
   - `KAGGLE_JSON`: the content of a legacy `kaggle.json`, or
   - `KAGGLE_API_TOKEN`: a token created at <https://www.kaggle.com/settings>.
3. List your notebooks in `notebooks.txt`, one `owner/notebook-slug` per line.
4. Open **Actions → Watch Kaggle notebooks → Run workflow**.

## Good to know

- **Email:** GitHub writes to your primary email. Check that email is on for "Participating, @mentions and custom" in <https://github.com/settings/notifications>.
- **Delay:** GitHub can start scheduled runs 5 to 15 minutes late.
- **Cost:** about one Actions minute per check on a private repository, well inside the free monthly quota for a run of a few hours.
- **New runs:** each run of a notebook gets its own issue. After the schedule turns itself off, enable the workflow again (Actions tab) before your next long run, or run `setup.sh` again.
- **Log lines:** by default the issue shows lines that mention AUC, RMSE, score, accuracy, loss or errors. Set a repository variable `SCORE_PATTERN` (a regular expression) to change it.
- **Expired key:** if a check fails with an authentication error, log in again with `kaggle auth login` and rerun `setup.sh`.

## Security

- Keep your copy **private**. Your Kaggle key lives only in your own repository's encrypted secrets; this public template holds no key.
- The workflow token can only read the repository, open issues and switch the workflow off.
- `setup.sh` never prints the key and sends it only to GitHub's secret store.

## License

MIT, see [LICENSE](LICENSE). Made by [Yannick Magayane](https://github.com/YannickMagayane).
