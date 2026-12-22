"""Tests for scripts/watch.py. Every call to the kaggle and gh command line tools is replaced by a fake."""
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def watch(monkeypatch, tmp_path):
    monkeypatch.setenv("NOTIFY", "octocat")
    for name in ("SCORE_PATTERN", "WATCH_MINUTES", "CHECK_EVERY", "RELAY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    spec = importlib.util.spec_from_file_location("watch", ROOT / "scripts" / "watch.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeCli:
    """Answers kaggle and gh commands from a table and records every call."""

    def __init__(self, statuses, issues=(), run_time="2026-12-22 13:38:03"):
        self.statuses, self.issues, self.run_time = statuses, list(issues), run_time
        self.calls = []

    def __call__(self, *cmd):
        self.calls.append(cmd)
        out = ""
        if cmd[:3] == ("kaggle", "kernels", "status"):
            out = f'{cmd[3]} has status "KernelWorkerStatus.{self.statuses[cmd[3]]}"\n'
        elif cmd[:3] == ("kaggle", "kernels", "list"):
            slug = f"{cmd[4]}/{cmd[6]}"
            out = f"ref,title,author,lastRunTime,totalVotes\n{slug},{cmd[6]},Someone,{self.run_time},0\n"
        elif cmd[:3] == ("gh", "issue", "list"):
            out = json.dumps([{"title": t} for t in self.issues])
        elif cmd[:3] == ("gh", "issue", "create"):
            self.issues.append(cmd[cmd.index("--title") + 1])
            out = "https://github.com/me/repo/issues/1\n"
        return subprocess.CompletedProcess(cmd, 0, out, "")

    def created(self):
        return [c for c in self.calls if c[:3] == ("gh", "issue", "create")]

    def disabled(self):
        return any(c[:3] == ("gh", "workflow", "disable") for c in self.calls)

    def relayed(self):
        return any(c[:3] == ("gh", "workflow", "run") for c in self.calls)

    def status_checks(self):
        return sum(1 for c in self.calls if c[:3] == ("kaggle", "kernels", "status"))


def write_list(text):
    Path("notebooks.txt").write_text(text)


def test_notebooks_skips_comments_and_accepts_urls(watch):
    write_list("# comment\nme/first\n\nhttps://www.kaggle.com/code/me/second/  # trailing note\n")
    assert watch.notebooks() == ["me/first", "me/second"]


def test_notebooks_rejects_a_bad_slug(watch):
    write_list("not a slug\n")
    with pytest.raises(SystemExit):
        watch.notebooks()


def test_empty_list_does_nothing(watch, monkeypatch):
    write_list("# nothing yet\n")
    cli = FakeCli({})
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    assert cli.calls == []


def test_running_notebook_is_not_reported(watch, monkeypatch):
    write_list("me/train\n")
    cli = FakeCli({"me/train": "RUNNING"})
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    assert cli.created() == [] and not cli.disabled()
    assert cli.relayed()


def test_finished_notebook_opens_one_issue_then_disables(watch, monkeypatch):
    write_list("me/train\n")
    cli = FakeCli({"me/train": "COMPLETE"})
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    (create,) = cli.created()
    title = create[create.index("--title") + 1]
    body = create[create.index("--body") + 1]
    assert title == "Kaggle: me/train (2026-12-22 13:38) finished (complete)"
    assert body.startswith("@octocat ")
    assert cli.disabled()


def test_already_reported_run_is_not_reported_again(watch, monkeypatch):
    write_list("me/train\n")
    cli = FakeCli({"me/train": "ERROR"}, issues=["Kaggle: me/train (2026-12-22 13:38) finished (error)"])
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    assert cli.created() == []


def test_new_run_of_the_same_notebook_gets_a_new_issue(watch, monkeypatch):
    write_list("me/train\n")
    cli = FakeCli({"me/train": "COMPLETE"}, issues=["Kaggle: me/train (2026-12-20 09:00) finished (complete)"])
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    assert len(cli.created()) == 1


def test_schedule_stays_on_while_one_notebook_still_runs(watch, monkeypatch):
    write_list("me/done\nme/busy\n")
    cli = FakeCli({"me/done": "COMPLETE", "me/busy": "QUEUED"})
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    assert len(cli.created()) == 1 and not cli.disabled()


def test_kaggle_failure_stops_with_an_error(watch, monkeypatch):
    write_list("me/train\n")
    monkeypatch.setattr(watch, "run", lambda *cmd: subprocess.CompletedProcess(cmd, 1, "", "401 Unauthorized"))
    with pytest.raises(SystemExit, match="401"):
        watch.main()


def test_log_excerpt_keeps_score_lines_from_a_json_log(watch, monkeypatch):
    def fake(*cmd):
        if cmd[:3] == ("kaggle", "kernels", "output"):
            folder = Path(cmd[cmd.index("-p") + 1])
            entries = [{"data": "loading data\n"}, {"data": "fold 0: AUC 0.83\n"}, {"data": "OOF AUC 0.84\nDONE\n"}]
            (folder / "run.log").write_text(json.dumps(entries))
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(watch, "run", fake)
    assert watch.log_excerpt("me/train") == "fold 0: AUC 0.83\nOOF AUC 0.84\nDONE"


def test_relay_off_leaves_the_next_run_to_the_schedule(watch, monkeypatch):
    write_list("me/train\n")
    monkeypatch.setenv("RELAY", "off")
    cli = FakeCli({"me/train": "RUNNING"})
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    assert not cli.relayed()


def test_one_run_checks_again_until_its_time_is_up(watch, monkeypatch):
    write_list("me/train\n")
    monkeypatch.setenv("WATCH_MINUTES", "15")
    monkeypatch.setenv("CHECK_EVERY", "5")
    clock = {"now": 0.0}
    monkeypatch.setattr(watch.time, "monotonic", lambda: clock["now"])
    monkeypatch.setattr(watch.time, "sleep", lambda s: clock.update(now=clock["now"] + s))
    cli = FakeCli({"me/train": "RUNNING"})
    monkeypatch.setattr(watch, "run", cli)
    watch.main()
    assert cli.status_checks() == 3  # at 0, 5 and 10 minutes; one at 15 would reach the limit
    assert cli.relayed()


def test_watch_stops_as_soon_as_the_notebook_finishes(watch, monkeypatch):
    write_list("me/train\n")
    monkeypatch.setenv("WATCH_MINUTES", "50")
    states = iter(["RUNNING", "RUNNING", "COMPLETE"])
    cli = FakeCli({"me/train": "RUNNING"})

    def advancing(*cmd):
        if cmd[:3] == ("kaggle", "kernels", "status"):
            cli.statuses["me/train"] = next(states)
        return cli(*cmd)

    monkeypatch.setattr(watch.time, "sleep", lambda s: None)
    monkeypatch.setattr(watch, "run", advancing)
    watch.main()
    assert cli.status_checks() == 3 and len(cli.created()) == 1
    assert cli.disabled() and not cli.relayed()
