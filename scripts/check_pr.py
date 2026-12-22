"""Checks that a pull request is well described and that its description matches what it really changes.

Run by .github/workflows/pr.yml. Reads PR_TITLE, PR_BODY and the list of changed files (one per line on stdin, or
CHANGED_FILES), and the added lines of the diff (ADDED_LINES_FILE). Prints every problem and exits 1 if there is one.
"""
import os
import re
import sys
from pathlib import Path

TYPES = {"feat", "fix", "docs", "test", "ci", "chore", "refactor", "perf"}
SECTIONS = ("What changes for the user", "Why", "How I tested it")
MIN_WORDS = {"What changes for the user": 12, "Why": 6, "How I tested it": 6}
DOC_FILES = re.compile(r"(\.md$|^LICENSE$|^docs/|^\.github/ISSUE_TEMPLATE/|^\.github/pull_request_template\.md$)")
CI_FILES = re.compile(r"^(\.github/workflows/|pyproject\.toml$)")
CODE_FILES = re.compile(r"^(scripts/[^/]+\.py|setup\.sh)$")
PLACEHOLDER = re.compile(r"^\s*(<!--.*?-->|todo|tbd|n/?a|none|-|\.)?\s*$", re.I | re.S)
SECRET_LEAK = re.compile(
    r"(set\s+-x|echo\s+.*\$\{?(KAGGLE_|GH_TOKEN|GITHUB_TOKEN)"
    r"|print\(.*(token|KAGGLE_|credentials).*\)|cat\s+.*\.kaggle)", re.I)


def sections(body):
    """Text under each '## Heading' of the body, without HTML comments."""
    body = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    parts = re.split(r"^##\s+(.+?)\s*$", body, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def checked(text, label):
    return re.search(r"^\s*-\s*\[[xX]\]\s*" + re.escape(label), text, re.M) is not None


def title_problems(title):
    m = re.match(r"^(\w+)(\([\w.-]+\))?!?: (.{10,})$", title.strip())
    if m and m.group(1) in TYPES:
        return m.group(1), []
    return None, [f"title must look like 'type: what it does' with a type among {sorted(TYPES)} "
                  "and at least 10 characters after the colon"]


def section_problems(parts):
    found = []
    for name in SECTIONS:
        text = re.sub(r"^\s*-\s*\[[ xX]\].*$", "", parts.get(name, ""), flags=re.M).strip()  # checkboxes are not prose
        if PLACEHOLDER.match(text) or len(re.findall(r"\w+", text)) < MIN_WORDS[name]:
            found.append(f"section '## {name}' must explain the change in at least {MIN_WORDS[name]} words")
    return found


def scope_problems(kind, changed):
    """The type in the title must match the files that really changed, and code changes need tests."""
    allowed = {"docs": (DOC_FILES.search, "documentation"), "test": (re.compile(r"^tests/").search, "tests"),
               "ci": (CI_FILES.search, "CI configuration")}
    found = []
    if kind in allowed:
        ok, what = allowed[kind]
        if bad := [f for f in changed if not ok(f)]:
            found.append(f"the title says '{kind}' but these files are not {what}: {', '.join(bad)}")
    code = [f for f in changed if CODE_FILES.search(f)]
    if code and not any(f.startswith("tests/") for f in changed):
        found.append(f"{', '.join(code)} changed but no file in tests/ did: add or update a test")
    return found


def claim_problems(body, parts, changed, root):
    """Every file the description names must exist, and a test it claims to add or update must be in the diff."""
    found = []
    for path in sorted(set(re.findall(r"`([\w./-]+\.(?:py|sh|yml|yaml|md|toml|txt))`", body))):
        if not (root / path).exists():
            found.append(f"the description names `{path}`, which does not exist in this branch")
    tested = parts.get("How I tested it", "") + parts.get("What changes for the user", "")
    for path in re.findall(r"`(tests/[\w./-]+\.py)`", tested):
        if path not in changed:
            found.append(f"the description says `{path}` was tested or changed, "
                         "but it is not part of this pull request")
    return found


def secret_problems(body, added_lines):
    found = []
    if not checked(body, "No key or token can be printed or logged"):
        found.append("tick '- [x] No key or token can be printed or logged' after checking it")
    found += [f"this added line could print a secret: {line.strip()[:120]}"
              for line in added_lines if SECRET_LEAK.search(line)]
    return found


def problems(title, body, changed, added_lines, root=Path(".")):
    body = body or ""
    kind, found = title_problems(title)
    parts = sections(body)
    return (found + section_problems(parts) + scope_problems(kind, changed)
            + claim_problems(body, parts, changed, root) + secret_problems(body, added_lines))


def main():
    raw = os.environ.get("CHANGED_FILES") or sys.stdin.read()
    changed = [line.strip() for line in raw.splitlines() if line.strip()]
    added_file = os.environ.get("ADDED_LINES_FILE")
    added = Path(added_file).read_text(errors="replace").splitlines() if added_file else []
    found = problems(os.environ.get("PR_TITLE", ""), os.environ.get("PR_BODY", ""), changed, added)
    for p in found:
        print(f"::error::{p}")
    if found:
        sys.exit(1)
    print(f"pull request description matches its {len(changed)} changed files")


if __name__ == "__main__":
    main()
