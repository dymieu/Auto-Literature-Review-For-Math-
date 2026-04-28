#!/usr/bin/env python3
"""Manage research_tasks.json for liter_review orchestration."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ALLOWED_STATUSES = {"pending", "in_progress", "completed", "failed", "skipped"}
REQUIRED_FIELDS = {
    "task_id",
    "status",
    "attempts",
    "max_attempts",
    "dependencies",
    "last_error",
    "last_validator_reason",
    "updated_at",
}


def timestamp_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_task_definitions(task_definitions: Path) -> list[dict[str, Any]]:
    text = task_definitions.read_text(encoding="utf-8")
    task_pattern = r"^### (T\d+[a-z]?):"
    import re

    splits = re.split(task_pattern, text, flags=re.MULTILINE)
    tasks: list[dict[str, Any]] = []
    for index in range(1, len(splits), 2):
        task_id = splits[index].strip()
        body = splits[index + 1] if index + 1 < len(splits) else ""
        dependencies = extract_list_field(body, "依赖")
        tasks.append({"task_id": task_id, "dependencies": dependencies})
    return tasks


def extract_list_field(body: str, field_name: str) -> list[str]:
    import re

    pattern = re.compile(rf"- \*\*{field_name}\*\*:\s*(\[.*?\])", re.DOTALL)
    match = pattern.search(body)
    if not match:
        return []
    raw = match.group(1).strip()
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, list) else []
    except json.JSONDecodeError:
        inner = raw.strip("[]")
        return [part.strip().strip('"').strip("'") for part in inner.split(",") if part.strip()]


def atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        backup = path.with_suffix(path.suffix + ".bak")
        shutil.copy2(path, backup)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_name = handle.name
    Path(temp_name).replace(path)


def load_tasks(tasks_file: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(tasks_file.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"failed to parse {tasks_file}: {exc}") from exc
    if not isinstance(data, list):
        raise ValueError("research_tasks.json must be a JSON list")
    return data


def find_task(tasks: list[dict[str, Any]], task_id: str) -> dict[str, Any]:
    for task in tasks:
        if task.get("task_id") == task_id:
            return task
    raise KeyError(f"task not found: {task_id}")


def validate_tasks_payload(
    tasks: list[dict[str, Any]],
    expected_count: int | None = None,
    task_definitions: list[dict[str, Any]] | None = None,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if expected_count is not None and len(tasks) != expected_count:
        errors.append(f"expected {expected_count} tasks, found {len(tasks)}")

    ids = [task.get("task_id") for task in tasks]
    duplicate_ids = sorted({task_id for task_id in ids if task_id and ids.count(task_id) > 1})
    if duplicate_ids:
        errors.append(f"duplicate task ids: {duplicate_ids}")

    for task in tasks:
        task_id = task.get("task_id", "<missing>")
        missing_fields = sorted(REQUIRED_FIELDS - set(task.keys()))
        if missing_fields:
            errors.append(f"{task_id} missing fields: {missing_fields}")
            continue
        if task["status"] not in ALLOWED_STATUSES:
            errors.append(f"{task_id} has invalid status: {task['status']}")
        if not isinstance(task["attempts"], int) or task["attempts"] < 0:
            errors.append(f"{task_id} has invalid attempts: {task['attempts']}")
        if not isinstance(task["max_attempts"], int) or task["max_attempts"] <= 0:
            errors.append(f"{task_id} has invalid max_attempts: {task['max_attempts']}")
        if not isinstance(task["dependencies"], list) or not all(isinstance(dep, str) for dep in task["dependencies"]):
            errors.append(f"{task_id} dependencies must be a string list")
        if task["updated_at"] is not None and not isinstance(task["updated_at"], str):
            errors.append(f"{task_id} updated_at must be null or string")

    if task_definitions is not None:
        expected_ids = [task["task_id"] for task in task_definitions]
        actual_ids = [task.get("task_id") for task in tasks]
        if actual_ids != expected_ids:
            errors.append("task order or task ids do not match the selected task definitions file")
        expected_dep_map = {task["task_id"]: task["dependencies"] for task in task_definitions}
        for task in tasks:
            task_id = task.get("task_id")
            if task_id in expected_dep_map and task.get("dependencies") != expected_dep_map[task_id]:
                errors.append(f"{task_id} dependencies do not match the selected task definitions file")

    return errors, warnings


def build_summary(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(task.get("status", "unknown") for task in tasks)
    ordered_counts = {status: counts.get(status, 0) for status in ["pending", "in_progress", "completed", "failed", "skipped"]}
    return {
        "total": len(tasks),
        "counts": ordered_counts,
        "completed_task_ids": [task["task_id"] for task in tasks if task.get("status") == "completed"],
        "failed_task_ids": [task["task_id"] for task in tasks if task.get("status") == "failed"],
        "skipped_task_ids": [task["task_id"] for task in tasks if task.get("status") == "skipped"],
    }


def progress_line(task_id: str, status: str, summary: dict[str, Any]) -> str:
    return f"Task {task_id}: {status} ({summary['counts']['completed']}/{summary['total']} done)"


def emit(payload: dict[str, Any], ok: bool = True) -> int:
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if ok else 1


def cmd_init(args: argparse.Namespace) -> int:
    tasks_file = Path(args.tasks_file)
    task_definitions_path = Path(args.task_definitions)
    task_definitions = parse_task_definitions(task_definitions_path)

    if len(task_definitions) != args.expected_count:
        return emit(
            {
                "pass": False,
                "errors": [f"expected {args.expected_count} tasks, found {len(task_definitions)} in task definitions"],
            },
            ok=False,
        )

    payload = [
        {
            "task_id": task["task_id"],
            "status": "pending",
            "attempts": 0,
            "max_attempts": args.max_attempts,
            "dependencies": task["dependencies"],
            "last_error": None,
            "last_validator_reason": None,
            "updated_at": None,
        }
        for task in task_definitions
    ]
    if tasks_file.exists() and not args.force:
        return emit({"pass": False, "errors": [f"{tasks_file} already exists; use --force to overwrite"]}, ok=False)

    atomic_write_json(tasks_file, payload)
    summary = build_summary(payload)
    return emit({"pass": True, "tasks_file": str(tasks_file), "summary": summary})


def cmd_validate(args: argparse.Namespace) -> int:
    tasks_file = Path(args.tasks_file)
    tasks = load_tasks(tasks_file)
    definitions = None
    if args.task_definitions:
        definitions = parse_task_definitions(Path(args.task_definitions))
    errors, warnings = validate_tasks_payload(tasks, args.expected_count, definitions)
    return emit({"pass": not errors, "errors": errors, "warnings": warnings, "summary": build_summary(tasks)}, ok=not errors)


def cmd_summary(args: argparse.Namespace) -> int:
    tasks = load_tasks(Path(args.tasks_file))
    return emit({"pass": True, "summary": build_summary(tasks)})


def cmd_show(args: argparse.Namespace) -> int:
    tasks = load_tasks(Path(args.tasks_file))
    task = find_task(tasks, args.task_id)
    summary = build_summary(tasks)
    return emit({"pass": True, "task": task, "progress": progress_line(task["task_id"], task["status"], summary)})


def update_task_from_args(task: dict[str, Any], args: argparse.Namespace) -> None:
    if getattr(args, "status", None):
        task["status"] = args.status
    if getattr(args, "attempts_delta", None) is not None:
        task["attempts"] += args.attempts_delta
    if getattr(args, "set_attempts", None) is not None:
        task["attempts"] = args.set_attempts
    if getattr(args, "last_error", None) is not None:
        task["last_error"] = args.last_error
    if getattr(args, "clear_last_error", False):
        task["last_error"] = None
    if getattr(args, "last_validator_reason", None) is not None:
        task["last_validator_reason"] = args.last_validator_reason
    if getattr(args, "clear_last_validator_reason", False):
        task["last_validator_reason"] = None
    if getattr(args, "updated_at", None):
        task["updated_at"] = timestamp_now() if args.updated_at == "now" else args.updated_at


def write_and_emit(tasks_file: Path, tasks: list[dict[str, Any]], task: dict[str, Any]) -> int:
    atomic_write_json(tasks_file, tasks)
    summary = build_summary(tasks)
    return emit(
        {
            "pass": True,
            "task": task,
            "summary": summary,
            "progress": progress_line(task["task_id"], task["status"], summary),
        }
    )


def cmd_start_attempt(args: argparse.Namespace) -> int:
    tasks_file = Path(args.tasks_file)
    tasks = load_tasks(tasks_file)
    task = find_task(tasks, args.task_id)
    task["status"] = "in_progress"
    task["attempts"] += 1
    task["last_error"] = None
    task["updated_at"] = timestamp_now() if args.updated_at == "now" else args.updated_at
    return write_and_emit(tasks_file, tasks, task)


def cmd_update(args: argparse.Namespace) -> int:
    tasks_file = Path(args.tasks_file)
    tasks = load_tasks(tasks_file)
    task = find_task(tasks, args.task_id)
    update_task_from_args(task, args)
    return write_and_emit(tasks_file, tasks, task)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage research_tasks.json")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="initialize research_tasks.json")
    init_parser.add_argument("--task-definitions", required=True)
    init_parser.add_argument("--tasks-file", required=True)
    init_parser.add_argument("--expected-count", type=int, default=35)
    init_parser.add_argument("--max-attempts", type=int, default=3)
    init_parser.add_argument("--force", action="store_true")
    init_parser.set_defaults(func=cmd_init)

    validate_parser = subparsers.add_parser("validate", help="validate research_tasks.json structure")
    validate_parser.add_argument("--tasks-file", required=True)
    validate_parser.add_argument("--task-definitions")
    validate_parser.add_argument("--expected-count", type=int, default=35)
    validate_parser.set_defaults(func=cmd_validate)

    summary_parser = subparsers.add_parser("summary", help="print progress summary")
    summary_parser.add_argument("--tasks-file", required=True)
    summary_parser.set_defaults(func=cmd_summary)

    show_parser = subparsers.add_parser("show", help="show one task")
    show_parser.add_argument("--tasks-file", required=True)
    show_parser.add_argument("--task-id", required=True)
    show_parser.set_defaults(func=cmd_show)

    start_parser = subparsers.add_parser("start-attempt", help="mark a task in progress and increment attempts")
    start_parser.add_argument("--tasks-file", required=True)
    start_parser.add_argument("--task-id", required=True)
    start_parser.add_argument("--updated-at", default="now")
    start_parser.set_defaults(func=cmd_start_attempt)

    update_parser = subparsers.add_parser("update", help="generic state update")
    update_parser.add_argument("--tasks-file", required=True)
    update_parser.add_argument("--task-id", required=True)
    update_parser.add_argument("--status", choices=sorted(ALLOWED_STATUSES))
    update_parser.add_argument("--attempts-delta", type=int)
    update_parser.add_argument("--set-attempts", type=int)
    update_parser.add_argument("--last-error")
    update_parser.add_argument("--clear-last-error", action="store_true")
    update_parser.add_argument("--last-validator-reason")
    update_parser.add_argument("--clear-last-validator-reason", action="store_true")
    update_parser.add_argument("--updated-at", default="now")
    update_parser.set_defaults(func=cmd_update)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        return emit({"pass": False, "errors": [str(exc)]}, ok=False)
    except KeyError as exc:
        return emit({"pass": False, "errors": [str(exc)]}, ok=False)
    except ValueError as exc:
        return emit({"pass": False, "errors": [str(exc)]}, ok=False)


if __name__ == "__main__":
    sys.exit(main())
