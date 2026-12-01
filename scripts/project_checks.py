"""A project's own fact checks for its planning documents, read from `.specdev/checks.json`.

The file lists the checks every plan of that project runs while it is written:
{"checks": [{"id": "A", "name": "Schema", "how": "...", "kinds": ["plan", "hld"]}]}, where `kinds` is optional and
defaults to every planning kind. The request records each applicable check's result in `context.checks`:
[{"id": "A", "status": "passed" | "not_applicable" | "failed" | "open", "evidence": "..."}]. A ready document needs
every applicable check passed or not applicable, each with its evidence.
"""
import json
from pathlib import Path

FILE = Path(".specdev") / "checks.json"
RESULT_STATUSES = {"passed", "not_applicable", "failed", "open"}
SETTLED = {"passed", "not_applicable"}


def find(starts):
    for start in starts:
        if start is None:
            continue
        folder = Path(start).resolve()
        folder = folder if folder.is_dir() else folder.parent
        for candidate in [folder, *folder.parents]:
            path = candidate / FILE
            if path.is_file():
                return path
    return None


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    checks = data.get("checks") if isinstance(data, dict) else None
    if not isinstance(checks, list) or not checks:
        raise ValueError(f"{path} needs a nonempty checks list.")
    ids = set()
    for row in checks:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) and row[k].strip() for k in ("id", "name", "how")):
            raise ValueError(f"Each check in {path} needs id, name and how.")
        if row["id"] in ids:
            raise ValueError(f"Check IDs in {path} must be unique: {row['id']}")
        ids.add(row["id"])
        kinds = row.get("kinds")
        if kinds is not None and (not isinstance(kinds, list) or not all(isinstance(k, str) and k for k in kinds)):
            raise ValueError(f"Check {row['id']} in {path} needs kinds as a list of document kinds.")
    return checks


def applicable(checks, kind):
    return [row for row in checks if row.get("kinds") is None or kind in row["kinds"]]


def errors(checks, results, kind, status):
    wanted = {row["id"]: row for row in applicable(checks, kind)}
    if results is None:
        results = []
    if not isinstance(results, list):
        return ["context.checks must be a list of check results."]
    problems, seen = [], {}
    for row in results:
        if not isinstance(row, dict) or set(row) != {"id", "status", "evidence"} or row.get("status") not in RESULT_STATUSES \
                or not isinstance(row.get("evidence"), str):
            problems.append("Each check result needs id, status (passed, not_applicable, failed or open) and evidence.")
            continue
        if row["id"] not in wanted:
            problems.append(f"Check result {row['id']} names no check of the project that applies to {kind}.")
            continue
        seen[row["id"]] = row
    if status != "ready":
        return problems
    for check_id, check in wanted.items():
        row = seen.get(check_id)
        if row is None:
            problems.append(f"Project check {check_id} ({check['name']}) has no recorded result, so the document can't be ready.")
        elif row["status"] not in SETTLED:
            problems.append(f"Project check {check_id} ({check['name']}) is {row['status']}, so the document can't be ready.")
        elif not row["evidence"].strip():
            problems.append(f"Project check {check_id} ({check['name']}) needs the command and result that settled it.")
    return problems
