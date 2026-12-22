"""Tests for scripts/check_pr.py: a pull request must be well described, and the description must be true."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_pr", ROOT / "scripts" / "check_pr.py")
check_pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_pr)

GOOD_BODY = """## What changes for the user

The email now lists the score lines of every fold, so you can judge a run without opening Kaggle at all.

## Why

Users asked to see fold scores directly in the email.

## How I tested it

Added a case to `tests/test_watch.py` with a fake log and ran pytest, ruff and shellcheck locally.

- [x] No key or token can be printed or logged
"""


def run(title="feat: show fold scores in the email", body=GOOD_BODY,
        changed=("scripts/watch.py", "tests/test_watch.py"), added=()):
    return check_pr.problems(title, body, list(changed), list(added), root=ROOT)


def test_a_good_pull_request_passes():
    assert run() == []


@pytest.mark.parametrize("title", ["show fold scores", "feature: show fold scores now", "fix: typo"])
def test_title_must_have_a_known_type_and_a_real_summary(title):
    assert any("title" in p for p in run(title=title))


def test_empty_or_short_sections_are_refused():
    body = GOOD_BODY.replace("Users asked to see fold scores directly in the email.", "<!-- why? -->")
    assert any("'## Why'" in p for p in run(body=body))


def test_missing_section_is_refused():
    body = GOOD_BODY.replace("## How I tested it", "## Notes")
    assert any("How I tested it" in p for p in run(body=body))


def test_docs_title_cannot_hide_a_code_change():
    found = run(title="docs: clarify the setup steps for users", changed=("README.md", "scripts/watch.py"))
    assert any("not documentation: scripts/watch.py" in p for p in found)


def test_docs_only_change_passes_without_tests():
    body = GOOD_BODY.replace("Added a case to `tests/test_watch.py` with a fake log and ran",
                             "Read the rendered page on GitHub and ran")
    assert run(title="docs: clarify the setup steps for users", body=body, changed=("README.md",)) == []


def test_code_change_without_tests_is_refused():
    body = GOOD_BODY.replace("`tests/test_watch.py`", "the tests")
    found = run(body=body, changed=("scripts/watch.py",))
    assert any("no file in tests/" in p for p in found)


def test_claimed_test_file_must_be_in_the_diff():
    found = run(changed=("scripts/watch.py", "tests/test_check_pr.py"))
    assert any("`tests/test_watch.py` was tested or changed" in p for p in found)


def test_named_file_must_exist():
    body = GOOD_BODY.replace("`tests/test_watch.py`", "`tests/test_missing.py`")
    found = run(body=body, changed=("scripts/watch.py", "tests/test_missing.py"))
    assert any("does not exist" in p for p in found)


def test_secret_box_must_be_ticked():
    body = GOOD_BODY.replace("- [x] No key", "- [ ] No key")
    assert any("No key or token" in p for p in run(body=body))


LEAKS = ['echo "$KAGGLE_API_TOKEN"', "set -x", 'print(f"token={token}")', "cat ~/.kaggle/kaggle.json"]


@pytest.mark.parametrize("line", LEAKS)
def test_added_line_that_could_print_a_secret_is_refused(line):
    assert any("could print a secret" in p for p in run(added=(line,)))


def test_the_empty_template_is_refused_in_every_section():
    template = (ROOT / ".github" / "pull_request_template.md").read_text()
    found = run(body=template)
    for name in ("What changes for the user", "Why", "How I tested it"):
        assert any(f"'## {name}'" in p for p in found)


def test_docs_folder_counts_as_documentation():
    body = GOOD_BODY.replace("Added a case to `tests/test_watch.py` with a fake log and ran",
                             "Opened the rendered README on GitHub and ran")
    changed = ("README.md", "docs/flow.svg", "docs/make_assets.py")
    assert run(title="docs: animated demo of how it works", body=body, changed=changed) == []
