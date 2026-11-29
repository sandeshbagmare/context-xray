"""Reproduce a bounded offline project-derived net text-cost experiment.

All edits occur in disposable copies. This measures text estimates, never billed
tokens, provider dollars, or task quality. The output directory must be new.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT / "src"))

SKILLS = (
    "context-xray-analysis", "context-xray-capture", "context-xray-contradiction-review",
    "context-xray-optimization", "context-xray-regression", "context-xray-reporting",
    "context-xray-routing-review",
)
SELECTED_SKILL = "context-xray-optimization"
REFERENCES = ("capabilities.json", "evidence.json")


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def skill_parts(text: str) -> tuple[str, str, str]:
    """Read the shipped single-line metadata; preserve exact post-frontmatter text."""
    match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", text, flags=re.DOTALL)
    if match is None:
        raise ValueError("Expected a YAML frontmatter block")
    fields = dict(line.split(": ", 1) for line in match[1].splitlines())
    if set(fields) != {"name", "description"} or not all(fields.values()):
        raise ValueError("Expected shipped name and single-line description metadata")
    return fields["name"], fields["description"], text[match.end():]


def account(reduction: int, catalog: int, invoked_body: int, references: int) -> dict[str, Any]:
    """Charge declared overhead once and show the explicitly conditional breakeven."""
    if any(type(value) is not int or value < 0
           for value in (reduction, catalog, invoked_body, references)):
        raise ValueError("Accounting inputs must be nonnegative integer text estimates")
    overhead = catalog + invoked_body + references
    breakeven = (max(1, (overhead + reduction - 1) // reduction) if reduction
                 else 1 if overhead == 0 else None)
    return {
        "n": 1,
        "gross_text_reduction_estimate": reduction,
        "overhead_estimate": overhead,
        "net_text_estimate_n1": reduction - overhead,
        "one_time_overhead_breakeven_n": breakeven,
        "net_text_estimate_at_breakeven": (
            breakeven * reduction - overhead if breakeven is not None else None
        ),
        "recurring_same_overhead_net_per_request_estimate": reduction - overhead,
    }


def _snapshots(root: Path) -> list[dict[str, Any]]:
    paths = [("AGENTS.md", "AGENTS.md", "declared instruction")]
    for name in SKILLS:
        for suffix, role in (("SKILL.md", "candidate skill"),
                             ("agents/openai.yaml", "registration policy")):
            paths.append((f"plugin/skills/{name}/{suffix}",
                          f".agents/skills/{name}/{suffix}", role))
    paths.extend((f"plugin/references/context-xray-audit/{name}",
                  f".agents/references/context-xray-audit/{name}", "explicit reference read")
                 for name in REFERENCES)
    paths.append(("plugin/.claude-plugin/plugin.json", ".claude-plugin/plugin.json",
                  "plugin registration"))
    snapshots = []
    for source, target, role in paths:
        path = root / source
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a regular shipped source file: {source}")
        raw = path.read_bytes()
        if len(raw) > 1_000_000:
            raise ValueError(f"Oversized source file: {source}")
        snapshots.append({
            "source_path": source, "temporary_project_path": target, "role": role,
            "sha256": _sha256(raw), "utf8_bytes": len(raw), "text": raw.decode("utf-8"),
        })
    return snapshots


def _duplicate_instruction(text: str) -> tuple[str, dict[str, Any]]:
    # Use an actual existing paragraph; the mutation label is provenance, not a new instruction.
    paragraph = re.split(r"\r?\n[ \t]*\r?\n", text)[-1].rstrip("\r\n")
    if not paragraph.startswith("Write ") or len(paragraph) < 40:
        raise ValueError("The AGENTS snapshot no longer has the expected final plain instruction")
    position = text.rfind(paragraph)
    newline = "\r\n" if "\r\n" in text else "\n"
    return text[:position] + paragraph + newline * 2 + text[position:], {
        "label": "controlled-adjacent-duplicate-of-actual-AGENTS-paragraph",
        "synthetic_mutation": True,
        "paragraph": paragraph,
        "paragraph_sha256": _sha256(paragraph.encode("utf-8")),
        "original_start_line": text[:position].count("\n") + 1,
        "expected_after": "exact original AGENTS snapshot bytes",
    }


def _workflow(snapshots: list[dict[str, Any]], *, inject: bool) -> dict[str, Any]:
    from context_xray.analyzers import analyze
    from context_xray.capture import inventory
    from context_xray.changes import apply_selected, propose
    from context_xray.tokens import count_text

    started = perf_counter()
    original = snapshots[0]["text"]
    before_text, injection = _duplicate_instruction(original) if inject else (original, None)
    with tempfile.TemporaryDirectory(prefix="context-xray-project-cost-") as directory:
        project = Path(directory)
        for source in snapshots:
            path = project / source["temporary_project_path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source["text"].encode("utf-8"))
        target = project / "AGENTS.md"
        target.write_bytes(before_text.encode("utf-8"))
        before = inventory(project)
        findings = analyze(before, project)
        proposals = propose(project, before, findings)
        expected_paths = ["AGENTS.md"] if inject else []
        if [proposal.path for proposal in proposals] != expected_paths:
            raise ValueError("The normal proposal workflow no longer matches this experiment")
        changed = apply_selected(project, proposals, tuple(proposal.id for proposal in proposals))
        after = inventory(project)
        after_text = target.read_bytes().decode("utf-8")
        if after_text != original:
            raise ValueError("Workflow did not preserve/restore exact source AGENTS bytes")
        expected_inventory = sorted(source["temporary_project_path"] for source in snapshots
                                    if source["role"] in {"declared instruction", "candidate skill"})
        if sorted(segment.source for segment in before.segments) != expected_inventory:
            raise ValueError("Candidate inventory boundary changed")
        if [segment.source for segment in before.segments] != [
                segment.source for segment in after.segments]:
            raise ValueError("Candidate inventory paths changed after apply")
        for source in snapshots[1:]:
            if (project / source["temporary_project_path"]).read_bytes() != (
                    source["text"].encode("utf-8")):
                raise ValueError("Workflow altered an unselected source snapshot")
        backups = list(project.glob(".AGENTS.md.context-xray-*.bak"))
        if inject and (len(backups) != 1 or backups[0].read_bytes() != before_text.encode()):
            raise ValueError("Applied edit did not preserve the original backup")

        def inventory_counts(capture: Any) -> dict[str, Any]:
            return {
                "file_count": len(capture.segments),
                "paths": [segment.source for segment in capture.segments],
                "text_estimate": sum(count_text(segment.text) for segment in capture.segments),
                "scope": "candidate file inventory; inclusion/loading unobserved",
            }

        result = {
            "injection": injection,
            "candidate_inventory_before": inventory_counts(before),
            "candidate_inventory_after": inventory_counts(after),
            "declared_loaded_instruction_paths": ["AGENTS.md"],
            "instruction_text_before": before_text, "instruction_text_after": after_text,
            "instruction_before_estimate": count_text(before_text),
            "instruction_after_estimate": count_text(after_text),
            "instruction_reduction_estimate": count_text(before_text) - count_text(after_text),
            "before_agents_sha256": _sha256(before_text.encode("utf-8")),
            "after_agents_sha256": _sha256(after_text.encode("utf-8")),
            "findings_by_analyzer": dict(sorted(Counter(f.analyzer for f in findings).items())),
            "selected_proposal_ids": [proposal.id for proposal in proposals],
            "applied_paths": list(changed),
            "self_checks": {
                "normal_inventory_analyze_propose_selected_apply": True,
                "exact_original_agents_preserved_or_restored": True,
                "unselected_snapshots_unchanged": True,
                "candidate_inventory_matches_declared_fixture": True,
                "original_backup_verified_if_applied": True,
            },
            "provider_request_tokens": None, "provider_dollars": None,
            "net_dollars": None, "task_semantic_quality": None,
        }
    result["elapsed_local_seconds"] = round(perf_counter() - started, 6)
    return result


def run_benchmark(root: Path) -> dict[str, Any]:
    """Run three cases on current shipped bytes without changing the source project."""
    from context_xray.tokens import COUNT_METHOD, count_text

    started = perf_counter()
    snapshots = _snapshots(root)
    source_by_path = {source["source_path"]: source for source in snapshots}
    catalog_entries = []
    selected_body = ""
    for name in SKILLS:
        skill_name, description, body = skill_parts(
            source_by_path[f"plugin/skills/{name}/SKILL.md"]["text"]
        )
        if skill_name != name:
            raise ValueError("Skill name differs from its shipped path")
        catalog_entries.append(f"- {skill_name}: {description}\n")
        if name == SELECTED_SKILL:
            selected_body = body
    catalog = "".join(catalog_entries)
    reference_reads: list[dict[str, Any]] = [{
        "source_path": f"plugin/references/context-xray-audit/{name}",
        "text_estimate": count_text(
            source_by_path[f"plugin/references/context-xray-audit/{name}"]["text"]),
        "read_scope": "entire file once, explicitly declared",
    } for name in REFERENCES]
    overhead = {
        "catalog_text": catalog,
        "catalog_estimate": count_text(catalog),
        "invoked_skill_source_path": f"plugin/skills/{SELECTED_SKILL}/SKILL.md",
        "invoked_body_text": selected_body,
        "invoked_body_estimate": count_text(selected_body),
        "explicit_reference_reads": reference_reads,
        "explicit_reference_reads_estimate": sum(row["text_estimate"] for row in reference_reads),
        "counting_boundary": "catalog once + selected post-frontmatter body once + two full reads once",
    }
    cases = []
    for name, inject, load in (
        ("unmodified-cli-only", False, False),
        ("unmodified-declared-skill-load", False, True),
        ("injected-duplicate-declared-skill-load", True, True),
    ):
        case = _workflow(snapshots, inject=inject)
        case["id"] = name
        case["overhead"] = overhead if load else {
            "catalog_text": "", "catalog_estimate": 0,
            "invoked_skill_source_path": None, "invoked_body_text": "",
            "invoked_body_estimate": 0, "explicit_reference_reads": [],
            "explicit_reference_reads_estimate": 0,
            "counting_boundary": "offline CLI only; no declared plugin text loaded",
        }
        case["accounting"] = account(
            case["instruction_reduction_estimate"], case["overhead"]["catalog_estimate"],
            case["overhead"]["invoked_body_estimate"],
            case["overhead"]["explicit_reference_reads_estimate"],
        )
        cases.append(case)
    if any((root / source["source_path"]).read_bytes() != source["text"].encode()
           for source in snapshots):
        raise ValueError("Source snapshot drifted during experiment; rerun on stable sources")
    implementation_paths = sorted((root / "src/context_xray").glob("*.py"))
    implementation_paths.append(root / "tools/benchmark_project.py")
    return {
        "schema_version": 1, "experiment": "project-derived-net-text-cost",
        "source_project": "context-xray-audit repository; exact embedded UTF-8 source snapshots",
        "counting_method": COUNT_METHOD, "unit": "count_text deterministic text estimate",
        "formula": "N * observed_instruction_reduction - catalog - invoked_body - explicit_reference_reads",
        "overhead_assumption": "Declared text load, not a captured host request. Selected description "
            "is charged in catalog only; YAML frontmatter is excluded from invoked body. Registration "
            "policies/plugin manifest are provenance only and are not declared model-visible text.",
        "repeat_assumption": "Breakeven assumes the same observed instruction reduction in N "
            "subsequent requests and all stated audit/catalog/body/reference overhead paid only once. "
            "This is an amortization scenario, not evidence of host reuse or caching. If the same "
            "overhead recurs each request, net per request remains the N=1 value.",
        "excluded_unmeasured_text": "Report/tool output, user messages, system/host wrappers, extra "
            "invocations/reads, conversation history, provider state and media are outside this "
            "declared accounting boundary; additional overhead would lower net text savings.",
        "quality_boundary": "Byte restoration/backup checks verify this controlled edit only; "
            "no task-semantic quality or provider billing experiment was run.",
        "source_snapshots": snapshots,
        "implementation_sha256": {path.relative_to(root).as_posix(): _sha256(path.read_bytes())
                                   for path in implementation_paths},
        "runtime": {"python": platform.python_version(), "platform": platform.system(),
                    "elapsed_local_seconds": round(perf_counter() - started, 6),
                    "timing_scope": "snapshot reads + three temporary workflows + drift checks + "
                        "implementation hashing; excludes output writes"},
        "cases": cases,
        "local_model_calls": 0, "local_network_calls": 0,
        "provider_request_tokens": None, "provider_dollars": None,
        "net_dollars": None, "task_semantic_quality": None,
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render the measured boundary and its limits alongside the result table."""
    lines = [
        "# Project-derived net text cost", "",
        "Run from the repository root (OUTPUT must not already exist):", "",
        "```powershell", "python tools/benchmark_project.py --output OUTPUT", "```", "",
        f"Unit: `count_text`, method `{report['counting_method']}`. Every count below is a "
        "deterministic text estimate, not provider tokens. No provider billing or task-semantic "
        "quality experiment was run; provider_request_tokens, provider_dollars, net_dollars and "
        "task_semantic_quality are null in the machine result.", "",
        "The temporary fixture contains the actual AGENTS.md snapshot, seven shipped phase skills, "
        "their registration policies, the plugin manifest and two shared registries. The eight "
        "recognized instruction/skill files form candidate inventory. Only AGENTS.md is declared "
        "loaded baseline instruction text. File presence is not evidence of a host loading it.", "",
        "The controlled mutation duplicates the final existing plain AGENTS paragraph adjacent to "
        "itself. Its synthetic mutation label, paragraph and source line are in the JSON. The normal "
        "inventory → analyze → propose → explicitly selected apply workflow restores the exact "
        "original AGENTS bytes and verifies its backup. Unselected snapshot bytes stay unchanged.", "",
        "Formula: `N * observed instruction reduction - catalog - invoked body - explicit reference reads`.",
        "", report["overhead_assumption"], "",
        "The declared catalog is exactly the seven `- name: description` lines embedded in JSON, "
        "counted as one string. The invoked skill is context-xray-optimization. The two explicit "
        "reference reads charge each complete shared registry once; scoped reads could be smaller. "
        "This declared load is a reproducible scenario, not observed host prompt assembly.", "",
        "| Case | Instruction before → after | Reduction | Catalog | Invoked body | References | "
        "Net at N=1 | One-time breakeven N | Local seconds |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for case in report["cases"]:
        overhead, accounting = case["overhead"], case["accounting"]
        breakeven = accounting["one_time_overhead_breakeven_n"]
        lines.append(
            f"| {case['id']} | {case['instruction_before_estimate']} → "
            f"{case['instruction_after_estimate']} | {case['instruction_reduction_estimate']} | "
            f"{overhead['catalog_estimate']} | {overhead['invoked_body_estimate']} | "
            f"{overhead['explicit_reference_reads_estimate']} | "
            f"{accounting['net_text_estimate_n1']} | {breakeven if breakeven else 'none'} | "
            f"{case['elapsed_local_seconds']:.6f} |"
        )
    lines.extend(["", report["repeat_assumption"], "", report["excluded_unmeasured_text"], "",
                  report["quality_boundary"], "",
                  f"Measured local runtime: {report['runtime']['elapsed_local_seconds']:.6f} seconds "
                  f"on {report['runtime']['platform']}, Python {report['runtime']['python']}. "
                  "Runtime varies by machine/run; text results and hashes are deterministic for "
                  "identical input/implementation bytes. Local model/network calls: 0/0.", "",
                  "Exact input provenance (full source text is embedded in project-net-cost.json):", "",
                  "| Source | UTF-8 bytes | SHA-256 |", "|---|---:|---|"])
    lines.extend(f"| {source['source_path']} | {source['utf8_bytes']} | `{source['sha256']}` |"
                 for source in report["source_snapshots"])
    lines.extend(["", "Rerun after changes to source snapshots or implementation; the JSON also "
                  "records implementation hashes. This partially addresses P5.3 with a reproducible offline "
                  "net text estimate with zero and negative cases. It supplies no provider billing "
                  "proof and no evidence of task quality preservation.", ""])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="new output directory")
    args = parser.parse_args(argv)
    try:
        from context_xray.artifacts import validate_output_path

        validate_output_path(args.output)
        if args.output.exists() or args.output.is_symlink():
            raise ValueError("Output directory already exists; choose a new output directory")
        report = run_benchmark(ROOT)
        # Exclusive directory creation prevents overwriting previous artifacts or input files.
        validate_output_path(args.output)
        args.output.mkdir()
        (args.output / "project-net-cost.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
        )
        (args.output / "project-net-cost.md").write_text(render_markdown(report), encoding="utf-8")
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Project benchmark failed: {exc}", file=sys.stderr)
        return 2
    print(f"Project benchmark complete: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
