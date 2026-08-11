"""Combine a frozen published repeatability analysis with a completed extension."""

from __future__ import annotations

import argparse
import itertools
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from japanese_rp_bench.v2.opencode_repeatability import (
    JUDGE_IDS,
    SCENARIO_IDS,
    _read_json,
    _read_jsonl,
    _sha256_file,
    _sha256_json,
    _write_json,
)
from japanese_rp_bench.v2.opencode_repeatability_analysis import (
    ANALYSIS_SCHEMA_VERSION,
    ROBUSTNESS_SCENARIOS,
    _bootstrap_estimates,
    _cell_statistics,
    _judge_analysis,
    _load_records,
    _model_results,
    _pairwise_comparisons,
    _point_estimates,
    _rank_analysis,
    _write_jsonl,
)
from japanese_rp_bench.v2.opencode_repeatability_extension import (
    _expected_counts,
    validate_plan,
)
from japanese_rp_bench.v2.schemas import SchemaError


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _validate_extension_source(
    repo: Path,
    output: Path,
    plan_path: Path,
    plan: Mapping[str, Any],
) -> dict[str, Any]:
    validated = validate_plan(repo, plan_path, plan)
    manifest_path = output / "manifest.json"
    completeness_path = output / "completeness-report.json"
    if not manifest_path.is_file() or not completeness_path.is_file():
        raise SchemaError("Combined analysis requires a complete extension manifest and report")
    manifest = _read_json(manifest_path)
    completeness = _read_json(completeness_path)
    if manifest.get("plan", {}).get("sha256") != _sha256_file(plan_path):
        raise SchemaError("Extension manifest does not match the registered plan")
    registered = manifest.get("completeness_report", {})
    if registered.get("sha256") != _sha256_file(completeness_path):
        raise SchemaError("Extension completeness report hash is not registered")
    expected = _expected_counts(repo, plan)
    exact_counts = all(
        int(completeness.get(key, -1)) == int(expected[expected_key])
        for key, expected_key in (
            ("conversations", "registered_conversations"),
            ("target_responses", "registered_target_responses"),
            ("judge_outputs", "registered_judge_outputs"),
        )
    )
    if (
        completeness.get("passed") is not True
        or int(completeness.get("complete_blocks", 0)) != validated["blocks"]
        or not exact_counts
    ):
        raise SchemaError("Combined analysis requires the exact passing extension design")
    return {
        "experiment_fingerprint": str(manifest["experiment_fingerprint"]),
        "plan_sha256": _sha256_file(plan_path),
        "completeness_report_sha256": _sha256_file(completeness_path),
        "complete_blocks": int(completeness["complete_blocks"]),
        "conversations": int(completeness["conversations"]),
        "target_responses": int(completeness["target_responses"]),
        "judge_outputs": int(completeness["judge_outputs"]),
    }


def _load_parent_records(
    parent_analysis_path: Path,
    extension_plan: Mapping[str, Any],
) -> tuple[list[dict[str, Any]], Mapping[str, Any], dict[str, Any]]:
    parent = _read_json(parent_analysis_path)
    expected = extension_plan["parent_experiment"]
    analysis_sha256 = _sha256_file(parent_analysis_path)
    if analysis_sha256 != str(expected["published_analysis_sha256"]):
        raise SchemaError("Frozen parent analysis hash does not match the extension plan")
    records_path = parent_analysis_path.with_name("conversation-metrics.jsonl")
    manifest_path = parent_analysis_path.with_name("manifest.json")
    if not records_path.is_file() or not manifest_path.is_file():
        raise SchemaError("Frozen parent analysis is missing its records or manifest")
    manifest = _read_json(manifest_path)
    artifacts = manifest.get("artifacts", {})
    for path in (parent_analysis_path, records_path):
        registered = artifacts.get(path.name, {})
        if registered.get("sha256") != _sha256_file(path):
            raise SchemaError(f"Frozen parent artifact hash mismatch: {path.name}")

    target_ids = tuple(str(value) for value in parent.get("model_results", {}))
    expected_model_count = int(expected.get("published_model_count", len(target_ids)))
    if len(target_ids) != expected_model_count:
        raise SchemaError("Frozen parent analysis model count is not the registered count")
    records = [dict(value) for value in _read_jsonl(records_path)]
    cells = Counter(
        (str(record["target_id"]), str(record["scenario_id"])) for record in records
    )
    if (
        len(records) != int(expected.get("published_conversations", len(records)))
        or set(cells) != set(itertools.product(target_ids, SCENARIO_IDS))
        or set(cells.values()) != {10}
        or {int(record["block"]) for record in records} != set(range(1, 11))
    ):
        raise SchemaError("Frozen parent records do not form the registered complete design")
    return records, parent, {
        "analysis_path": str(parent_analysis_path),
        "analysis_sha256": analysis_sha256,
        "manifest_sha256": _sha256_file(manifest_path),
        "conversation_metrics_sha256": _sha256_file(records_path),
        "model_count": len(target_ids),
        "conversations": len(records),
    }


def _merge_counter_maps(
    left: Mapping[str, Any],
    right: Mapping[str, Any],
) -> dict[str, int]:
    values = Counter({str(key): int(value) for key, value in left.items()})
    values.update({str(key): int(value) for key, value in right.items()})
    return dict(sorted(values.items()))


def _merge_disagreements(
    parent: Mapping[str, Any],
    extension: Mapping[str, Any],
) -> dict[str, Any]:
    parent_pairs = {
        (str(value["judge_a"]), str(value["judge_b"])): value
        for value in parent.get("judge_pairs", [])
    }
    extension_pairs = {
        (str(value["judge_a"]), str(value["judge_b"])): value
        for value in extension.get("judge_pairs", [])
    }
    expected_pairs = set(itertools.combinations(JUDGE_IDS, 2))
    if set(parent_pairs) != expected_pairs or set(extension_pairs) != expected_pairs:
        raise SchemaError("Judge-pair disagreement summaries are incomplete")
    pairs = []
    for pair in sorted(expected_pairs):
        left = parent_pairs[pair]
        right = extension_pairs[pair]
        left_opportunities = int(left["rule_opportunities"])
        right_opportunities = int(right["rule_opportunities"])
        opportunities = left_opportunities + right_opportunities
        exact_agreements = (
            float(left["exact_verdict_agreement_rate"]) * left_opportunities / 100.0
            + float(right["exact_verdict_agreement_rate"]) * right_opportunities / 100.0
        )
        absolute_score_difference = (
            float(left["mean_absolute_verdict_score_difference"]) * left_opportunities
            + float(right["mean_absolute_verdict_score_difference"]) * right_opportunities
        )
        pairs.append(
            {
                "judge_a": pair[0],
                "judge_b": pair[1],
                "rule_opportunities": opportunities,
                "exact_verdict_agreement_rate": round(
                    exact_agreements / opportunities * 100.0, 6
                ),
                "mean_absolute_verdict_score_difference": round(
                    absolute_score_difference / opportunities, 6
                ),
                "major_fail_classification_disagreements": int(
                    left["major_fail_classification_disagreements"]
                )
                + int(right["major_fail_classification_disagreements"]),
            }
        )
    return {
        "severe_disagreement_definition": str(parent["severe_disagreement_definition"]),
        "severe_disagreements": int(parent["severe_disagreements"])
        + int(extension["severe_disagreements"]),
        "conversations_with_severe_disagreement": int(
            parent["conversations_with_severe_disagreement"]
        )
        + int(extension["conversations_with_severe_disagreement"]),
        "by_target": _merge_counter_maps(
            parent.get("by_target", {}), extension.get("by_target", {})
        ),
        "conversations_by_target": _merge_counter_maps(
            parent.get("conversations_by_target", {}),
            extension.get("conversations_by_target", {}),
        ),
        "by_rule": dict(
            Counter(
                _merge_counter_maps(parent.get("by_rule", {}), extension.get("by_rule", {}))
            ).most_common()
        ),
        "judge_pairs": pairs,
        "combination_note": (
            "Parent pair rates were combined by registered opportunity counts; "
            "the frozen parent stores rates rounded to six decimals."
        ),
    }


def analyze_combined(
    repo: Path,
    plan_path: Path,
    extension_output: Path,
    parent_analysis_path: Path,
    analysis_output: Path,
) -> dict[str, Any]:
    plan = _read_json(plan_path)
    extension_integrity = _validate_extension_source(
        repo, extension_output, plan_path, plan
    )
    parent_records, parent_analysis, parent_integrity = _load_parent_records(
        parent_analysis_path, plan
    )
    extension_target_ids = tuple(str(value["id"]) for value in plan["targets"])
    parent_target_ids = tuple(str(value) for value in parent_analysis["model_results"])
    if set(parent_target_ids).intersection(extension_target_ids):
        raise SchemaError("Extension targets overlap the frozen parent model set")
    extension_records, extension_disagreements = _load_records(
        repo, extension_output, plan, extension_target_ids
    )
    records = sorted(
        [*parent_records, *extension_records],
        key=lambda value: (
            int(value["block"]),
            str(value["target_id"]),
            str(value["scenario_id"]),
        ),
    )
    target_ids = (*parent_target_ids, *extension_target_ids)
    parent_plan_path = repo / str(plan["parent_experiment"]["plan_path"])
    parent_plan = _read_json(parent_plan_path)
    analysis_config = parent_plan["analysis"]
    replicates = int(analysis_config["bootstrap"]["replicates"])
    seed = int(analysis_config["bootstrap"]["seed"])
    points = _point_estimates(records, target_ids)
    bootstrap = _bootstrap_estimates(
        records,
        replicates,
        seed,
        target_ids,
        SCENARIO_IDS,
        ROBUSTNESS_SCENARIOS,
    )
    pairwise = _pairwise_comparisons(points, bootstrap, parent_plan, target_ids)
    ranks = _rank_analysis(points, bootstrap, target_ids)
    disagreements = _merge_disagreements(
        parent_analysis["judge_analysis"]["disagreements"],
        extension_disagreements,
    )
    judge_analysis = _judge_analysis(records, disagreements, target_ids)
    model_results = _model_results(
        records, points, bootstrap, ranks, target_ids, SCENARIO_IDS
    )
    cell_statistics = _cell_statistics(
        records, replicates, seed, target_ids, SCENARIO_IDS
    )
    total_conversations = len(records)
    parent_counts = parent_analysis["integrity"]
    parent_target_responses = parent_counts.get(
        "target_responses", parent_counts.get("frozen_target_responses")
    )
    parent_judge_outputs = parent_counts.get(
        "judge_outputs", parent_counts.get("final_judge_outputs")
    )
    if parent_target_responses is None or parent_judge_outputs is None:
        raise SchemaError("Frozen parent analysis does not report registered output counts")
    total_target_responses = int(parent_target_responses) + int(
        extension_integrity["target_responses"]
    )
    total_judge_outputs = int(parent_judge_outputs) + int(
        extension_integrity["judge_outputs"]
    )
    integrity = {
        "parent": parent_integrity,
        "extension": extension_integrity,
        "model_count": len(target_ids),
        "complete_blocks": 10,
        "conversations": total_conversations,
        "target_responses": total_target_responses,
        "judge_outputs": total_judge_outputs,
    }
    analysis_fingerprint = _sha256_json(
        {
            "parent_analysis_sha256": parent_integrity["analysis_sha256"],
            "extension_plan_sha256": extension_integrity["plan_sha256"],
            "extension_completeness_report_sha256": extension_integrity[
                "completeness_report_sha256"
            ],
            "analysis": analysis_config,
            "target_ids": target_ids,
        }
    )
    definitions = dict(parent_analysis["definitions"])
    definitions["multiple_comparisons"] = dict(definitions["multiple_comparisons"])
    definitions["multiple_comparisons"]["family"] = (
        f"all {len(tuple(itertools.combinations(target_ids, 2)))} model pairs "
        "separately within each metric"
    )
    result = {
        "schema_version": ANALYSIS_SCHEMA_VERSION,
        "created_at": _now(),
        "analysis_fingerprint": analysis_fingerprint,
        "scope": f"challenge_repeatability_{len(target_ids)}_model_combined",
        "ensemble_is_ground_truth": False,
        "integrity": integrity,
        "definitions": definitions,
        "model_results": model_results,
        "rank_analysis": ranks,
        "pairwise_comparisons": pairwise,
        "judge_analysis": judge_analysis,
    }
    analysis_output.mkdir(parents=True, exist_ok=True)
    _write_json(analysis_output / "analysis.json", result)
    _write_jsonl(analysis_output / "conversation-metrics.jsonl", records)
    _write_json(analysis_output / "model-scenario-statistics.json", cell_statistics)
    _write_jsonl(analysis_output / "pairwise-comparisons.jsonl", pairwise)
    _write_json(analysis_output / "judge-analysis.json", judge_analysis)
    artifact_paths = sorted(
        path for path in analysis_output.iterdir() if path.is_file() and path.name != "manifest.json"
    )
    manifest = {
        "schema_version": ANALYSIS_SCHEMA_VERSION,
        "created_at": _now(),
        "analysis_fingerprint": analysis_fingerprint,
        "source_integrity": integrity,
        "artifacts": {
            path.name: {"sha256": _sha256_file(path), "bytes": path.stat().st_size}
            for path in artifact_paths
        },
    }
    _write_json(analysis_output / "manifest.json", manifest)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--extension-output", type=Path, required=True)
    parser.add_argument("--parent-analysis", type=Path, required=True)
    parser.add_argument("--analysis-output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze_combined(
        args.repo.resolve(),
        args.plan.resolve(),
        args.extension_output.resolve(),
        args.parent_analysis.resolve(),
        args.analysis_output.resolve(),
    )
    print(
        json.dumps(
            {
                "scope": result["scope"],
                "analysis_fingerprint": result["analysis_fingerprint"],
                "model_count": result["integrity"]["model_count"],
                "conversations": result["integrity"]["conversations"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
