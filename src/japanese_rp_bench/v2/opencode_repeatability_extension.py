"""Run model extensions of the frozen OpenCode Challenge benchmark."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import yaml

from japanese_rp_bench.v2.opencode_calibration import snapshot_models
from japanese_rp_bench.v2.opencode_judge_audit_v21 import resolve_v21_rubric
from japanese_rp_bench.v2.opencode_repeatability import (
    JUDGE_IDS,
    SCENARIO_IDS,
    _judgment_artifact_paths,
    _load_packs,
    _read_json,
    _read_jsonl,
    _resolved_specs,
    _runtime_config,
    _sha256_file,
    _sha256_json,
    _validate_registered_reasoning,
    _write_json,
    audit_run,
)
from japanese_rp_bench.v2.runner import run_benchmark
from japanese_rp_bench.v2.runner import _generate_judgments, _load_model_specs
from japanese_rp_bench.v2.providers import ModelSpec
from japanese_rp_bench.v2.schemas import Conversation, SchemaError


DEFAULT_PLAN = Path("configs/opencode_qwen38_repeatability_extension_2026-08-05.json")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _load_plan(path: Path) -> dict[str, Any]:
    plan = _read_json(path)
    if not isinstance(plan, dict):
        raise SchemaError("Extension plan must be a JSON object")
    return plan


def _target_ids(plan: Mapping[str, Any]) -> tuple[str, ...]:
    targets = plan.get("targets")
    if not isinstance(targets, list) or not targets:
        raise SchemaError("Extension requires at least one target")
    target_ids = tuple(str(value.get("id", "")) for value in targets)
    if any(not target_id for target_id in target_ids) or len(set(target_ids)) != len(target_ids):
        raise SchemaError("Extension target IDs must be non-empty and unique")
    return target_ids


def _expected_counts(repo: Path, plan: Mapping[str, Any]) -> dict[str, int]:
    target_count = len(_target_ids(plan))
    _, by_scenario = _load_packs(repo, plan)
    target_responses_per_target = sum(
        len(by_scenario[scenario_id].scenarios[scenario_id].user_messages)
        for scenario_id in SCENARIO_IDS
    )
    registered_blocks = int((plan.get("design") or {}).get("registered_blocks", 0))
    conversations_per_block = target_count * len(SCENARIO_IDS)
    target_responses_per_block = target_count * target_responses_per_target
    judge_outputs_per_block = target_responses_per_block * len(JUDGE_IDS)
    return {
        "registered_blocks": registered_blocks,
        "targets_per_block": target_count,
        "conversations_per_block": conversations_per_block,
        "target_responses_per_block": target_responses_per_block,
        "judge_outputs_per_block": judge_outputs_per_block,
        "registered_conversations": conversations_per_block * registered_blocks,
        "registered_target_responses": target_responses_per_block * registered_blocks,
        "registered_judge_outputs": judge_outputs_per_block * registered_blocks,
        "model_scenario_generation_cells": target_count * len(SCENARIO_IDS),
    }


def _load_judge_amendment(
    repo: Path,
    amendment_path: Path,
    plan_path: Path,
) -> tuple[dict[str, Any], ModelSpec]:
    amendment = _read_json(amendment_path)
    if amendment.get("schema_version") != "1.0":
        raise SchemaError("Unsupported Judge execution amendment schema")
    base = amendment.get("base_plan")
    if not isinstance(base, Mapping):
        raise SchemaError("Judge execution amendment requires base_plan")
    expected_plan = repo / str(base.get("path", ""))
    if expected_plan.resolve() != plan_path.resolve():
        raise SchemaError("Judge execution amendment targets a different plan")
    if str(base.get("sha256", "")) != _sha256_file(plan_path):
        raise SchemaError("Judge execution amendment base plan hash mismatch")
    override = amendment.get("judge_override")
    if not isinstance(override, Mapping):
        raise SchemaError("Judge execution amendment requires judge_override")
    spec = ModelSpec.from_dict(override)
    if (
        spec.id != "judge-opencode-grok-4.5"
        or spec.provider != "xai"
        or spec.model != "grok-4.5"
        or spec.api_key_env != "XAI_API_KEY"
        or spec.reasoning != "low"
        or spec.input_price_per_million != 2.0
        or spec.output_price_per_million != 6.0
    ):
        raise SchemaError("Judge execution amendment must retain Grok 4.5 low via xAI")
    controls = amendment.get("cost_controls") or {}
    if (
        int(controls.get("automatic_request_retries", -1)) != 0
        or int(controls.get("judge_parse_retries", -1)) != 0
        or int(controls.get("workers", 0)) != 1
    ):
        raise SchemaError("Judge execution amendment cost controls have drifted")
    return amendment, spec


def _record_judge_amendment(
    output: Path,
    amendment_path: Path,
    amendment: Mapping[str, Any],
) -> None:
    manifest = _read_json(output / "manifest.json")
    record = {
        "id": str(amendment["amendment_id"]),
        "path": str(amendment_path),
        "sha256": _sha256_file(amendment_path),
        "provider": "xai",
        "model": "grok-4.5",
        "reasoning": "low",
    }
    existing = manifest.get("judge_execution_amendment")
    if existing is not None and existing != record:
        raise SchemaError("Output already records a different Judge execution amendment")
    manifest["judge_execution_amendment"] = record
    _write_json(output / "manifest.json", manifest)


def _apply_judge_amendment(
    config: dict[str, Any],
    amendment_path: Path,
    amendment: Mapping[str, Any],
) -> None:
    judges = config.get("models", {}).get("judges", [])
    override = dict(amendment["judge_override"])
    matches = [index for index, value in enumerate(judges) if value.get("id") == override["id"]]
    if len(matches) != 1:
        raise SchemaError("Runtime config must contain exactly one Grok 4.5 Judge")
    judges[matches[0]] = override
    config["execution_amendments"] = [
        {
            "id": str(amendment["amendment_id"]),
            "path": str(amendment_path),
            "sha256": _sha256_file(amendment_path),
        }
    ]
    config["notes"].append(
        "Grok 4.5 Judge routed through the official xAI API under a recorded execution amendment."
    )


def validate_plan(repo: Path, plan_path: Path, plan: Mapping[str, Any]) -> dict[str, Any]:
    if plan.get("schema_version") != "1.0":
        raise SchemaError("Unsupported repeatability extension schema")
    if plan.get("status") not in {
        "preregistered_before_qwen38_target_or_judge_api_calls",
        "preregistered_before_target_or_judge_api_calls",
    }:
        raise SchemaError("Extension must be frozen before paid API calls")
    parent = plan.get("parent_experiment")
    if not isinstance(parent, Mapping):
        raise SchemaError("Extension requires a parent experiment")
    for path_key, hash_key in (
        ("plan_path", "plan_sha256"),
        ("judge_v21_plan_path", "judge_v21_plan_sha256"),
    ):
        source = repo / str(parent[path_key])
        if _sha256_file(source) != parent[hash_key]:
            raise SchemaError(f"Frozen parent hash mismatch: {source}")
    published_path = parent.get("published_analysis_path")
    published_sha256 = parent.get("published_analysis_sha256")
    if published_path is not None:
        if not published_sha256:
            raise SchemaError("Published parent analysis requires a frozen hash")
        source = repo / str(published_path)
        if _sha256_file(source) != published_sha256:
            raise SchemaError(f"Frozen published analysis hash mismatch: {source}")

    scenarios = tuple(str(value) for value in plan.get("challenge_scenario_ids", []))
    if scenarios != SCENARIO_IDS:
        raise SchemaError("Extension must use the exact six Challenge scenarios")
    _load_packs(repo, plan)
    targets = plan.get("targets")
    target_ids = _target_ids(plan)
    parent_plan = _read_json(repo / str(parent["plan_path"]))
    parent_target_ids = {str(value.get("id")) for value in parent_plan.get("targets", [])}
    overlap = sorted(parent_target_ids.intersection(target_ids))
    if overlap:
        raise SchemaError(f"Extension targets already exist in the parent experiment: {overlap}")
    if not isinstance(targets, list):
        raise SchemaError("Extension targets must be a list")
    for raw in targets:
        _validate_registered_reasoning(raw)
    target_pilot = plan.get("target_reasoning_pilot") or {}
    if target_pilot.get("models") not in (None, []) or target_pilot.get("candidate_order") not in (None, []):
        raise SchemaError("Extension targets must freeze reasoning before the protocol pilot")
    judges = plan.get("judges")
    if not isinstance(judges, list) or tuple(str(value.get("id")) for value in judges) != JUDGE_IDS:
        raise SchemaError("Extension must retain the exact three fixed Judges")
    if any(_validate_registered_reasoning(value).reasoning != "low" for value in judges):
        raise SchemaError("All extension Judges must retain low reasoning")

    generation = plan.get("generation_policy") or {}
    if generation.get("use_balance") is not False or generation.get("automatic_balance_fallback") is not False:
        raise SchemaError("Extension must keep automatic balance fallback disabled")
    if int(generation.get("target_max_output_tokens", 0)) != 4096:
        raise SchemaError("Extension target output limit must remain 4096")
    judge_policy = plan.get("judge_policy") or {}
    if judge_policy.get("rubric_version") != "challenge-judge-audit-v2.1":
        raise SchemaError("Extension must use Judge rubric v2.1")
    if int(judge_policy.get("challenge_max_output_tokens", 0)) != 8192:
        raise SchemaError("Extension Judge output limit must remain 8192")

    design = plan.get("design") or {}
    expected = plan.get("expected_outputs") or {}
    counts = _expected_counts(repo, plan)
    if counts["registered_blocks"] != 10:
        raise SchemaError("Extension requires ten registered blocks")
    for key in (
        "targets_per_block",
        "conversations_per_block",
        "target_responses_per_block",
        "judge_outputs_per_block",
    ):
        if int(design.get(key, 0)) != counts[key]:
            raise SchemaError(f"Extension design count has drifted: {key}")
    for key in (
        "registered_conversations",
        "registered_target_responses",
        "registered_judge_outputs",
        "model_scenario_generation_cells",
    ):
        if int(expected.get(key, 0)) != counts[key]:
            raise SchemaError(f"Extension expected output count has drifted: {key}")
    if int(expected.get("generations_per_cell", 0)) != 10:
        raise SchemaError("Extension expected output counts have drifted")
    v21_path = repo / str(parent["judge_v21_plan_path"])
    rubric = resolve_v21_rubric(repo, _read_json(v21_path))
    if rubric.get("version") != judge_policy["rubric_version"]:
        raise SchemaError("Resolved Judge rubric version has drifted")
    result = {
        "status": "valid",
        "experiment_id": plan["experiment_id"],
        "targets": list(target_ids),
        "blocks": 10,
        "conversations": counts["registered_conversations"],
        "target_responses": counts["registered_target_responses"],
        "judge_outputs": counts["registered_judge_outputs"],
        "rubric_version": rubric["version"],
        "plan_sha256": _sha256_file(plan_path),
    }
    if len(target_ids) == 1:
        result["target"] = target_ids[0]
    return result


def build_schedule(repo: Path, plan: Mapping[str, Any]) -> dict[str, Any]:
    _, by_scenario = _load_packs(repo, plan)
    keys = [
        "|".join((target_id, by_scenario[scenario_id].id, scenario_id))
        for target_id in _target_ids(plan)
        for scenario_id in SCENARIO_IDS
    ]
    seed = int(plan["design"]["randomization"]["seed"])
    blocks = {
        f"block-{block:02d}": sorted(
            keys,
            key=lambda key: hashlib.sha256(f"{seed}|{block}|{key}".encode()).hexdigest(),
        )
        for block in range(11)
    }
    return {
        "schema_version": "1.0",
        "seed": seed,
        "algorithm": plan["design"]["randomization"]["algorithm"],
        "block_zero_is_protocol_pilot": True,
        "blocks": blocks,
        "schedule_sha256": _sha256_json(blocks),
    }


def prepare(repo: Path, plan_path: Path, output: Path, model_snapshot: Path) -> dict[str, Any]:
    plan = _load_plan(plan_path)
    validation = validate_plan(repo, plan_path, plan)
    snapshot = _read_json(model_snapshot)
    required = {
        str(value["model"])
        for value in [*plan["targets"], *plan["judges"]]
        if str(value.get("provider")) == "opencode_go"
    }
    available = {str(value) for value in snapshot.get("model_ids", [])}
    missing = sorted(required - available)
    if missing:
        raise SchemaError(f"Extension models missing from current OpenCode snapshot: {missing}")
    schedule = build_schedule(repo, plan)
    fingerprint = _sha256_json({
        "plan_sha256": validation["plan_sha256"],
        "model_snapshot_sha256": _sha256_file(model_snapshot),
        "schedule_sha256": schedule["schedule_sha256"],
    })
    manifest_path = output / "manifest.json"
    if manifest_path.is_file():
        manifest = _read_json(manifest_path)
        if manifest.get("experiment_fingerprint") != fingerprint:
            raise SchemaError("Existing extension output has a different fingerprint")
        return manifest
    if output.exists():
        unexpected = [
            path for path in output.iterdir() if path.resolve() != model_snapshot.resolve()
        ]
        if unexpected:
            raise SchemaError(f"Extension output must be empty: {output}")
    output.mkdir(parents=True, exist_ok=True)
    destination = output / "model-snapshot.json"
    if destination.resolve() != model_snapshot.resolve():
        shutil.copyfile(model_snapshot, destination)
    _write_json(output / "schedule.json", schedule)
    manifest = {
        "schema_version": "1.0",
        "experiment_id": plan["experiment_id"],
        "status": "prepared_pending_protocol_pilot",
        "prepared_at": _now(),
        "experiment_fingerprint": fingerprint,
        "plan": {"path": str(plan_path), "sha256": validation["plan_sha256"]},
        "model_snapshot": {"path": str(model_snapshot), "sha256": _sha256_file(model_snapshot)},
        "schedule_sha256": schedule["schedule_sha256"],
        "use_balance_confirmed_off": False,
        "blocks": {},
    }
    _write_json(manifest_path, manifest)
    return manifest


def _require_prepared(output: Path, plan_path: Path) -> dict[str, Any]:
    manifest = _read_json(output / "manifest.json")
    if manifest.get("plan", {}).get("sha256") != _sha256_file(plan_path):
        raise SchemaError("Prepared extension does not match the current plan")
    return manifest


def _runtime(
    repo: Path,
    plan: Mapping[str, Any],
    schedule: list[str],
    amendment_path: Path | None = None,
    amendment: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    config = _runtime_config(repo, plan, schedule, {"selected_reasoning": {}})
    parent = plan["parent_experiment"]
    v21_plan = _read_json(repo / str(parent["judge_v21_plan_path"]))
    config["evaluation"]["challenge_judge_rubric"] = resolve_v21_rubric(repo, v21_plan)
    config["notes"].append(
        f"{len(_target_ids(plan))}-model repeatability extension; judgments use v2.1 directly."
    )
    if amendment_path is not None and amendment is not None:
        _apply_judge_amendment(config, amendment_path, amendment)
    return config


def _audit_extension(run_root: Path, plan: Mapping[str, Any]) -> dict[str, Any]:
    audit = audit_run(run_root, plan, {"selected_reasoning": {}})
    judgment_paths, _ = _judgment_artifact_paths(run_root)
    judgments = [item for path in judgment_paths for item in _read_jsonl(path)]
    rubric_versions = sorted({
        str(item.get("metadata", {}).get("rubric_version")) for item in judgments
    })
    audit["rubric_versions"] = rubric_versions
    audit["passed"] = audit["passed"] and rubric_versions == ["challenge-judge-audit-v2.1"]
    return audit


def _plan_with_judge_amendment(
    plan: Mapping[str, Any],
    amendment: Mapping[str, Any] | None,
) -> dict[str, Any]:
    effective = json.loads(json.dumps(plan))
    if amendment is None:
        return effective
    override = dict(amendment["judge_override"])
    override["reasoning_request"] = {"reasoning": {"effort": "low"}}
    judges = effective["judges"]
    matches = [index for index, value in enumerate(judges) if value.get("id") == override["id"]]
    if len(matches) != 1:
        raise SchemaError("Plan must contain exactly one amended Grok 4.5 Judge")
    judges[matches[0]] = override
    return effective


def _audit_extension_with_amendment(
    run_root: Path,
    plan: Mapping[str, Any],
    amendment: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return _audit_extension(run_root, _plan_with_judge_amendment(plan, amendment))


def close_protocol_pilot(
    repo: Path,
    plan_path: Path,
    output: Path,
    amendment_path: Path,
) -> dict[str, Any]:
    """Close an already complete mixed-route pilot without making API calls."""

    plan = _load_plan(plan_path)
    validate_plan(repo, plan_path, plan)
    _require_prepared(output, plan_path)
    amendment, _ = _load_judge_amendment(repo, amendment_path, plan_path)
    _record_judge_amendment(output, amendment_path, amendment)
    run_root = output / "protocol-pilot" / "run"
    run_manifest = _read_json(run_root / "manifest.json")
    if run_manifest.get("status") != "complete":
        raise SchemaError("Protocol pilot run manifest must already be complete")
    audit = _audit_extension_with_amendment(run_root, plan, amendment)
    _write_json(output / "protocol-pilot" / "audit.json", audit)
    if not audit["passed"]:
        raise SchemaError("Amended protocol pilot audit failed")
    manifest = _read_json(output / "manifest.json")
    manifest["protocol_pilot"] = {
        "audit": str(output / "protocol-pilot" / "audit.json"),
        "audit_sha256": _sha256_file(output / "protocol-pilot" / "audit.json"),
    }
    manifest["status"] = "protocol_pilot_complete"
    manifest["use_balance_confirmed_off"] = True
    _write_json(output / "manifest.json", manifest)
    return audit


def _run(
    repo: Path,
    plan_path: Path,
    output: Path,
    block: int,
    workers: int,
    confirm_use_balance_off: bool,
    amendment_path: Path | None = None,
) -> dict[str, Any]:
    if not confirm_use_balance_off:
        raise SchemaError("Paid extension calls require explicit confirmation that Use balance is OFF")
    plan = _load_plan(plan_path)
    validate_plan(repo, plan_path, plan)
    manifest = _require_prepared(output, plan_path)
    amendment = None
    recorded_amendment = manifest.get("judge_execution_amendment")
    if block > 0 and recorded_amendment is not None and amendment_path is None:
        raise SchemaError("Registered blocks require the recorded Judge execution amendment")
    if amendment_path is not None:
        amendment, _ = _load_judge_amendment(repo, amendment_path, plan_path)
        if workers != 1:
            raise SchemaError("Paid xAI Judge execution requires workers=1")
        _record_judge_amendment(output, amendment_path, amendment)
    elif any(str(value.get("provider")) == "xai" for value in plan["judges"]) and workers != 1:
        raise SchemaError("Paid xAI Judge execution requires workers=1")
    if block > 0:
        pilot = _read_json(output / "protocol-pilot" / "audit.json")
        if pilot.get("passed") is not True:
            raise SchemaError("A passing protocol pilot is required before registered blocks")
    block_id = f"block-{block:02d}"
    schedule = _read_json(output / "schedule.json")["blocks"][block_id]
    config = _runtime(repo, plan, schedule, amendment_path, amendment)
    config_path = output / "runtime-configs" / f"{block_id}.yaml"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8")
    run_root = output / ("protocol-pilot/run" if block == 0 else f"blocks/{block_id}")
    try:
        run_benchmark(config_path, run_root, workers=workers)
    finally:
        if (run_root / "manifest.json").is_file():
            audit = _audit_extension_with_amendment(run_root, plan, amendment)
            audit_path = (
                output / "protocol-pilot" / "audit.json"
                if block == 0
                else run_root / "repeatability-audit.json"
            )
            _write_json(audit_path, audit)
            manifest = _read_json(output / "manifest.json")
            manifest["use_balance_confirmed_off"] = True
            if block == 0:
                manifest["protocol_pilot"] = {
                    "audit": str(audit_path),
                    "audit_sha256": _sha256_file(audit_path),
                }
                manifest["status"] = "protocol_pilot_complete" if audit["passed"] else "protocol_pilot_failed"
            else:
                manifest.setdefault("blocks", {})[block_id] = {
                    "status": "complete" if audit["passed"] else "incomplete",
                    "audit": str(audit_path),
                    "audit_sha256": _sha256_file(audit_path),
                }
                complete = sum(value["status"] == "complete" for value in manifest["blocks"].values())
                manifest["status"] = f"registered_blocks_{complete}_complete"
            _write_json(output / "manifest.json", manifest)
    audit = _read_json(
        output / "protocol-pilot" / "audit.json"
        if block == 0
        else run_root / "repeatability-audit.json"
    )
    if not audit["passed"]:
        raise SchemaError(f"Extension {block_id} is incomplete; resume with the same command")
    return audit


def verify(repo: Path, plan_path: Path, output: Path) -> dict[str, Any]:
    plan = _load_plan(plan_path)
    validate_plan(repo, plan_path, plan)
    manifest = _require_prepared(output, plan_path)
    audits = []
    for block in range(1, 11):
        path = output / "blocks" / f"block-{block:02d}" / "repeatability-audit.json"
        audits.append(_read_json(path) if path.is_file() else {"passed": False})
    result = {
        "schema_version": "1.0",
        "created_at": _now(),
        "passed": all(value.get("passed") is True for value in audits),
        "complete_blocks": sum(value.get("passed") is True for value in audits),
        "conversations": sum(int(value.get("conversations", 0)) for value in audits),
        "target_responses": sum(int(value.get("target_responses", 0)) for value in audits),
        "judge_outputs": sum(int(value.get("judge_outputs", 0)) for value in audits),
        "expected": plan["expected_outputs"],
    }
    expected = plan["expected_outputs"]
    result["passed"] = result["passed"] and all(
        int(result[key]) == int(expected[f"registered_{key}"])
        for key in ("conversations", "target_responses", "judge_outputs")
    )
    _write_json(output / "completeness-report.json", result)
    manifest["completeness_report"] = {
        "path": str(output / "completeness-report.json"),
        "sha256": _sha256_file(output / "completeness-report.json"),
        "passed": result["passed"],
    }
    if result["passed"]:
        manifest["status"] = "registered_10_blocks_complete_pending_combined_analysis"
    _write_json(output / "manifest.json", manifest)
    return result


def run_single_judge(
    repo: Path,
    plan_path: Path,
    output: Path,
    block: int,
    judge_id: str,
    workers: int,
    confirm_use_balance_off: bool,
    amendment_path: Path | None = None,
    probe_one: bool = False,
) -> dict[str, Any]:
    """Resume one fixed Judge independently without changing frozen conversations."""

    if not confirm_use_balance_off:
        raise SchemaError("Judge resume requires explicit confirmation that Use balance is OFF")
    plan = _load_plan(plan_path)
    validate_plan(repo, plan_path, plan)
    _require_prepared(output, plan_path)
    amendment = None
    amended_spec = None
    if amendment_path is not None:
        amendment, amended_spec = _load_judge_amendment(repo, amendment_path, plan_path)
        if judge_id != amended_spec.id:
            raise SchemaError("The xAI amendment may only be used for the Grok 4.5 Judge")
        if workers != 1:
            raise SchemaError("Paid xAI Judge execution requires workers=1")
        _record_judge_amendment(output, amendment_path, amendment)
    block_id = f"block-{block:02d}"
    config_path = output / "runtime-configs" / f"{block_id}.yaml"
    if not config_path.is_file():
        raise SchemaError(f"Runtime config is missing for {block_id}")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    judges = {spec.id: spec for spec in _load_model_specs(config, "judges")}
    if judge_id not in judges:
        raise SchemaError(f"Unknown fixed Judge: {judge_id}")
    if amended_spec is not None:
        judges[judge_id] = amended_spec
    if judges[judge_id].provider == "xai" and workers != 1:
        raise SchemaError("Paid xAI Judge execution requires workers=1")
    run_root = output / ("protocol-pilot/run" if block == 0 else f"blocks/{block_id}")
    run_manifest = _read_json(run_root / "manifest.json")
    run_fingerprint = str(run_manifest["run_fingerprint"])
    _, by_scenario = _load_packs(repo, plan)
    target_ids = _target_ids(plan)
    conversation_paths = sorted(
        path
        for target_id in target_ids
        for path in (run_root / "conversations" / target_id).glob("*.json")
    )
    expected_counts = _expected_counts(repo, plan)
    if len(conversation_paths) != expected_counts["conversations_per_block"]:
        raise SchemaError(
            f"Expected {expected_counts['conversations_per_block']} frozen conversations for {block_id}"
        )
    loaded_conversations = {
        path: Conversation.from_dict(_read_json(path)) for path in conversation_paths
    }
    conversation_paths.sort(key=lambda path: (len(loaded_conversations[path].turns), path.name))
    before_completed = sum(
        str(item.get("judge_id")) == judge_id
        for path in _judgment_artifact_paths(run_root)[0]
        for item in _read_jsonl(path)
    )

    def judge_conversation(conversation_path: Path, *, final_turn_only: bool = False) -> None:
        conversation = loaded_conversations[conversation_path]
        scenario = by_scenario[conversation.scenario_id].scenarios[conversation.scenario_id]
        role = by_scenario[conversation.scenario_id].roles[scenario.role_id]
        judgment_path = (
            run_root
            / "judgments"
            / conversation_path.relative_to(run_root / "conversations").with_suffix(".jsonl")
        )
        _generate_judgments(
            judgment_path,
            role,
            scenario,
            conversation,
            [judges[judge_id]],
            int(config["evaluation"]["judge_max_output_tokens"]),
            run_fingerprint,
            final_turn_only=final_turn_only,
            audit_rubric=config["evaluation"]["challenge_judge_rubric"],
        )
    if probe_one:
        judge_conversation(conversation_paths[0], final_turn_only=True)
    elif workers == 1:
        for path in conversation_paths:
            judge_conversation(path)
    else:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = [executor.submit(judge_conversation, path) for path in conversation_paths]
            for future in as_completed(futures):
                future.result()
    judgment_paths, _ = _judgment_artifact_paths(run_root)
    completed = sum(
        str(item.get("judge_id")) == judge_id
        for path in judgment_paths
        for item in _read_jsonl(path)
    )
    calls = [
        call
        for path in judgment_paths
        for item in _read_jsonl(path)
        if str(item.get("judge_id")) == judge_id
        for call in item.get("metadata", {}).get("calls", [])
        if isinstance(call, Mapping)
    ]
    actual_costs = [
        float(call["provider_reported_cost_usd"])
        for call in calls
        if call.get("provider_reported_cost_usd") is not None
    ]
    estimated_cost = 0.0
    for call in calls:
        estimated_cost += (
            int(call.get("input_tokens", 0))
            * judges[judge_id].input_price_per_million
            + int(call.get("output_tokens", 0))
            * judges[judge_id].output_price_per_million
        ) / 1_000_000
    new_completed = completed - before_completed
    expected_judgments = expected_counts["target_responses_per_block"]
    passed = new_completed == 1 if probe_one else completed == expected_judgments
    result = {
        "schema_version": "1.0",
        "updated_at": _now(),
        "block": block_id,
        "judge_id": judge_id,
        "completed": completed,
        "expected": expected_judgments,
        "new_completed": new_completed,
        "mode": "single-paid-call-probe" if probe_one else "full-judge-resume",
        "passed": passed,
        "rubric_version": "challenge-judge-audit-v2.1",
        "provider": judges[judge_id].provider,
        "input_tokens": sum(int(call.get("input_tokens", 0)) for call in calls),
        "output_tokens": sum(int(call.get("output_tokens", 0)) for call in calls),
        "estimated_list_cost_usd": round(estimated_cost, 6),
        "provider_reported_cost_usd": (
            round(sum(actual_costs), 6) if len(actual_costs) == len(calls) and calls else None
        ),
    }
    suffix = "probe" if probe_one else "progress"
    progress_path = output / ("protocol-pilot" if block == 0 else f"blocks/{block_id}") / f"{judge_id}-{suffix}.json"
    _write_json(progress_path, result)
    if not result["passed"]:
        raise SchemaError(f"Judge {judge_id} is incomplete; resume with the same command")
    return result


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=_repo_root())
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate-plan")
    snapshot = sub.add_parser("snapshot-models")
    snapshot.add_argument("--output", type=Path, required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("--output", type=Path, required=True)
    prep.add_argument("--model-snapshot", type=Path, required=True)
    pilot = sub.add_parser("run-pilot")
    pilot.add_argument("--output", type=Path, required=True)
    pilot.add_argument("--workers", type=int, default=1)
    pilot.add_argument("--confirm-use-balance-off", action="store_true")
    close_pilot = sub.add_parser("close-pilot")
    close_pilot.add_argument("--output", type=Path, required=True)
    close_pilot.add_argument("--judge-amendment", type=Path, required=True)
    block = sub.add_parser("run-block")
    block.add_argument("--output", type=Path, required=True)
    block.add_argument("--block", type=int, required=True, choices=range(1, 11))
    block.add_argument("--workers", type=int, default=1)
    block.add_argument("--confirm-use-balance-off", action="store_true")
    block.add_argument("--judge-amendment", type=Path)
    check = sub.add_parser("verify")
    check.add_argument("--output", type=Path, required=True)
    judge = sub.add_parser("run-judge")
    judge.add_argument("--output", type=Path, required=True)
    judge.add_argument("--block", type=int, required=True, choices=range(0, 11))
    judge.add_argument("--judge", required=True, choices=JUDGE_IDS)
    judge.add_argument("--workers", type=int, default=2)
    judge.add_argument("--confirm-use-balance-off", action="store_true")
    judge.add_argument("--judge-amendment", type=Path)
    judge.add_argument("--probe-one", action="store_true")
    return parser


def main() -> None:
    args = _parser().parse_args()
    repo = args.repo.resolve()
    plan_path = args.plan if args.plan.is_absolute() else repo / args.plan
    if args.command == "validate-plan":
        result = validate_plan(repo, plan_path, _load_plan(plan_path))
    elif args.command == "snapshot-models":
        result = snapshot_models(args.output.resolve())
    elif args.command == "prepare":
        result = prepare(repo, plan_path, args.output.resolve(), args.model_snapshot.resolve())
    elif args.command == "run-pilot":
        result = _run(repo, plan_path, args.output.resolve(), 0, args.workers, args.confirm_use_balance_off)
    elif args.command == "close-pilot":
        result = close_protocol_pilot(
            repo,
            plan_path,
            args.output.resolve(),
            args.judge_amendment.resolve(),
        )
    elif args.command == "run-block":
        amendment_path = None if args.judge_amendment is None else args.judge_amendment.resolve()
        result = _run(
            repo,
            plan_path,
            args.output.resolve(),
            args.block,
            args.workers,
            args.confirm_use_balance_off,
            amendment_path,
        )
    elif args.command == "run-judge":
        result = run_single_judge(
            repo,
            plan_path,
            args.output.resolve(),
            args.block,
            args.judge,
            args.workers,
            args.confirm_use_balance_off,
            None if args.judge_amendment is None else args.judge_amendment.resolve(),
            args.probe_one,
        )
    else:
        result = verify(repo, plan_path, args.output.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
