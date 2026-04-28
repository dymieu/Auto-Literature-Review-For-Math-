#!/usr/bin/env python3
"""Deterministic checks for the liter_review max workflow."""

from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path
from typing import Any


DEPENDENCY_LABEL = "\u4f9d\u8d56"
BASIC_LITERATURE_FIELDS = [
    "arxiv_id",
    "arxiv_url",
    "pdf_url",
    "title",
    "authors",
    "abstract",
    "categories",
    "primary_category",
    "published_date",
    "updated_date",
]


def emit(payload: dict[str, Any]) -> int:
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload.get("pass") else 1


def parse_task_graph(definitions_path: Path) -> tuple[list[str], dict[str, list[str]], list[str]]:
    task_ids: list[str] = []
    dependencies: dict[str, list[str]] = {}
    errors: list[str] = []
    current: str | None = None

    for line_no, line in enumerate(definitions_path.read_text(encoding="utf-8").splitlines(), 1):
        match = re.match(r"^### (T\d+[a-z]?):", line)
        if match:
            current = match.group(1)
            task_ids.append(current)
            dependencies[current] = []
            continue

        if current and DEPENDENCY_LABEL in line:
            raw = line.split(":", 1)[-1].strip()
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError as exc:
                errors.append(f"line {line_no}: invalid dependency JSON for {current}: {exc}")
                continue
            if not isinstance(parsed, list) or not all(isinstance(item, str) for item in parsed):
                errors.append(f"line {line_no}: dependencies for {current} must be a string list")
                continue
            dependencies[current] = parsed

    return task_ids, dependencies, errors


def has_cycle(task_ids: list[str], dependencies: dict[str, list[str]]) -> bool:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str) -> bool:
        if task_id in visiting:
            return True
        if task_id in visited:
            return False
        visiting.add(task_id)
        for dep in dependencies.get(task_id, []):
            if dep in dependencies and visit(dep):
                return True
        visiting.remove(task_id)
        visited.add(task_id)
        return False

    return any(visit(task_id) for task_id in task_ids)


def check_graph(args: argparse.Namespace) -> int:
    definitions_path = Path(args.task_definitions)
    errors: list[str] = []

    if not definitions_path.exists():
        return emit({"pass": False, "errors": [f"missing task definitions: {definitions_path}"]})

    task_ids, dependencies, parse_errors = parse_task_graph(definitions_path)
    errors.extend(parse_errors)

    if len(task_ids) != args.expected_count:
        errors.append(f"expected {args.expected_count} tasks, found {len(task_ids)}")

    duplicates = sorted({task_id for task_id in task_ids if task_ids.count(task_id) > 1})
    if duplicates:
        errors.append(f"duplicate task ids: {duplicates}")

    known = set(task_ids)
    for task_id, deps in dependencies.items():
        if task_id in deps:
            errors.append(f"{task_id} depends on itself")
        missing = [dep for dep in deps if dep not in known]
        if missing:
            errors.append(f"{task_id} has unknown dependencies: {missing}")

    if has_cycle(task_ids, dependencies):
        errors.append("dependency graph contains a cycle")

    return emit({"pass": not errors, "task_count": len(task_ids), "errors": errors, "warnings": []})


def resolve_targets(project_dir: Path, target: str) -> list[Path]:
    pattern = str(project_dir / target)
    if any(char in target for char in "*?[]" ):
        return [Path(item) for item in glob.glob(pattern)]
    return [project_dir / target]


def relative(path: Path, project_dir: Path) -> str:
    return str(path.relative_to(project_dir))


def check_history(project_dir: Path, task_id: str, errors: list[str]) -> None:
    matches = sorted((project_dir / "history").glob(f"{task_id}_iteration_*.md"))
    if not matches:
        errors.append(f"missing history file: history/{task_id}_iteration_*.md")
        return
    history_path = matches[-1]
    if history_path.stat().st_size == 0:
        errors.append(f"empty history file: {relative(history_path, project_dir)}")
        return
    text = history_path.read_text(encoding="utf-8", errors="ignore")
    if f"# {task_id}" not in text or "## " not in text:
        errors.append(f"history file lacks basic structure: {relative(history_path, project_dir)}")


def check_json_file(path: Path, project_dir: Path, errors: list[str]) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"invalid JSON {relative(path, project_dir)}: {exc}")
        return None


def read_text(path: Path, project_dir: Path, errors: list[str]) -> str:
    if not path.exists():
        errors.append(f"missing target: {relative(path, project_dir)}")
        return ""
    if path.stat().st_size == 0:
        errors.append(f"empty target: {relative(path, project_dir)}")
        return ""
    return path.read_text(encoding="utf-8", errors="ignore")


def ensure_fields(record: dict[str, Any], fields: list[str], label: str, errors: list[str]) -> None:
    missing = [field for field in fields if field not in record or record[field] in ("", None, [])]
    if missing:
        errors.append(f"{label} missing fields: {missing}")


def ensure_contains(text: str, needles: list[str], label: str, errors: list[str]) -> None:
    missing = [needle for needle in needles if needle not in text]
    if missing:
        errors.append(f"{label} missing required markers: {missing}")


def normalize_source_types(value: Any) -> set[str]:
    if isinstance(value, str):
        return {value}
    if isinstance(value, list):
        return {str(item) for item in value}
    return set()


def adjusted_score(record: dict[str, Any]) -> float:
    try:
        base = float(record.get("relevance_score", 0))
    except (TypeError, ValueError):
        base = -1.0
    source_types = normalize_source_types(record.get("source_type"))
    bonus = 2.0 if "theory" in source_types else 0.0
    return base + bonus


def ranked_records(data: Any) -> list[dict[str, Any]]:
    if not isinstance(data, list):
        return []
    records = [item for item in data if isinstance(item, dict) and isinstance(item.get("rank"), int)]
    return sorted(records, key=lambda item: item["rank"])


def check_literature_db_common(data: Any, errors: list[str]) -> list[dict[str, Any]]:
    if not isinstance(data, list):
        errors.append("data/literature_db.json must be a JSON list")
        return []
    records = [item for item in data if isinstance(item, dict)]
    ids = [item.get("arxiv_id") for item in records]
    duplicate_ids = sorted({item for item in ids if item and ids.count(item) > 1})
    if duplicate_ids:
        errors.append(f"duplicate arxiv_id entries: {duplicate_ids}")
    return records


def check_search_records(records: list[dict[str, Any]], expected_source: str, minimum: int, errors: list[str]) -> None:
    filtered = [record for record in records if expected_source in normalize_source_types(record.get("source_type"))]
    if len(filtered) < minimum:
        errors.append(f"expected at least {minimum} '{expected_source}' records, found {len(filtered)}")
    for index, record in enumerate(filtered[:minimum], 1):
        ensure_fields(record, BASIC_LITERATURE_FIELDS + ["keywords", "relevance_score", "source_type"], f"{expected_source} record #{index}", errors)


def check_ranked_selection(records: list[dict[str, Any]], errors: list[str]) -> None:
    ranked = ranked_records(records)
    if len(ranked) != 30:
        errors.append(f"expected 30 ranked records, found {len(ranked)}")
        return
    expected_ranks = list(range(1, 31))
    actual_ranks = [record["rank"] for record in ranked]
    if actual_ranks != expected_ranks:
        errors.append(f"rank sequence must be 1..30, got {actual_ranks}")
    for index, record in enumerate(ranked, 1):
        ensure_fields(record, BASIC_LITERATURE_FIELDS + ["keywords", "relevance_score", "rank"], f"ranked record #{index}", errors)
    scores = [adjusted_score(record) for record in ranked]
    if scores != sorted(scores, reverse=True):
        errors.append("ranked records are not sorted by adjusted relevance score in descending order")


def check_ranked_selection_with_count(records: list[dict[str, Any]], expected_count: int, errors: list[str]) -> list[dict[str, Any]]:
    ranked = ranked_records(records)
    if len(ranked) != expected_count:
        errors.append(f"expected {expected_count} ranked records, found {len(ranked)}")
        return ranked
    expected_ranks = list(range(1, expected_count + 1))
    actual_ranks = [record["rank"] for record in ranked]
    if actual_ranks != expected_ranks:
        errors.append(f"rank sequence must be 1..{expected_count}, got {actual_ranks}")
    for index, record in enumerate(ranked, 1):
        ensure_fields(
            record,
            BASIC_LITERATURE_FIELDS + ["keywords", "relevance_score", "rank"],
            f"ranked record #{index}",
            errors,
        )
    return ranked


def check_t004_mapping(project_dir: Path, records: list[dict[str, Any]], errors: list[str]) -> None:
    ranked = ranked_records(records)
    for record in ranked:
        rank = record["rank"]
        expected_rel = f"notes/papers/{rank:03d}.pdf"
        pdf_local_path = record.get("pdf_local_path")
        if pdf_local_path != expected_rel:
            errors.append(f"rank {rank} has pdf_local_path={pdf_local_path!r}, expected {expected_rel!r}")
        pdf_path = project_dir / expected_rel
        if not pdf_path.exists() or pdf_path.stat().st_size <= 0:
            errors.append(f"missing or empty ranked PDF: {expected_rel}")


def check_ranked_pdf_mapping(project_dir: Path, ranked: list[dict[str, Any]], errors: list[str]) -> None:
    for record in ranked:
        rank = record["rank"]
        expected_rel = f"notes/papers/{rank:03d}.pdf"
        pdf_local_path = record.get("pdf_local_path")
        if pdf_local_path != expected_rel:
            errors.append(f"rank {rank} has pdf_local_path={pdf_local_path!r}, expected {expected_rel!r}")
        pdf_path = project_dir / expected_rel
        if not pdf_path.exists() or pdf_path.stat().st_size <= 0:
            errors.append(f"missing or empty ranked PDF: {expected_rel}")


def check_pdf_extract(project_dir: Path, checks: dict[str, Any], errors: list[str], warnings: list[str]) -> None:
    extracted = list((project_dir / "notes" / "papers").glob("*_extracted.md"))
    nonempty = [path for path in extracted if path.stat().st_size > 0]
    checks["extracted_nonempty_count"] = len(nonempty)
    manifest_path = project_dir / "data" / "pdf_extract_manifest.json"
    manifest = check_json_file(manifest_path, project_dir, errors) if manifest_path.exists() else None
    if not manifest_path.exists():
        errors.append("missing target: data/pdf_extract_manifest.json")
    if isinstance(manifest, dict):
        for key in ["success_count", "failure_count", "failed_files", "fallback_strategy"]:
            if key not in manifest:
                errors.append(f"data/pdf_extract_manifest.json missing key: {key}")
    if len(nonempty) < 20:
        warnings.append(f"only {len(nonempty)}/30 extracted markdown files are nonempty; downstream may fall back to PDF")


def check_pdf_extract_minimum(
    project_dir: Path,
    expected_count: int,
    checks: dict[str, Any],
    errors: list[str],
    warnings: list[str],
) -> None:
    extracted = []
    for paper_no in range(1, expected_count + 1):
        path = project_dir / "notes" / "papers" / f"{paper_no:03d}_extracted.md"
        if path.exists():
            extracted.append(path)
    nonempty = [path for path in extracted if path.stat().st_size > 0]
    checks["extracted_nonempty_count"] = len(nonempty)
    manifest_path = project_dir / "data" / "pdf_extract_manifest.json"
    manifest = check_json_file(manifest_path, project_dir, errors) if manifest_path.exists() else None
    if not manifest_path.exists():
        errors.append("missing target: data/pdf_extract_manifest.json")
    if isinstance(manifest, dict):
        for key in ["success_count", "failure_count", "failed_files", "fallback_strategy"]:
            if key not in manifest:
                errors.append(f"data/pdf_extract_manifest.json missing key: {key}")
    if len(nonempty) < max(1, expected_count // 2):
        warnings.append(
            f"only {len(nonempty)}/{expected_count} extracted markdown files are nonempty; downstream may fall back to PDF"
        )


def check_deep_read_note(project_dir: Path, note_index: int, errors: list[str]) -> None:
    note_path = project_dir / "notes" / f"{note_index:03d}.md"
    text = read_text(note_path, project_dir, errors)
    if not text:
        return
    ensure_contains(
        text,
        [
            "## 基本信息",
            "## 核心问题",
            "## 主要方法",
            "## 关键结果",
            "## 数学内容",
            "## 局限性",
            "## 方法发展脉络",
            "## 与其他工作的关系",
            "## 对我们的启发",
            "## 标签",
        ],
        relative(note_path, project_dir),
        errors,
    )
    if "arXiv" not in text and "arxiv" not in text:
        errors.append(f"{relative(note_path, project_dir)} missing arXiv link/info")


def batch_range(task_id: str) -> tuple[int, int]:
    return {
        "T015": (11, 14),
        "T016": (15, 18),
        "T017": (19, 22),
        "T018": (23, 26),
        "T019": (27, 30),
    }[task_id]


def check_batch_note(project_dir: Path, task_id: str, errors: list[str]) -> None:
    start, end = batch_range(task_id)
    filename = f"notes/batch_{start:02d}_{end:02d}.md"
    text = read_text(project_dir / filename, project_dir, errors)
    if not text:
        return
    for paper_no in range(start, end + 1):
        if f"## 论文 {paper_no}" not in text:
            errors.append(f"{filename} missing section for paper {paper_no}")
    for marker in ["核心问题", "主要方法", "关键数学工具", "局限性", "方法发展脉络", "对我们的启发"]:
        if marker not in text:
            errors.append(f"{filename} missing required field marker: {marker}")


def check_analysis_file(project_dir: Path, filename: str, headings: list[str], errors: list[str]) -> None:
    text = read_text(project_dir / filename, project_dir, errors)
    if not text:
        return
    ensure_contains(text, headings, filename, errors)


def check_references_output(project_dir: Path, records: list[dict[str, Any]], errors: list[str]) -> None:
    ranked = ranked_records(records)
    if len(ranked) != 30:
        errors.append("T022 requires 30 ranked records before generating references")
        return
    missing_keys = [record["rank"] for record in ranked if not record.get("citation_key")]
    if missing_keys:
        errors.append(f"ranked records missing citation_key: {missing_keys}")
    refs_path = project_dir / "notes" / "references.md"
    text = read_text(refs_path, project_dir, errors)
    if not text:
        return
    listed_keys = re.findall(r"^\d+\.\s+\[([^\]]+)\]", text, re.MULTILINE)
    if len(listed_keys) != 30:
        errors.append(f"notes/references.md should contain 30 numbered entries, found {len(listed_keys)}")
    db_keys = {str(record.get("citation_key")) for record in ranked if record.get("citation_key")}
    if set(listed_keys) != db_keys:
        errors.append("citation_key set in notes/references.md does not match literature_db.json")


def count_markdown_citations(text: str) -> int:
    return len(re.findall(r"\[[^\[\]]+?,\s*\d{4}[a-z]?(?:[^\]]*)\]", text))


def check_review_part(project_dir: Path, filename: str, min_headings: int, min_citations: int, errors: list[str]) -> None:
    text = read_text(project_dir / filename, project_dir, errors)
    if not text:
        return
    heading_count = len(re.findall(r"^##\s+", text, re.MULTILINE))
    if heading_count < min_headings:
        errors.append(f"{filename} should contain at least {min_headings} thematic sections, found {heading_count}")
    citation_count = count_markdown_citations(text)
    if citation_count < min_citations:
        errors.append(f"{filename} should contain at least {min_citations} inline citations, found {citation_count}")


def check_full_review(project_dir: Path, errors: list[str]) -> None:
    filename = "literature_review.md"
    text = read_text(project_dir / filename, project_dir, errors)
    if not text:
        return
    ensure_contains(text, ["## 摘要", "## 引言", "## 主题综述", "## 研究空白", "## 参考文献"], filename, errors)
    theme_block = re.search(r"## 主题综述(?P<body>.*?)(?:^## |\Z)", text, re.DOTALL | re.MULTILINE)
    if theme_block:
        category_count = len(re.findall(r"^###\s+", theme_block.group("body"), re.MULTILINE))
        if not 4 <= category_count <= 6:
            errors.append(f"literature_review.md should contain 4-6 thematic categories under '## 主题综述', found {category_count}")
    if count_markdown_citations(text) < 15:
        errors.append("literature_review.md should contain at least 15 inline citations")


def load_bib_keys(bib_text: str) -> set[str]:
    return set(re.findall(r"@\w+\s*\{\s*([^,\s]+)", bib_text))


def check_citations(project_dir: Path, errors: list[str]) -> tuple[set[str], dict[str, set[str]]]:
    bib_path = project_dir / "references.bib"
    if not bib_path.exists():
        errors.append("missing target: references.bib")
        return set(), {}

    bib_text = bib_path.read_text(encoding="utf-8", errors="ignore")
    bib_keys = load_bib_keys(bib_text)
    tex_cites: dict[str, set[str]] = {}

    for tex_name in ["literature_review_cn.tex", "literature_review_en.tex"]:
        tex_path = project_dir / tex_name
        if not tex_path.exists():
            continue
        tex_text = tex_path.read_text(encoding="utf-8", errors="ignore")
        cite_groups = re.findall(r"\\cite\{([^}]+)\}", tex_text)
        cite_keys = {key.strip() for group in cite_groups for key in group.split(",") if key.strip()}
        tex_cites[tex_name] = cite_keys
        missing = sorted(cite_keys - bib_keys)
        if missing:
            errors.append(f"{tex_name} cites missing BibTeX keys: {missing}")

    return bib_keys, tex_cites


def check_tex_structure(path: Path, project_dir: Path, errors: list[str], must_contain: list[str], forbidden: list[str] | None = None) -> None:
    text = read_text(path, project_dir, errors)
    if not text:
        return
    ensure_contains(text, ["\\begin{document}", "\\end{document}"] + must_contain, relative(path, project_dir), errors)
    for marker in forbidden or []:
        if marker in text:
            errors.append(f"{relative(path, project_dir)} should not contain {marker!r}")


def check_bib_against_db(project_dir: Path, records: list[dict[str, Any]], errors: list[str]) -> None:
    bib_path = project_dir / "references.bib"
    if not bib_path.exists():
        return
    bib_text = bib_path.read_text(encoding="utf-8", errors="ignore")
    bib_keys = load_bib_keys(bib_text)
    db_keys = {str(record.get("citation_key")) for record in records if record.get("citation_key")}
    missing = sorted(db_keys - bib_keys)
    if missing:
        errors.append(f"references.bib missing citation_key entries from literature_db.json: {missing}")


def check_t027_audit(project_dir: Path, records: list[dict[str, Any]], errors: list[str]) -> None:
    bib_path = project_dir / "references.bib"
    if not bib_path.exists():
        return
    bib_text = bib_path.read_text(encoding="utf-8", errors="ignore")
    bib_keys = load_bib_keys(bib_text)
    _, tex_cites = check_citations(project_dir, errors)
    used_keys = set().union(*tex_cites.values()) if tex_cites else set()
    unused = sorted(bib_keys - used_keys)
    if unused:
        errors.append(f"references.bib contains unused keys: {unused}")

    db_by_key = {
        str(record.get("citation_key")): str(record.get("arxiv_url"))
        for record in records
        if record.get("citation_key") and record.get("arxiv_url")
    }
    for key, url in db_by_key.items():
        if key in bib_keys and url not in bib_text:
            errors.append(f"references.bib entry {key} does not contain expected arXiv URL")


def check_outputs(args: argparse.Namespace) -> int:
    project_dir = Path(args.project_dir)
    task_id = args.task_id
    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, Any] = {}

    if not project_dir.exists():
        return emit({"pass": False, "errors": [f"missing project dir: {project_dir}"]})

    for target in args.write_target or []:
        matches = resolve_targets(project_dir, target)
        if any(char in target for char in "*?[]") and not matches:
            errors.append(f"no files matched target: {target}")
            continue
        for path in matches:
            rel = relative(path, project_dir)
            if not path.exists():
                errors.append(f"missing target: {rel}")
                continue
            if path.is_file() and path.stat().st_size == 0:
                errors.append(f"empty target: {rel}")
            if path.suffix.lower() == ".json":
                check_json_file(path, project_dir, errors)
            if path.suffix.lower() == ".pdf" and path.stat().st_size <= 0:
                errors.append(f"empty PDF: {rel}")

    check_history(project_dir, task_id, errors)

    db_records: list[dict[str, Any]] = []
    db_path = project_dir / "data" / "literature_db.json"
    if db_path.exists():
        db_records = check_literature_db_common(check_json_file(db_path, project_dir, errors), errors)

    if task_id == "T001":
        check_search_records(db_records, "theory", 20, errors)
    elif task_id == "T002":
        check_search_records(db_records, "recent", 20, errors)
    elif task_id == "T003":
        check_ranked_selection(db_records, errors)
    elif task_id == "T004":
        check_ranked_selection(db_records, errors)
        check_t004_mapping(project_dir, db_records, errors)
    elif task_id == "T004b":
        check_pdf_extract(project_dir, checks, errors, warnings)
    elif re.fullmatch(r"T0(0[5-9]|1[0-4])", task_id):
        check_deep_read_note(project_dir, int(task_id[1:]) - 4, errors)
    elif task_id in {"T015", "T016", "T017", "T018", "T019"}:
        check_batch_note(project_dir, task_id, errors)
    elif task_id == "T020":
        check_analysis_file(
            project_dir,
            "notes/methods_and_history.md",
            ["## 经典方法分组", "## 发展脉络", "## 当前挑战", "## 对本项目的启发"],
            errors,
        )
    elif task_id == "T021":
        check_analysis_file(
            project_dir,
            "notes/research_gap.md",
            ["## 主要研究空白", "## 与 idea 的对应关系", "## 优先级建议"],
            errors,
        )
    elif task_id == "T022":
        check_references_output(project_dir, db_records, errors)
    elif task_id == "T023a":
        check_review_part(project_dir, "literature_review_part1.md", 3, 10, errors)
    elif task_id == "T023b":
        check_review_part(project_dir, "literature_review_part2.md", 2, 6, errors)
    elif task_id == "T023c":
        check_review_part(project_dir, "literature_review_part3.md", 2, 6, errors)
    elif task_id in {"T023d", "T024", "T024b"}:
        check_full_review(project_dir, errors)
    elif task_id == "T026":
        check_full_review(project_dir, errors)
        check_tex_structure(
            project_dir / "literature_review_cn.tex",
            project_dir,
            errors,
            ["\\documentclass", "\\cite{"],
        )
        check_bib_against_db(project_dir, db_records, errors)
        check_citations(project_dir, errors)
    elif task_id in {"T027", "T028"}:
        check_tex_structure(
            project_dir / "literature_review_cn.tex",
            project_dir,
            errors,
            ["\\documentclass", "\\cite{"],
        )
        check_bib_against_db(project_dir, db_records, errors)
        if task_id == "T027":
            check_t027_audit(project_dir, db_records, errors)
        else:
            check_citations(project_dir, errors)
    elif task_id == "T029":
        check_tex_structure(
            project_dir / "literature_review_en.tex",
            project_dir,
            errors,
            ["\\documentclass", "\\cite{"],
            forbidden=["ctex"],
        )
        check_citations(project_dir, errors)
    elif task_id == "T030":
        check_tex_structure(
            project_dir / "literature_review_en.tex",
            project_dir,
            errors,
            ["\\documentclass", "\\cite{"],
            forbidden=["ctex"],
        )
        check_citations(project_dir, errors)
    elif task_id == "T031":
        check_tex_structure(
            project_dir / "literature_review_cn.tex",
            project_dir,
            errors,
            ["\\documentclass", "\\cite{"],
        )
        check_tex_structure(
            project_dir / "literature_review_en.tex",
            project_dir,
            errors,
            ["\\documentclass", "\\cite{"],
            forbidden=["ctex"],
        )
        check_citations(project_dir, errors)
        for pdf_name in ["literature_review_cn.pdf", "literature_review_en.pdf"]:
            pdf_path = project_dir / pdf_name
            if not pdf_path.exists() or pdf_path.stat().st_size <= 0:
                errors.append(f"missing or empty PDF: {pdf_name}")

    return emit(
        {
            "pass": not errors,
            "task_id": task_id,
            "checks": checks,
            "errors": errors,
            "warnings": warnings,
        }
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Deterministic liter_review checks")
    subparsers = parser.add_subparsers(dest="command", required=True)

    graph = subparsers.add_parser("graph", help="validate task dependency graph")
    graph.add_argument("--task-definitions", required=True)
    graph.add_argument("--expected-count", type=int, default=35)
    graph.set_defaults(func=check_graph)

    outputs = subparsers.add_parser("outputs", help="validate task output files")
    outputs.add_argument("--project-dir", required=True)
    outputs.add_argument("--task-id", required=True)
    outputs.add_argument("--write-target", action="append", default=[])
    outputs.add_argument("--profile", choices=["max"], default="max")
    outputs.set_defaults(func=check_outputs)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
