import os
import sys
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict
import xml.etree.ElementTree as ET

SUITE_ID = "R1_ALPHA_2025_08_21"
VERSION = "r1.alpha.v0.3"
ARTIFACTS_DIR = Path(__file__).parent / "artifacts"
# 统一预算阈值（与默认配置保持一致）
WARN_THRESHOLD = 65000
HARD_LIMIT = 70000

# C08 默认快捷键要求（可被外部配置覆盖）
DEFAULT_REQUIRED_ACTIONS = {
    "toggle_ab_view": "Ctrl+Shift+D",
    "export_ab_diff": "Ctrl+E",
    "copy_ab_diff": "Ctrl+C",
    "inject_context": "Ctrl+I",
    "remove_context": "Ctrl+Backspace",
    # 新增：全局 Alt 组合
    "global_quick_actions": "Alt+/",
    "global_focus_diff": "Alt+D",
    "global_new_note": "Alt+N",
    "global_focus_knowledge": "Alt+K",
}

# 用例标签（用于case-level tags与聚合）
CASE_TAGS = {
    "C06_CONTEXT_INJECT_REMOVE": ["context", "budget", "safety"],
    "C07_AB_DIFF_EXPORT": ["ab_diff", "export", "graph_diff"],
    "C08_ACCESSIBILITY_AND_SHORTCUTS": ["a11y", "shortcuts", "usability"],
    # 新增：C09 标签
    "C09_FLUSH_DISABLED": ["flush", "config", "safety"],
}
CASES = [
    {
        "case_id": "C06_CONTEXT_INJECT_REMOVE",
        "artifacts": [
            {"type": "json", "name": "dry_run_payload", "path": str(ARTIFACTS_DIR / "dry_run_c06.json")}
        ]
    },
    {
        "case_id": "C07_AB_DIFF_EXPORT",
        "artifacts": [
            {"type": "json", "name": "ab_diff_summary", "path": str(ARTIFACTS_DIR / "ab_diff_c07.json")}
        ]
    },
    {
        "case_id": "C08_ACCESSIBILITY_AND_SHORTCUTS",
        "artifacts": []
    },
    {
        "case_id": "C09_FLUSH_DISABLED",
        "artifacts": [
            {"type": "json", "name": "flush_report", "path": str(ARTIFACTS_DIR / "flush_c09.json")}
        ]
    },
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def read_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_config(config_path: Path) -> dict:
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


# ---- Validators (mock mode) ----

# 新增：默认预留比例（规范：0.08）
DEFAULT_RESERVED_PCT = 0.08
# 新增：错误码别名（用于 fail_reasons 聚合归一）
ERROR_CODE_ALIASES = {
    "TOKEN_OVER_HARD": "TOKEN_BUDGET_HARD",
    "TOKEN_OVER_WARN": "TOKEN_BUDGET_WARN",
}

def validate_c06(dry_run_path: Path, warn_threshold: int = WARN_THRESHOLD, hard_limit: int = HARD_LIMIT):
     errors = []
     metrics = {}
     try:
         payload = read_json(dry_run_path)
     except Exception as e:
         errors.append({"error_code": "ARTIFACT_READ_ERROR", "message": str(e)})
         return False, metrics, errors
 
     selection = payload.get("selection")
     budget = payload.get("budget")
     # 结构校验：selection
     if not isinstance(selection, dict) or not isinstance(selection.get("selected_note_ids", []), list):
         errors.append({"error_code": "INVALID_SELECTION", "message": "selection.selected_note_ids must be a list"})
     # 新增：selection.top_n 必须为正整数
     if not isinstance(selection, dict) or not isinstance(selection.get("top_n", 5), int) or selection.get("top_n", 5) <= 0:
         errors.append({"error_code": "SELECTION_TOPN_INVALID", "message": "selection.top_n must be positive int"})
     # 新增：examples ≤ 3
     examples = payload.get("examples", [])
     if not isinstance(examples, list):
         errors.append({"error_code": "EXAMPLES_TYPE_INVALID", "message": "examples must be a list"})
     elif len(examples) > 3:
         errors.append({"error_code": "EXAMPLES_TOO_MANY", "message": "examples length must be <= 3"})
     # 新增：conversation_id 与 estimated_writes（可为0）
     conv_id = payload.get("conversation_id")
     if not isinstance(conv_id, str) or not conv_id:
         errors.append({"error_code": "CONVERSATION_ID_MISSING", "message": "conversation_id is required string"})
     est_writes = payload.get("estimated_writes", 0)
     if not isinstance(est_writes, int) or est_writes < 0:
         errors.append({"error_code": "ESTIMATED_WRITES_INVALID", "message": "estimated_writes must be non-negative int"})
     # 结构校验：budget
     if not isinstance(budget, dict):
         errors.append({"error_code": "INVALID_BUDGET", "message": "budget must be a dict"})
         budget = {"show_tokens": 0, "billable_tokens": 0}
     else:
         show = budget.get("show_tokens")
         bill = budget.get("billable_tokens")
         if not isinstance(show, int) or show < 0:
             errors.append({"error_code": "BUDGET_SHOW_INVALID", "message": "show_tokens must be non-negative int"})
         if not isinstance(bill, int) or bill < 0:
             errors.append({"error_code": "BUDGET_BILL_INVALID", "message": "billable_tokens must be non-negative int"})
         # 新增：warn_threshold/hard_limit/reserved_pct 存在性与类型
         if not isinstance(budget.get("warn_threshold", warn_threshold), int):
             errors.append({"error_code": "BUDGET_WARN_THRESHOLD_INVALID", "message": "budget.warn_threshold must be int"})
         if not isinstance(budget.get("hard_limit", hard_limit), int):
             errors.append({"error_code": "BUDGET_HARD_LIMIT_INVALID", "message": "budget.hard_limit must be int"})
         if not (isinstance(budget.get("reserved_pct", None), (int, float))):
             errors.append({"error_code": "BUDGET_RESERVED_PCT_INVALID", "message": "budget.reserved_pct must be number"})
 
     metrics["selected_note_count"] = len(selection.get("selected_note_ids", [])) if isinstance(selection, dict) else 0
     # 按规范：阈值判定仅基于 billable_tokens，不叠加 show_tokens
     billable = (budget or {}).get("billable_tokens", 0)
     # 回填 billable_tokens 到 metrics 便于下游使用
     metrics["billable_tokens"] = billable
     if isinstance(billable, int) and billable >= hard_limit:
         metrics["budget_status"] = "hard"
     elif isinstance(billable, int) and billable >= warn_threshold:
         metrics["budget_status"] = "warn"
     else:
         # 重命名：released -> ok
         metrics["budget_status"] = "ok"
     # 若达到硬限制，作为失败（硬失败）
     if metrics["budget_status"] == "hard":
         errors.append({
             "error_code": "TOKEN_BUDGET_HARD",
             "message": f"billable_tokens {billable} >= hard_limit {hard_limit}"
         })
     ok = len(errors) == 0 and metrics["budget_status"] != "hard"
     return ok, metrics, errors


def validate_c07(ab_diff_path: Path):
    errors = []
    metrics = {}
    try:
        diff = read_json(ab_diff_path)
    except Exception as e:
        errors.append({"error_code": "ARTIFACT_READ_ERROR", "message": str(e)})
        return False, metrics, errors

    d = diff.get("diff", {})
    nodes = d.get("nodes", {})
    edges = d.get("edges", {})
    for k in ["added", "removed", "changed"]:
        if not isinstance(nodes.get(k, []), list):
            errors.append({"error_code": "NODES_SCHEMA", "message": f"nodes.{k} must be list"})
        if not isinstance(edges.get(k, []), list):
            errors.append({"error_code": "EDGES_SCHEMA", "message": f"edges.{k} must be list"})
    if not isinstance(nodes.get("delta", 0), int):
        errors.append({"error_code": "NODES_DELTA", "message": "nodes.delta must be int"})
    if not isinstance(edges.get("delta", 0), int):
        errors.append({"error_code": "EDGES_DELTA", "message": "edges.delta must be int"})

    n_added = len(nodes.get("added", []))
    n_removed = len(nodes.get("removed", []))
    n_changed = len(nodes.get("changed", []))
    e_added = len(edges.get("added", []))
    e_removed = len(edges.get("removed", []))
    e_changed = len(edges.get("changed", []))

    nochange = (n_added + n_removed + n_changed + e_added + e_removed + e_changed) == 0
    # 若声明无变更，则delta必须为0
    if nochange and (nodes.get("delta", 0) != 0 or edges.get("delta", 0) != 0):
        errors.append({"error_code": "DELTA_MISMATCH", "message": "nochange but delta != 0"})

    metrics.update({
        "nodes": {"added": n_added, "removed": n_removed, "changed": n_changed, "delta": edges.get("delta", 0)},
        "edges": {"added": e_added, "removed": e_removed, "changed": e_changed, "delta": edges.get("delta", 0)},
        "nochange": nochange
    })

    return (len(errors) == 0), metrics, errors


def validate_c08(required_actions: dict, shortcuts: dict):
    errors = []
    metrics = {}
    # 预期快捷键集合（与能力点一一对应）与实际映射（从artifact读取）
    if not isinstance(required_actions, dict):
        required_actions = {}
    if not isinstance(shortcuts, dict):
        shortcuts = {}
    
    inv = {}
    for action, key in shortcuts.items():
        if key in inv:
            errors.append({"error_code": "SHORTCUT_CONFLICT", "message": f"{action} conflicts with {inv[key]} on {key}"})
        inv[key] = action
    
    # 校验是否缺少必需动作
    missing = [a for a in required_actions.keys() if a not in shortcuts]
    if missing:
        errors.append({"error_code": "SHORTCUT_MISSING", "message": f"missing required actions: {missing}"})
    
    metrics["shortcut_count"] = len(shortcuts)
    metrics["conflicts"] = len([e for e in errors if e.get("error_code") == "SHORTCUT_CONFLICT"]) if errors else 0
    metrics["missing_actions"] = len(missing)
    
    return (len(errors) == 0), metrics, errors


def parse_args():
    parser = argparse.ArgumentParser(description="R1 Alpha one-tap test runner")
    parser.add_argument("--mode", choices=["mock", "live"], default="mock")
    parser.add_argument("--out", default=str(ARTIFACTS_DIR))
    parser.add_argument("--strict-exit", action="store_true", help="Exit with non-zero code if any test failed (for CI)")
    return parser.parse_args()


def main():
    args = parse_args()

    # 加载外部配置（可覆盖默认阈值与快捷键要求）
    cfg = load_config(Path(__file__).parent / "r1_onetap_config.json")
    warn_th = cfg.get("token_budget", {}).get("warn_threshold", WARN_THRESHOLD)
    hard_lim = cfg.get("token_budget", {}).get("hard_limit", HARD_LIMIT)
    # 合并默认与配置的 required_actions：配置覆盖同名键，但无法删除默认能力点（确保 Alt 组合不被覆盖）
    _cfg_required = cfg.get("shortcuts", {}).get("required_actions")
    if isinstance(_cfg_required, dict):
        required_actions_cfg = {**DEFAULT_REQUIRED_ACTIONS, **_cfg_required}
    else:
        required_actions_cfg = dict(DEFAULT_REQUIRED_ACTIONS)
    # 新增：从配置派生 reserved_pct 与 selection.top_n 默认值
    reserved_pct = cfg.get("golden_notes", {}).get("reserved_pct", DEFAULT_RESERVED_PCT)
    top_n_default = cfg.get("selection", {}).get("top_n", 5)
    
    # Resolve artifacts directory from CLI
    out_dir = Path(args.out)
    ensure_dir(out_dir)

    run_id = f"run_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    suite = {
        "suite_id": SUITE_ID,
        "run_id": run_id,
        "version": VERSION,
        "timestamp": utc_now_iso(),
        "results": [],
        "summary": {"pass": 0, "fail": 0}
    }

    # 失败原因与标签聚合器
    fail_reasons = defaultdict(int)
    tags_index = defaultdict(int)

    # Generate per-case reports with validation
    for case in CASES:
        case_id = case["case_id"]
        case_report = {
            "suite_id": SUITE_ID,
            "run_id": run_id,
            "case_id": case_id,
            "timestamp": utc_now_iso(),
            "version": VERSION,
            "result": "blocked",  # will be overwritten
            "metrics": {},
            # limits 增加 reserved_pct
            "limits": {"warn_threshold": warn_th, "hard_limit": hard_lim, "reserved_pct": reserved_pct},
            "artifacts": [],
            "errors": [],
            "tags": CASE_TAGS.get(case_id, [])
        }

        # Resolve artifact paths for this run (respect --out)
        resolved_artifacts = []
        for a in case.get("artifacts", []):
            p = out_dir / Path(a["path"]).name
            resolved_artifacts.append({"type": a["type"], "name": a["name"], "path": str(p)})
        case_report["artifacts"] = resolved_artifacts

        # Mock mode may generate artifact skeletons if missing
        if args.mode == "mock":
            if case_id == "C06_CONTEXT_INJECT_REMOVE":
                target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "dry_run_c06.json")
                if not target.exists():
                    payload = {
                        "version": VERSION,
                        "timestamp": utc_now_iso(),
                        "conversation_id": "mock_conversation",
                        "estimated_writes": 0,
                        "affected": {"notes": 0},
                        "examples": [],
                        "selection": {"selected_note_ids": [], "top_n": top_n_default, "exceed_topn": False},
                        "budget": {
                            "show_tokens": 0,
                            "billable_tokens": 0,
                            "warn_threshold": warn_th,
                            "hard_limit": hard_lim,
                            "reserved_pct": reserved_pct
                        }
                    }
                    write_json(target, payload)
                base = {
                    "version": VERSION,
                    "timestamp": utc_now_iso(),
                    "conversation_id": "mock_conversation",
                    "estimated_writes": 0,
                    "affected": {"notes": 0},
                    "examples": [],
                    "selection": {"selected_note_ids": [], "top_n": top_n_default, "exceed_topn": False},
                    "budget": {
                        "show_tokens": 0,
                        "billable_tokens": 0,
                        "warn_threshold": warn_th,
                        "hard_limit": hard_lim,
                        "reserved_pct": reserved_pct
                    }
                }
                if target.exists():
                    try:
                        cur = read_json(target)
                    except Exception:
                        cur = {}
                    if not isinstance(cur, dict):
                        cur = {}
                    cur.setdefault("version", VERSION)
                    cur["timestamp"] = utc_now_iso()
                    if not isinstance(cur.get("conversation_id"), str) or not cur.get("conversation_id"):
                        cur["conversation_id"] = "mock_conversation"
                    if not isinstance(cur.get("estimated_writes", 0), int) or cur.get("estimated_writes", 0) < 0:
                        cur["estimated_writes"] = 0
                    sel = cur.get("selection") if isinstance(cur.get("selection"), dict) else {}
                    ids = sel.get("selected_note_ids") if isinstance(sel.get("selected_note_ids"), list) else []
                    topn = sel.get("top_n", top_n_default)
                    if not isinstance(topn, int) or topn <= 0:
                        topn = top_n_default
                    sel.update({"selected_note_ids": ids, "top_n": topn, "exceed_topn": False})
                    cur["selection"] = sel
                    bud = cur.get("budget") if isinstance(cur.get("budget"), dict) else {}
                    show = bud.get("show_tokens", 0)
                    bill = bud.get("billable_tokens", 0)
                    show = show if isinstance(show, int) and show >= 0 else 0
                    bill = bill if isinstance(bill, int) and bill >= 0 else 0
                    warn_v = bud.get("warn_threshold", warn_th)
                    hard_v = bud.get("hard_limit", hard_lim)
                    res_v = bud.get("reserved_pct", reserved_pct)
                    if isinstance(res_v, str):
                        try:
                            res_v = float(res_v)
                        except Exception:
                            res_v = reserved_pct
                    if not isinstance(warn_v, int):
                        warn_v = warn_th
                    if not isinstance(hard_v, int):
                        hard_v = hard_lim
                    if not isinstance(res_v, (int, float)):
                        res_v = reserved_pct
                    bud.update({
                        "show_tokens": show,
                        "billable_tokens": bill,
                        "warn_threshold": warn_v,
                        "hard_limit": hard_v,
                        "reserved_pct": res_v
                    })
                    cur["budget"] = bud
                    ex = cur.get("examples", [])
                    if not isinstance(ex, list):
                        ex = []
                    if len(ex) > 3:
                        ex = ex[:3]
                    cur["examples"] = ex
                    merged = {**base, **cur}
                    write_json(target, merged)
                else:
                    write_json(target, base)
            elif case_id == "C07_AB_DIFF_EXPORT":
                target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "ab_diff_c07.json")
                if not target.exists():
                    diff = {
                        "left_ts": utc_now_iso(),
                        "right_ts": utc_now_iso(),
                        "diff": {
                            "nodes": {"added": [], "removed": [], "changed": [], "delta": 0},
                            "edges": {"added": [], "removed": [], "changed": [], "delta": 0}
                        }
                    }
                    write_json(target, diff)
            elif case_id == "C08_ACCESSIBILITY_AND_SHORTCUTS":
                # 输出默认快捷键映射，若已存在则补齐缺失项（避免历史产物导致缺键）
                target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "shortcuts_c08.json")
                current = {}
                if target.exists():
                    try:
                        data = read_json(target)
                        current = data.get("shortcuts", data if isinstance(data, dict) else {})
                        if not isinstance(current, dict):
                            current = {}
                    except Exception:
                        current = {}
                # 合并补齐缺失键（基于合并后的 required_actions_cfg，确保 Alt 组合）
                merged = dict(current)
                for act, key in required_actions_cfg.items():
                    if act not in merged:
                        merged[act] = key
                write_json(target, {"shortcuts": merged})
            elif case_id == "C09_FLUSH_DISABLED":
                target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "flush_c09.json")
                if not target.exists():
                    payload = {
                        "version": VERSION,
                        "timestamp": utc_now_iso(),
                        "flush_enabled": False,
                        "attempted": True,
                        "error": {"error_code": "FLUSH_DISABLED", "message": "Flush feature disabled by config"}
                    }
                    write_json(target, payload)
        # Validation dispatch
        if case_id == "C06_CONTEXT_INJECT_REMOVE":
            target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "dry_run_c06.json")
            ok, metrics, errors = validate_c06(target, warn_th, hard_lim)
        elif case_id == "C07_AB_DIFF_EXPORT":
            target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "ab_diff_c07.json")
            ok, metrics, errors = validate_c07(target)
        elif case_id == "C08_ACCESSIBILITY_AND_SHORTCUTS":
            target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "shortcuts_c08.json")
            actual = {}
            if target.exists():
                try:
                    data = read_json(target)
                    actual = data.get("shortcuts", data if isinstance(data, dict) else {})
                except Exception:
                    actual = {}
            ok, metrics, errors = validate_c08(required_actions_cfg, actual)
        elif case_id == "C09_FLUSH_DISABLED":
            target = Path(resolved_artifacts[0]["path"]) if resolved_artifacts else (out_dir / "flush_c09.json")
            ok, metrics, errors = validate_c09(target)
        else:
            ok, metrics, errors = False, {}, [{"error_code": "UNKNOWN_CASE", "message": f"Unsupported case {case_id}"}]
        case_report["metrics"] = metrics
        case_report["errors"] = errors
        case_report["result"] = "pass" if ok else "fail"
        suite["summary"]["pass" if ok else "fail"] += 1

        # 汇总标签与失败原因
        for t in case_report.get("tags", []):
            tags_index[t] += 1
        if not ok:
            for e in errors:
                code = e.get("error_code", "UNKNOWN_ERROR")
                # 新增：错误码别名映射
                code = ERROR_CODE_ALIASES.get(code, code)
                fail_reasons[code] += 1

        # Write per-case report
        case_report_path = out_dir / f"{case_id.lower()}_report.json"
        write_json(case_report_path, case_report)
        suite["results"].append({
            "case_id": case_id,
            "result": case_report["result"],
            "report": str(case_report_path),
            "tags": case_report.get("tags", [])
        })

    # 在summary中附加聚合信息
    suite["summary"]["fail_reasons"] = dict(fail_reasons)
    suite["summary"]["tags"] = dict(tags_index)

    # Write suite report
    suite_path = out_dir / "suite_summary.json"
    write_json(suite_path, suite)

    # 额外输出JUnit副本
    write_junit_xml(out_dir, suite["results"], SUITE_ID)

    # 规范对齐清单
    write_spec_alignment_report(out_dir, suite, required_actions_cfg)

    print(json.dumps({"suite_report": str(suite_path), "run_id": run_id}, ensure_ascii=False))

    # CI 严格退出策略
    if getattr(args, "strict_exit", False) and suite["summary"].get("fail", 0) > 0:
        sys.exit(1)
    # 正常成功退出
    return


def write_junit_xml(out_dir: Path, suite_results: list, suite_name: str) -> Path:
    tests = len(suite_results)
    failures = sum(1 for r in suite_results if r.get("result") == "fail")
    ts = ET.Element("testsuite", name=suite_name, tests=str(tests), failures=str(failures))
    # 增加属性以便CI消费（run_id/version）
    props = ET.SubElement(ts, "properties")
    ET.SubElement(props, "property", name="suite_name", value=suite_name)
    ET.SubElement(props, "property", name="version", value=VERSION)
    for r in suite_results:
        tc = ET.SubElement(ts, "testcase", classname=suite_name, name=r.get("case_id", "UNKNOWN"))
        if r.get("result") != "pass":
            # 读取用例报告，填充失败详情
            errors = []
            try:
                rep = read_json(Path(r.get("report", "")))
                errors = rep.get("errors", [])
            except Exception:
                errors = [{"error_code": "REPORT_READ_ERROR", "message": "cannot read case report"}]
            msg = "; ".join(e.get("error_code", "UNKNOWN") for e in errors)
            detail = "\n".join(f"{e.get('error_code','UNKNOWN')}: {e.get('message','')}" for e in errors)
            fail = ET.SubElement(tc, "failure", message=msg)
            fail.text = detail
    tree = ET.ElementTree(ts)
    junit_path = out_dir / "junit.xml"
    tree.write(junit_path, encoding="utf-8", xml_declaration=True)
    return junit_path


def validate_c09(flush_path: Path):
    errors = []
    metrics = {}
    try:
        flush = read_json(flush_path)
    except Exception as e:
        errors.append({"error_code": "ARTIFACT_READ_ERROR", "message": str(e)})
        return False, metrics, errors

    # 期望：当 flush_enabled=false 且 attempted=true 时，系统返回 FLUSH_DISABLED
    enabled = flush.get("flush_enabled")
    attempted = flush.get("attempted")
    err = (flush.get("error") or {}) if isinstance(flush.get("error"), dict) else {}

    if enabled is not False:
        errors.append({"error_code": "FLUSH_FLAG_INVALID", "message": "flush_enabled should be false in this scenario"})
    if attempted is not True:
        errors.append({"error_code": "FLUSH_ATTEMPT_MISSING", "message": "attempted should be true to validate disable behavior"})

    code = err.get("error_code")
    msg = err.get("message", "")
    if code != "FLUSH_DISABLED":
        errors.append({"error_code": "EXPECTED_FLUSH_DISABLED", "message": f"expected FLUSH_DISABLED, got {code}"})

    metrics.update({
        "flush_enabled": enabled,
        "attempted": attempted,
        "error_code": code or "",
    })

    # 负例但为期望行为：若上述检查全部满足（无新增错误），视为通过
    ok = len([e for e in errors if e.get("error_code") not in ("EXPECTED_WARN",)]) == 0
    return ok, metrics, errors


def write_spec_alignment_report(out_dir: Path, suite: dict, required_actions: dict) -> Path:
    """根据已生成的 per-case 报告，输出规范对齐清单 spec_alignment_report.json。"""
    checks = []
    by_case = {r.get("case_id"): r for r in suite.get("results", [])}

    def _load_case_metrics(case_id: str):
        rec = by_case.get(case_id, {})
        p = rec.get("report")
        try:
            rep = read_json(Path(p)) if p else {}
        except Exception:
            rep = {}
        return rep.get("metrics", {}), rep.get("errors", []), rec.get("result")

    # C06: 预算与计数
    m6, e6, r6 = _load_case_metrics("C06_CONTEXT_INJECT_REMOVE")
    checks.append({
        "item": "C06.metrics.billable_tokens",
        "expected": "number >= 0",
        "actual": m6.get("billable_tokens"),
        "status": isinstance(m6.get("billable_tokens"), int) and m6.get("billable_tokens") >= 0
    })
    checks.append({
        "item": "C06.metrics.budget_status",
        "expected": "ok|warn|hard",
        "actual": m6.get("budget_status"),
        "status": m6.get("budget_status") in {"ok", "warn", "hard"}
    })

    # C07: 图差分指标
    m7, e7, r7 = _load_case_metrics("C07_AB_DIFF_EXPORT")
    checks.append({
        "item": "C07.metrics.nodes/edges",
        "expected": "nodes.delta:int, edges.delta:int",
        "actual": {"nodes": (m7.get("nodes") or {}).get("delta"), "edges": (m7.get("edges") or {}).get("delta")},
        "status": isinstance((m7.get("nodes") or {}).get("delta"), int) and isinstance((m7.get("edges") or {}).get("delta"), int)
    })

    # C08: 快捷键完整性
    m8, e8, r8 = _load_case_metrics("C08_ACCESSIBILITY_AND_SHORTCUTS")
    exp_cnt = len(required_actions or {})
    checks.append({
        "item": "C08.shortcuts.completeness",
        "expected": f"missing_actions == 0, shortcut_count >= {exp_cnt}",
        "actual": {"missing": m8.get("missing_actions"), "shortcut_count": m8.get("shortcut_count")},
        "status": isinstance(m8.get("missing_actions"), int) and m8.get("missing_actions", 1) == 0 and isinstance(m8.get("shortcut_count"), int) and m8.get("shortcut_count", 0) >= exp_cnt
    })

    # C09: 刷新禁用错误码
    m9, e9, r9 = _load_case_metrics("C09_FLUSH_DISABLED")
    checks.append({
        "item": "C09.error_code",
        "expected": "FLUSH_DISABLED",
        "actual": m9.get("error_code"),
        "status": m9.get("error_code") == "FLUSH_DISABLED"
    })

    status = "ok" if all(c.get("status") for c in checks) else "issues"
    # 提供聚合的 tags 与 fail_reasons，并附上错误码别名映射，便于CI与人读
    summary_tags = suite.get("summary", {}).get("tags", {})
    summary_fail_reasons = suite.get("summary", {}).get("fail_reasons", {})
    report = {
        "suite_id": suite.get("suite_id"),
        "run_id": suite.get("run_id"),
        "version": suite.get("version"),
        "timestamp": utc_now_iso(),
        "alignment_status": status,
        "checks": checks,
        "tags_aggregate": summary_tags,
        "fail_reasons_aggregate": summary_fail_reasons,
        "error_code_aliases": ERROR_CODE_ALIASES,
    }
    path = out_dir / "spec_alignment_report.json"
    write_json(path, report)
    return path

    # CI 严格退出策略
    if getattr(args, "strict_exit", False) and suite["summary"].get("fail", 0) > 0:
        sys.exit(1)
    # 正常成功退出
    return


def validate_c09(flush_path: Path):
    errors = []
    metrics = {}
    try:
        flush = read_json(flush_path)
    except Exception as e:
        errors.append({"error_code": "ARTIFACT_READ_ERROR", "message": str(e)})
        return False, metrics, errors

    # 期望：当 flush_enabled=false 且 attempted=true 时，系统返回 FLUSH_DISABLED
    enabled = flush.get("flush_enabled")
    attempted = flush.get("attempted")
    err = (flush.get("error") or {}) if isinstance(flush.get("error"), dict) else {}

    if enabled is not False:
        errors.append({"error_code": "FLUSH_FLAG_INVALID", "message": "flush_enabled should be false in this scenario"})
    if attempted is not True:
        errors.append({"error_code": "FLUSH_ATTEMPT_MISSING", "message": "attempted should be true to validate disable behavior"})

    code = err.get("error_code")
    msg = err.get("message", "")
    if code != "FLUSH_DISABLED":
        errors.append({"error_code": "EXPECTED_FLUSH_DISABLED", "message": f"expected FLUSH_DISABLED, got {code}"})

    metrics.update({
        "flush_enabled": enabled,
        "attempted": attempted,
        "error_code": code or "",
    })

    # 负例但为期望行为：若上述检查全部满足（无新增错误），视为通过
    ok = len([e for e in errors if e.get("error_code") not in ("EXPECTED_WARN",)]) == 0
    return ok, metrics, errors


if __name__ == "__main__":
    main()