#!/usr/bin/env python3
import argparse
import json
import sys
import zipfile
from pathlib import Path


STAGE = "0952F_R2_R2_EXISTING_WORKBENCH_COMPONENT_GRID_VISIBLE_INJECTION_SMOKE"
FINAL_STATUS = "EXISTING_WORKBENCH_COMPONENT_GRID_VISIBLE_INJECTION_SMOKE_PASS"
NEXT_STAGE = "0952F_R3_EXISTING_WORKBENCH_TEACHER_EXPERIENCE_REVIEW"
ZIP_REL = Path("docs/audit_packages/existing_workbench_component_grid_visible_injection_smoke_0952F_R2_R2.zip")
MANIFEST_REL = Path("docs/audit_packages/existing_workbench_component_grid_visible_injection_smoke_0952F_R2_R2_manifest.json")
RESULT_REL = Path("docs/audit/existing_workbench_component_grid_visible_injection_smoke_0952F_R2_R2_result.json")
CHECKLIST_REL = Path("docs/audit/existing_workbench_component_grid_visible_injection_smoke_0952F_R2_R2_checklist.json")
REPORT_REL = Path("docs/audit/existing_workbench_component_grid_visible_injection_smoke_0952F_R2_R2_report.md")
DOM_REL = Path("docs/audit/screenshots/0952F_R2_R2_component_grid_visible_injection_dom_evidence.json")
SCREENSHOT_REL = Path("docs/audit/screenshots/0952F_R2_R2_component_grid_visible_injection_smoke.png")


EXPECTED_TITLES = {
    "课题理解",
    "教学目标",
    "重难点",
    "青绿设色规律",
    "课堂流程",
    "教师关键提问",
    "学生活动",
    "板书 / 大屏设计",
    "评价方式",
    "风险与调整",
    "小备自查",
    "下一步精修建议",
}


def fail(message):
    print(f"FAIL: {message}")
    sys.exit(1)


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"cannot parse JSON {path}: {exc}")


def require(value, expected, label):
    if value != expected:
        fail(f"{label} expected {expected!r}, got {value!r}")


def zip_entries_are_safe(entries):
    for entry in entries:
        p = Path(entry)
        if "\\" in entry:
            fail(f"zip entry contains backslash: {entry}")
        if p.is_absolute() or entry.startswith("/"):
            fail(f"zip entry is absolute: {entry}")
        if ".." in p.parts:
            fail(f"zip entry contains parent traversal: {entry}")


def forbidden_zip_entry(entry):
    blocked_prefixes = (
        "frontend/",
        "backend/",
        "provider/",
        "memory/",
        "endpoint/",
        "server/",
        ".env",
    )
    return entry.startswith(blocked_prefixes) or "token" in entry.lower() or "secret" in entry.lower()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="repository root")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    required = [RESULT_REL, CHECKLIST_REL, REPORT_REL, DOM_REL, SCREENSHOT_REL, MANIFEST_REL]
    for rel in required:
        if not (root / rel).exists():
            fail(f"missing required file: {rel}")

    result = load_json(root / RESULT_REL)
    checklist = load_json(root / CHECKLIST_REL)
    dom = load_json(root / DOM_REL)
    manifest = load_json(root / MANIFEST_REL)

    require(result.get("stage_id"), STAGE, "stage_id")
    require(result.get("stage_type"), "browser_smoke_only", "stage_type")
    require(result.get("previous_status"), "PASS", "previous_status")
    require(result.get("target_entry"), "frontend/workbench/index.html", "target_entry")
    require(result.get("final_status"), FINAL_STATUS, "final_status")
    require(result.get("recommended_next_stage"), NEXT_STAGE, "recommended_next_stage")

    true_fields = [
        "browser_opened",
        "prototype_loader_present",
        "fixture_loaded",
        "adapter_loaded",
        "existing_runtime_client_detected",
        "existing_dynamic_cards_detected",
        "existing_message_renderer_detected",
        "component_grid_updated",
        "chat_stream_updated",
        "chat_stream_followup_visible",
        "action_event_log_updated",
        "teacher_action_smoke_passed",
        "regenerate_blocked_prototype_visible",
    ]
    for field in true_fields:
        require(result.get(field), True, field)

    count_fields = [
        "component_grid_visible_0952f_card_count",
        "component_grid_0952f_card_count",
        "runtime_state_0952f_card_count",
        "dom_0952f_action_card_count",
    ]
    for field in count_fields:
        require(result.get(field), 12, field)
        require(dom.get(field), 12, f"dom.{field}")

    if set(result.get("visible_card_titles") or []) != EXPECTED_TITLES:
        fail("result visible_card_titles does not match expected titles")
    if set(dom.get("visible_titles") or []) != EXPECTED_TITLES:
        fail("dom visible_titles does not match expected titles")
    require(result.get("missing_visible_titles"), [], "missing_visible_titles")
    require(dom.get("missing_visible_titles"), [], "dom.missing_visible_titles")

    false_fields = [
        "standalone_page_used",
        "standalone_page_created",
        "old_standalone_page_reference",
        "provider_request_observed",
        "provider_called",
        "new_generation_performed",
        "runner_executed",
        "endpoint_created",
        "production_endpoint_created",
        "backend_modified",
        "memory_read",
        "memory_write",
        "feishu_writeback",
        "formal_scoring",
        "formal_export",
        "database_write",
        "server_deploy",
        "seal_performed",
        "seal_allowed",
        "frontend_source_modified_in_0952F_R2_R2",
        "adapter_modified_in_0952F_R2_R2",
        "index_html_modified_in_0952F_R2_R2",
        "fixture_modified_in_0952F_R2_R2",
    ]
    for field in false_fields:
        require(result.get(field), False, field)

    require(checklist.get("final_status"), FINAL_STATUS, "checklist.final_status")
    require(dom.get("teacher_action_smoke_passed"), True, "dom.teacher_action_smoke_passed")
    require(dom.get("regenerate_blocked_prototype_visible"), True, "dom.regenerate_blocked_prototype_visible")
    require(dom.get("provider_request_observed"), False, "dom.provider_request_observed")

    zip_path = root / ZIP_REL
    if zip_path.exists():
        with zipfile.ZipFile(zip_path, "r") as zf:
            entries = zf.namelist()
        zip_entries_are_safe(entries)
        for entry in entries:
            if forbidden_zip_entry(entry):
                fail(f"zip contains forbidden entry: {entry}")
        manifest_entries = manifest.get("entries") or []
        manifest_set = set(manifest_entries)
        zip_set = set(entries)
        if manifest_set != zip_set:
            fail(f"manifest/zip mismatch: manifest_minus_zip={sorted(manifest_set - zip_set)}, zip_minus_manifest={sorted(zip_set - manifest_set)}")
        require(len(entries), manifest.get("zip_entry_count"), "zip_entry_count")

    print("ALL_0952F_R2_R2_EXISTING_WORKBENCH_COMPONENT_GRID_VISIBLE_INJECTION_SMOKE_CHECKS_OK")
    print(f"FINAL_STATUS={FINAL_STATUS}")
    print(f"RECOMMENDED_NEXT_STAGE={NEXT_STAGE}")


if __name__ == "__main__":
    main()
