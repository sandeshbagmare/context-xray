"""Local command-line entry points for Context X-Ray Audit."""

import argparse
import importlib.resources
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import cast

from context_xray.artifacts import (
    reject_input_destination,
    validate_json_output,
    validate_output_path,
    write_json,
)


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value: str) -> object:
    raise ValueError(f"nonfinite JSON number: {value}")


def _finite_float(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("nonfinite JSON number")
    return result


def read_json(path: Path) -> object:
    """Read bounded UTF-8 JSON, rejecting duplicate keys and nonfinite values."""
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("JSON input exceeds 16 MiB")
    return cast(
        object,
        json.loads(
            path.read_text(encoding="utf-8-sig"),
            object_pairs_hook=_pairs,
            parse_constant=_reject_constant,
            parse_float=_finite_float,
        ),
    )


def _preflight_output(args: argparse.Namespace) -> None:
    target = getattr(args, "output", None)
    if target is None:
        return
    validate_json_output(target)
    fields = {
        "capture": ("path",),
        "evaluate": ("cases",),
        "regression": ("baseline", "candidate"),
        "semantic-plan": ("report",),
        "semantic-import": ("path", "brief"),
    }.get(args.command, ())
    for field in fields:
        source = getattr(args, field)
        if source is not None:
            reject_input_destination(source, target)


def _preflight_analysis(args: argparse.Namespace) -> None:
    """Keep imported requests separate from every planned analysis artifact."""
    output = cast(Path, args.output)
    destinations = [output / name for name in ("status.json", "results.json", "workbook.html")]
    if not args.no_cache:
        destinations.append(output / "cache")
    for destination in destinations:
        validate_output_path(destination)
    if args.path.is_dir():
        return
    source = args.path.resolve()
    for destination in destinations:
        reject_input_destination(source, destination)
    if not args.no_cache and source.is_relative_to((output / "cache").resolve()):
        raise ValueError("Analysis input must not be inside the active output cache")


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("JSON object required")
    return cast(dict[str, object], value)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="context-xray-audit",
        description="Offline context inspection; provider-final context remains unknown.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    detect = commands.add_parser(
        "detect", help="inspect project host markers and setup limitations"
    )
    detect.add_argument("path", type=Path, nargs="?", default=Path("."))
    capture = commands.add_parser("capture", help="import one recorded client request")
    capture.add_argument("path", type=Path)
    capture.add_argument("--environment", default="generic")
    capture.add_argument("--output", type=Path)
    analyze = commands.add_parser(
        "analyze", help="analyze instruction inventory or one request JSON"
    )
    analyze.add_argument("path", type=Path)
    analyze.add_argument("--environment", default="generic")
    analyze.add_argument("--output", type=Path, default=Path(".context-xray/run"))
    analyze.add_argument("--tool-output-limit", type=int, default=4000)
    analyze.add_argument("--no-cache", action="store_true")
    apply = commands.add_parser("apply", help="apply explicitly selected, regenerated safe changes")
    apply.add_argument("report", type=Path)
    apply.add_argument("selection", type=Path)
    apply.add_argument("--root", type=Path, required=True)
    evaluate = commands.add_parser("evaluate", help="score published labeled cases")
    evaluate.add_argument("--cases", type=Path)
    evaluate.add_argument("--output", type=Path, default=Path("evaluation.json"))
    benchmark = commands.add_parser(
        "benchmark", help="rerun local before/after and zero-savings benchmark"
    )
    benchmark.add_argument("--output", type=Path, default=Path("benchmark.json"))
    regression = commands.add_parser(
        "regression", help="compare paired external evaluation artifacts"
    )
    regression.add_argument("baseline", type=Path)
    regression.add_argument("candidate", type=Path)
    regression.add_argument("--tolerance", type=float, default=0.0)
    regression.add_argument("--output", type=Path)
    semantic = commands.add_parser(
        "semantic-plan", help="prepare opt-in external review without calling a model"
    )
    semantic.add_argument("report", type=Path)
    semantic.add_argument("--max-usd", type=float, required=True)
    semantic.add_argument("--segment-id", action="append", help="captured segment ID; repeat to select")
    semantic.add_argument("--intent-baseline", help="explicit intent text for external review")
    semantic.add_argument("--output", type=Path)
    judgments = commands.add_parser(
        "semantic-import", help="validate externally declared review results"
    )
    judgments.add_argument("path", type=Path)
    judgments.add_argument("--brief", type=Path, required=True)
    judgments.add_argument("--output", type=Path)
    commands.add_parser("check-docs", help="validate source checkout documentation registries")
    return parser


def _apply(args: argparse.Namespace) -> dict[str, object]:
    from context_xray.changes import apply_selected, parse_proposals
    from context_xray.report import report_digest

    report = _object(read_json(args.report))
    selection = _object(read_json(args.selection))
    if type(report.get("schema_version")) is not int or report["schema_version"] != 1:
        raise ValueError("unsupported report schema")
    required = {
        "schema_version",
        "report_digest",
        "accepted_proposal_ids",
        "questions",
        "decisions",
    }
    if (
        set(selection) != required
        or type(selection.get("schema_version")) is not int
        or selection["schema_version"] != 1
    ):
        raise ValueError("unsupported selection schema")
    digest = report_digest(report)
    if report.get("report_digest") != digest or selection["report_digest"] != digest:
        raise ValueError("selection/report digest mismatch")
    ids = selection["accepted_proposal_ids"]
    if not isinstance(ids, list) or not all(isinstance(item, str) for item in ids):
        raise ValueError("accepted_proposal_ids must be an array of IDs")
    for field in ("questions", "decisions"):
        entries = selection[field]
        if not isinstance(entries, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in entries.items()
        ):
            raise ValueError(f"{field} must map IDs to strings")
    proposals = parse_proposals(report.get("proposals"))
    finding_data = report.get("findings")
    if not isinstance(finding_data, list) or not all(
        isinstance(item, dict) and isinstance(item.get("id"), str) for item in finding_data
    ):
        raise ValueError("invalid report findings")
    finding_ids = {item["id"] for item in finding_data}
    proposal_ids = {proposal.id for proposal in proposals}
    if len(finding_ids) != len(finding_data) or finding_ids & proposal_ids:
        raise ValueError("ambiguous report identifiers")
    if any(proposal.finding_id not in finding_ids for proposal in proposals):
        raise ValueError("proposal refers to unknown finding")
    known = finding_ids | proposal_ids
    decisions = cast(dict[str, str], selection["decisions"])
    questions = cast(dict[str, str], selection["questions"])
    if set(decisions) != known or not set(questions) <= known:
        raise ValueError("selection IDs must match reviewed report")
    if not all(value in {"review", "accept", "reject", "question"} for value in decisions.values()):
        raise ValueError("invalid review decision")
    accepted = {identifier for identifier in proposal_ids if decisions[identifier] == "accept"}
    if len(set(ids)) != len(ids) or set(ids) != accepted:
        raise ValueError("accepted IDs do not match proposal decisions")
    paths = apply_selected(args.root, proposals, tuple(ids))
    return {
        "schema_version": 1,
        "applied_paths": list(paths),
        "provider_savings": None,
        "quality_change": None,
        "limitations": ["File changes do not prove downstream model savings or quality."],
    }


def _run(args: argparse.Namespace) -> object:
    if args.command == "detect":
        from context_xray.detect import detect

        return {
            "schema_version": 1,
            "environments": [asdict(item) for item in detect(args.path)],
        }
    if args.command == "capture":
        from context_xray.capture import load_capture

        return asdict(load_capture(args.path, args.environment))
    if args.command == "analyze":
        from context_xray.analyzers import analyze
        from context_xray.cache import analyze_cached
        from context_xray.capture import inventory, load_capture
        from context_xray.changes import propose
        from context_xray.models import AnalysisConfig
        from context_xray.report import build_report, write_workbook

        output = cast(Path, args.output)
        write_json(output / "status.json", {"phase": "running", "schema_version": 1})
        root = args.path if args.path.is_dir() else None
        captured = (
            inventory(args.path) if root is not None else load_capture(args.path, args.environment)
        )
        config = AnalysisConfig(tool_output_limit=args.tool_output_limit)
        findings = (
            analyze(captured, root, config)
            if args.no_cache
            else analyze_cached(captured, output / "cache", root, config)
        )
        proposals = propose(root, captured, findings) if root is not None else ()
        report = build_report(captured, findings, proposals)
        write_json(output / "results.json", report)
        write_workbook(report, output / "workbook.html")
        write_json(
            output / "status.json",
            {
                "phase": "complete",
                "schema_version": 1,
                "report_digest": report["report_digest"],
                "findings": len(findings),
                "proposals": len(proposals),
            },
        )
        return {
            "results": str(output / "results.json"),
            "workbook": str(output / "workbook.html"),
            "findings": len(findings),
            "proposals": len(proposals),
            "capture_level": captured.level,
            "effective_context_complete": False,
        }
    if args.command == "apply":
        return _apply(args)
    if args.command == "evaluate":
        from context_xray.evaluation import evaluate

        if args.cases is None:
            resource = importlib.resources.files("context_xray").joinpath(
                "resources/benchmarks/cases.json"
            )
            if resource.is_file():
                with importlib.resources.as_file(resource) as corpus:
                    reject_input_destination(corpus, args.output)
                    return evaluate(corpus)
            corpus = Path(__file__).resolve().parents[2] / "benchmarks/cases.json"
            reject_input_destination(corpus, args.output)
            return evaluate(corpus)
        return evaluate(args.cases)
    if args.command == "benchmark":
        from context_xray.evaluation import benchmark

        return benchmark(args.output)
    if args.command == "regression":
        from context_xray.evaluation import compare_quality

        return compare_quality(read_json(args.baseline), read_json(args.candidate), args.tolerance)
    if args.command == "semantic-plan":
        from context_xray.semantic import prepare_review

        return prepare_review(
            _object(read_json(args.report)), args.max_usd,
            segment_ids=tuple(args.segment_id) if args.segment_id else None,
            intent_baseline=args.intent_baseline,
        )
    if args.command == "semantic-import":
        from context_xray.semantic import validate_judgments

        return validate_judgments(read_json(args.path), _object(read_json(args.brief)))
    if args.command == "check-docs":
        root = Path(__file__).resolve().parents[2]
        if not (root / "tools/check_docs.py").is_file():
            raise ValueError(
                "check-docs needs the source checkout; run python tools/check_docs.py there"
            )
        import runpy

        namespace = runpy.run_path(str(root / "tools/check_docs.py"))
        errors = namespace["check"](root)
        if errors:
            raise ValueError("; ".join(errors))
        return {
            "schema_version": 1,
            "documentation_check": "pass",
            "truth_verification": "not_established_by_structural_check",
        }
    raise ValueError("unknown command")


def main(argv: list[str] | None = None) -> int:
    """Run one local operation with concise diagnostics and no provider calls."""
    args = _parser().parse_args(argv)
    analysis_preflight_complete = False
    try:
        if args.command == "analyze":
            _preflight_analysis(args)
            analysis_preflight_complete = True
        else:
            _preflight_output(args)
        result = _run(args)
        target = getattr(args, "output", None)
        if target is not None and args.command not in {"analyze", "benchmark"}:
            write_json(target, result)
        print(json.dumps(result, indent=2, allow_nan=False))
        if (
            args.command == "regression"
            and isinstance(result, dict)
            and result.get("passed") is not True
        ):
            return 1
        return 0
    except (OSError, ValueError, RecursionError) as error:
        if analysis_preflight_complete:
            try:
                write_json(
                    args.output / "status.json",
                    {
                        "phase": "failed",
                        "schema_version": 1,
                        "error_type": type(error).__name__,
                    },
                )
            except (OSError, ValueError):
                pass
        print(f"context-xray-audit: {error}", file=sys.stderr)
        return 2
