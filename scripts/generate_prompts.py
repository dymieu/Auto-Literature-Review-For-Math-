#!/usr/bin/env python3
"""Generate profile-specific task and validator prompts for liter_review."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProfileSpec:
    name: str
    expected_task_count: int
    task_definitions: str
    output_dir: str
    validators: dict[str, tuple[str, str]]


PROFILE_SPECS = {
    "lite": ProfileSpec(
        name="lite",
        expected_task_count=8,
        task_definitions="task_definitions_lite.md",
        output_dir="prompts_lite",
        validators={},
    ),
    "pro": ProfileSpec(
        name="pro",
        expected_task_count=16,
        task_definitions="task_definitions_pro.md",
        output_dir="prompts_pro",
        validators={},
    ),
    "max": ProfileSpec(
        name="max",
        expected_task_count=35,
        task_definitions="task_definitions_max.md",
        output_dir="prompts_max",
        validators={
            "T003": ("sorting_semantic", "sorting_semantic.md"),
            "T024": ("review_revision", "review_revision.md"),
            "T024b": ("math_revision", "math_revision.md"),
            "T028": ("cn_latex_polish", "cn_latex_polish.md"),
            "T030": ("en_latex_polish", "en_latex_polish.md"),
        },
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile",
        choices=["lite", "pro", "max", "all"],
        default="all",
        help="Generate prompts for one profile or all profiles (default: all).",
    )
    return parser.parse_args()


def parse_task_definitions(filepath: Path) -> list[dict[str, object]]:
    text = filepath.read_text(encoding="utf-8")
    task_pattern = re.compile(r"^### (T\d+[a-z]?):", re.MULTILINE)
    splits = list(task_pattern.split(text))

    tasks: list[dict[str, object]] = []
    for index in range(1, len(splits), 2):
        task_id = splits[index].strip()
        body = splits[index + 1] if index + 1 < len(splits) else ""
        tasks.append(
            {
                "task_id": task_id,
                "description": extract_field(body, "描述"),
                "priority": extract_field(body, "优先级") or "high",
                "read_targets": extract_list_field(body, "读取"),
                "write_targets": extract_list_field(body, "写入"),
                "dependencies": extract_list_field(body, "依赖"),
            }
        )
    return tasks


def extract_field(body: str, field_name: str) -> str:
    pattern = re.compile(rf"- \*\*{field_name}\*\*:\s*(.*?)(?=\n- \*\*|\Z)", re.DOTALL)
    match = pattern.search(body)
    return match.group(1).strip() if match else ""


def extract_list_field(body: str, field_name: str) -> list[str]:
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


def task_number(task_id: str) -> int:
    match = re.match(r"T(\d+)", task_id)
    if not match:
        raise ValueError(f"invalid task id: {task_id}")
    return int(match.group(1))


def module_paths_for_task(
    profile: str,
    task_id: str,
    refs_dir: Path,
) -> list[Path]:
    module_dir = refs_dir / "prompt_modules"
    profile_dir = refs_dir / "prompt_profiles"
    number = task_number(task_id)

    paths = [
        module_dir / "core_runtime.md",
        profile_dir / f"{profile}.md",
    ]

    if profile == "lite":
        if task_id == "T001":
            names = ["search_arxiv.md", "literature_db.md"]
        elif task_id == "T002":
            names = ["search_arxiv.md", "literature_db.md", "pdf_extract.md"]
        elif task_id in {"T003", "T004"}:
            names = ["batch_read_note.md"]
        elif task_id == "T005":
            names = [
                "analysis_methods_history.md",
                "analysis_research_gap.md",
                "literature_db.md",
                "citation_keys.md",
                "references_output.md",
            ]
        elif task_id == "T006":
            names = [
                "review_part_writing.md",
                "review_merge.md",
                "segmented_io.md",
                "chunked_large_write.md",
                "final_consistency_pass.md",
            ]
        elif task_id == "T007":
            names = [
                "latex_conversion.md",
                "citation_keys.md",
                "citation_audit.md",
                "latex_compile.md",
                "segmented_io.md",
            ]
        elif task_id == "T008":
            names = [
                "cn_latex_polish.md",
                "citation_audit.md",
                "latex_compile.md",
                "segmented_io.md",
                "final_consistency_pass.md",
            ]
        else:
            names = []
    elif profile == "pro":
        if task_id == "T001":
            names = ["search_arxiv.md", "literature_db.md"]
        elif task_id == "T002":
            names = ["search_arxiv.md", "literature_db.md", "pdf_extract.md"]
        elif task_id in {"T003", "T004", "T005", "T006", "T007"}:
            names = ["deep_read_note.md"]
        elif task_id in {"T008", "T009", "T010"}:
            names = ["batch_read_note.md"]
        elif task_id == "T011":
            names = ["analysis_methods_history.md"]
        elif task_id == "T012":
            names = ["analysis_research_gap.md"]
        elif task_id == "T013":
            names = ["literature_db.md", "citation_keys.md", "references_output.md"]
        elif task_id == "T014":
            names = [
                "review_part_writing.md",
                "review_merge.md",
                "segmented_io.md",
                "chunked_large_write.md",
                "final_consistency_pass.md",
            ]
        elif task_id == "T015":
            names = [
                "latex_conversion.md",
                "citation_keys.md",
                "citation_audit.md",
                "latex_compile.md",
                "segmented_io.md",
            ]
        elif task_id == "T016":
            names = [
                "cn_latex_polish.md",
                "citation_audit.md",
                "latex_compile.md",
                "segmented_io.md",
                "final_consistency_pass.md",
            ]
        else:
            names = []
    elif profile == "max":
        if task_id in {"T001", "T002", "T003", "T004"}:
            names = ["search_arxiv.md", "literature_db.md"]
        elif task_id == "T004b":
            names = ["pdf_extract.md"]
        elif 5 <= number <= 14:
            names = ["deep_read_note.md"]
        elif 15 <= number <= 19:
            names = ["batch_read_note.md"]
        elif task_id == "T020":
            names = ["analysis_methods_history.md"]
        elif task_id == "T021":
            names = ["analysis_research_gap.md"]
        elif task_id == "T022":
            names = ["literature_db.md", "citation_keys.md", "references_output.md"]
        elif task_id in {"T023a", "T023b", "T023c"}:
            names = ["review_part_writing.md", "segmented_io.md"]
        elif task_id == "T023d":
            names = ["review_merge.md", "segmented_io.md", "chunked_large_write.md", "final_consistency_pass.md"]
        elif task_id == "T024":
            names = ["review_revision.md", "segmented_io.md"]
        elif task_id == "T024b":
            names = ["math_revision.md", "segmented_io.md"]
        elif task_id == "T026":
            names = ["latex_conversion.md", "citation_keys.md", "segmented_io.md"]
        elif task_id == "T027":
            names = ["citation_keys.md", "citation_audit.md", "chunked_large_write.md", "final_consistency_pass.md"]
        elif task_id == "T028":
            names = ["cn_latex_polish.md", "segmented_io.md"]
        elif task_id == "T029":
            names = ["en_translation.md", "segmented_io.md", "chunked_large_write.md", "final_consistency_pass.md"]
        elif task_id == "T030":
            names = ["en_latex_polish.md", "segmented_io.md"]
        elif task_id == "T031":
            names = ["latex_compile.md"]
        else:
            names = []
    else:
        raise KeyError(f"unknown profile: {profile}")

    paths.extend(module_dir / name for name in names)
    return paths


def load_paths(paths: list[Path]) -> str:
    chunks: list[str] = []
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(path)
        chunks.append(path.read_text(encoding="utf-8").strip())
    return "\n\n".join(chunk for chunk in chunks if chunk)


def generate_task_prompt(task: dict[str, object], template: str, task_context: str) -> str:
    mapping = {
        "{task_id}": str(task["task_id"]),
        "{description}": str(task["description"]),
        "{priority}": str(task["priority"]),
        "{read_targets}": str(task["read_targets"]),
        "{write_targets}": str(task["write_targets"]),
        "{task_context}": task_context,
    }
    rendered = template
    for key, value in mapping.items():
        rendered = rendered.replace(key, value)
    return rendered


def generate_validator_prompt(
    task: dict[str, object],
    profile_name: str,
    validator_rules: str,
    template: str,
) -> str:
    checklist = "\n".join(f"- [ ] {target}" for target in task["write_targets"])
    mapping = {
        "{task_id}": str(task["task_id"]),
        "{description}": str(task["description"]),
        "{write_targets}": str(task["write_targets"]),
        "{write_targets_checklist}": checklist,
        "{validator_profile}": profile_name,
        "{validator_rules}": validator_rules,
    }
    rendered = template
    for key, value in mapping.items():
        rendered = rendered.replace(key, value)
    return rendered


def generate_for_profile(skill_dir: Path, spec: ProfileSpec) -> tuple[int, int]:
    refs_dir = skill_dir / "references"
    validator_dir = refs_dir / "validator_profiles"

    required_files = [
        refs_dir / spec.task_definitions,
        refs_dir / "task_prompt_template.md",
        refs_dir / "validator_prompt_template.md",
        refs_dir / "prompt_modules" / "core_runtime.md",
        refs_dir / "prompt_profiles" / f"{spec.name}.md",
    ]
    missing = [path for path in required_files if not path.exists()]
    if missing:
        for path in missing:
            print(f"Error: reference file not found: {path}", file=sys.stderr)
        raise SystemExit(1)

    task_template = (refs_dir / "task_prompt_template.md").read_text(encoding="utf-8")
    validator_template = (refs_dir / "validator_prompt_template.md").read_text(encoding="utf-8")
    tasks = parse_task_definitions(refs_dir / spec.task_definitions)

    if len(tasks) != spec.expected_task_count:
        print(
            f"Error: profile {spec.name} expected {spec.expected_task_count} tasks, parsed {len(tasks)}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    output_dir = skill_dir / spec.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    for stale in output_dir.glob("*_prompt.md"):
        stale.unlink()
    for stale in output_dir.glob("*_validator.md"):
        stale.unlink()

    task_count = 0
    validator_count = 0

    for task in tasks:
        task_id = str(task["task_id"])
        context = load_paths(module_paths_for_task(spec.name, task_id, refs_dir))
        task_prompt = generate_task_prompt(task, task_template, context)
        (output_dir / f"{task_id}_prompt.md").write_text(task_prompt, encoding="utf-8")
        task_count += 1

        if task_id in spec.validators:
            profile_name, validator_filename = spec.validators[task_id]
            rules = load_paths([validator_dir / validator_filename])
            validator_prompt = generate_validator_prompt(task, profile_name, rules, validator_template)
            (output_dir / f"{task_id}_validator.md").write_text(validator_prompt, encoding="utf-8")
            validator_count += 1

    expected_validator_count = len(spec.validators)
    if validator_count != expected_validator_count:
        print(
            f"Error: profile {spec.name} expected {expected_validator_count} validators, got {validator_count}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    empty_files = [path.name for path in sorted(output_dir.iterdir()) if path.stat().st_size == 0]
    if empty_files:
        print(f"Warning: profile {spec.name} has empty files: {empty_files}", file=sys.stderr)

    print(
        f"[{spec.name}] Generated {task_count} task prompts and {validator_count} validator prompts -> {output_dir}"
    )
    return task_count, validator_count


def main() -> None:
    args = parse_args()
    skill_dir = Path(__file__).resolve().parent.parent

    profiles = PROFILE_SPECS.values() if args.profile == "all" else [PROFILE_SPECS[args.profile]]
    total_tasks = 0
    total_validators = 0
    for spec in profiles:
        task_count, validator_count = generate_for_profile(skill_dir, spec)
        total_tasks += task_count
        total_validators += validator_count

    print(
        f"Done. Generated {total_tasks} task prompts and {total_validators} validator prompts across {len(list(profiles))} profile(s)."
    )


if __name__ == "__main__":
    main()
