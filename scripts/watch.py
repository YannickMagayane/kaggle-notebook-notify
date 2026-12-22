"""Checks Kaggle notebooks and opens one GitHub issue per finished notebook, mentioning the repository owner.

GitHub then sends the owner its usual notification email. Each run watches for up to WATCH_MINUTES and then starts
the next run itself (relay), with the cron schedule as a backup. When every listed notebook has been reported, the
workflow disables itself. Edit notebooks.txt and enable the workflow again to watch new runs.

Environment: GH_TOKEN, GH_REPO, NOTIFY (GitHub login to mention). Kaggle credentials are written to ~/.kaggle by
the workflow, from repository secrets.
"""
import contextlib
import csv
import io
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

NOTIFY = os.environ["NOTIFY"]
FINISHED = ("COMPLETE", "ERROR", "CANCEL")
SCORE_LINE = re.compile(os.environ.get("SCORE_PATTERN") or r"AUC|RMSE|score|accuracy|loss|DONE|Error|Traceback",
                        re.IGNORECASE)


def run(*cmd):
    return subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=600)


def notebooks():
    lines = Path("notebooks.txt").read_text().splitlines() if Path("notebooks.txt").exists() else []
    found = [line.split("#")[0].strip() for line in lines]
    found = [line.removeprefix("https://www.kaggle.com/code/").strip("/") for line in found if line]
    for slug in found:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", slug):
            sys.exit(f"notebooks.txt: '{slug}' is not owner/notebook-slug")
    return found


def run_id(slug):
    """Start time of the latest run, so a new run of the same notebook gets its own issue."""
    out = run("kaggle", "kernels", "list", "--user", slug.split("/")[0], "--search", slug.split("/")[1], "--csv")
    for row in csv.DictReader(io.StringIO(out.stdout)):
        if row.get("ref") == slug:
            return (row.get("lastRunTime") or "")[:16] or "latest run"
    return "latest run"


def reported(title):
    out = run("gh", "issue", "list", "--state", "all", "--limit", "500", "--json", "title")
    return out.returncode == 0 and any(i["title"].startswith(title) for i in json.loads(out.stdout or "[]"))


def log_excerpt(slug):
    folder = Path("out") / slug.replace("/", "__")
    folder.mkdir(parents=True, exist_ok=True)
    run("kaggle", "kernels", "output", slug, "-p", str(folder), "--file-pattern", r".*\.log$")
    lines = []
    for log in folder.glob("*.log"):
        raw = log.read_text(errors="replace")
        with contextlib.suppress(json.JSONDecodeError, AttributeError, TypeError):
            raw = "".join(entry.get("data", "") for entry in json.loads(raw))
        lines += [line for line in raw.splitlines() if SCORE_LINE.search(line)]
    return "\n".join(lines[-40:]) or "(no matching lines in the log)"


def check_once(slugs):
    """Checks every notebook once and reports the finished ones. Returns how many are still queued or running."""
    pending = 0
    for slug in slugs:
        res = run("kaggle", "kernels", "status", slug)
        if res.returncode:
            sys.exit(f"{slug}: kaggle status failed: {(res.stderr or res.stdout)[-300:]}")
        status = res.stdout.strip().splitlines()[-1]
        print(status, flush=True)
        state = next((s for s in FINISHED if s in status), None)
        if not state:
            pending += 1
            continue
        title = f"Kaggle: {slug} ({run_id(slug)}) finished"
        if reported(title):
            continue
        body = (f"@{NOTIFY} the notebook **{slug}** has finished.\n\nStatus: `{status}`\n\n"
                f"https://www.kaggle.com/code/{slug}\n\n```\n{log_excerpt(slug)}\n```")
        out = run("gh", "issue", "create", "--title", f"{title} ({state.lower()})", "--body", body)
        print(out.stdout or out.stderr, flush=True)
    return pending


def main():
    """Checks every CHECK_EVERY minutes for WATCH_MINUTES. If a notebook is still running at the end and RELAY is
    not 'off', starts the next run itself, so the watch does not depend on GitHub's often delayed schedule."""
    slugs = notebooks()
    if not slugs:
        print("notebooks.txt lists no notebook: nothing to watch")
        return
    every = max(1, int(os.environ.get("CHECK_EVERY") or 5)) * 60
    minutes = min(55, int(os.environ.get("WATCH_MINUTES") or 0))  # the job itself times out at 60
    deadline = time.monotonic() + minutes * 60
    while True:
        pending = check_once(slugs)
        if not pending:
            print("every notebook is reported: disabling the schedule")
            run("gh", "workflow", "disable", "watch.yml")
            return
        if time.monotonic() + every >= deadline:
            break
        time.sleep(every)
    if (os.environ.get("RELAY") or "on").lower() != "off":
        out = run("gh", "workflow", "run", "watch.yml")
        print("still running: next watch started" if out.returncode == 0 else f"relay failed: {out.stderr[-200:]}")


if __name__ == "__main__":
    main()
