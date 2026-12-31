"""Small, portable summaries shared by Markdown reports and the dashboard."""
from __future__ import annotations

from html import escape
from math import isfinite
from pathlib import Path
import re


def algorithm_details(config: dict) -> dict:
    """Report the configuration used by the runner, including its defaults."""
    algo = config.get("algorithm") or {}
    if not isinstance(algo, dict):
        return {}
    method = str(algo.get("method", "de")).lower()
    variant = ""
    title = method.upper()
    if method == "de":
        variant = str(algo.get("strategy", "jade") or "best1bin").lower()
        if variant in {"current-to-pbest/1/bin", "current_to_pbest_1_bin"}:
            variant = "jade"
        title = "DE · " + ("JADE" if variant == "jade" else variant)
    elif method == "cmaes":
        variant = str(algo.get("mode", "local")).strip().lower()
        title = "CMA-ES · " + {"global": "全局", "local": "局部"}.get(variant, variant)
    elif method == "bo":
        variant = str(algo.get("strategy") or "tr").strip().lower()
        title = "BO · " + {"global": "全局", "tr": "信赖域"}.get(variant, variant)
    elif method == "nsga2":
        multi = (config.get("target") or {}).get("multi_objective") or {}
        strategy = str(multi.get("constraint_strategy", "")).strip().lower().replace("-", "_")
        lexical = strategy in {"lexicographic", "lexicographic_feasible_first"}
        variant = "lexicographic_feasible_first" if lexical else "constraint_domination"
        title = "NSGA-II · " + ("字典序" if lexical else "约束支配")
    advanced = algo.get("advanced")
    seed = advanced.get("seed") if isinstance(advanced, dict) else None
    return {"method": method, "variant": variant, "display_name": title,
            "seed": seed if type(seed) is int else None}


REASONS = {
    "max_simulations": "达到搜索求解上限", "max_iters": "达到迭代上限",
    "target_met": "达到目标后停止", "time_budget": "达到时间预算", "deadline": "到达截止时间",
    "early_stop": "连续多轮没有改善", "user_stop": "用户请求停止",
    "duplicate_retries": "重试后仍未找到新点", "failure_budget": "连续失败达到上限",
    "attempt_budget": "达到候选尝试上限", "metric_collection_failed": "必要指标采集失败",
}


def _cell(value):
    # Names and solver messages may contain table delimiters, markup and newlines.
    text = " ".join(str(value).splitlines()).strip()
    return re.sub(r"([\\|`*\[\]~])", r"\\\1", escape(text, quote=False))


def _number(value, digits=2):
    try:
        value = float(value)
    except (ValueError, TypeError, OverflowError):
        return "—"
    if not isfinite(value):
        return "—"
    return f"{value:.{digits}f}"


def _links(folder: Path, choices: dict[str, str]) -> str:
    return " · ".join(f"[{label}]({file})" for file, label in choices.items() if (folder / file).is_file())


def _target_line(target):
    band = target.get("freq_band")
    if not isinstance(band, (list, tuple)) or len(band) != 2:
        return ""
    low, high = map(float, band)
    freq = f"{low:g}–{high:g} GHz" if low != high else f"{low:g} GHz"
    profile = target.get("s11_profile") or (target.get("multi_objective") or {}).get("s11_profile")
    threshold = target.get("s11_threshold")
    limit = "按频点设置的 S11 上限" if profile else (
        f"S11 ≤ {float(threshold):g} dB" if threshold is not None else "未指定 S11 上限")
    return f"评价频段为 {freq}，{limit}。"


def optimization_markdown(config: dict, summary: dict, folder: Path) -> str:
    info = algorithm_details(config)
    reason = summary.get("termination_reason", "")
    params = summary.get("best_params")
    verdict = "未选出有效设计" if not params else ("已达标" if summary.get("target_met") else "未达标")
    if summary.get("status") == "Failed":
        verdict = "任务失败，" + ("所选设计" if params else "") + verdict
    verification = "已独立复验并导出" if summary.get("export_verified") else "无最终导出复验记录"
    lines = [
        "# 优化报告 · " + _cell(config.get("name", "opt")), "",
        f"**{verdict}**　{_cell(REASONS.get(reason, reason))}。{verification}。", "",
        f"{_cell(info['display_name'])}　" + (f"随机种子 {info['seed']}" if info['seed'] is not None else "未指定随机种子"),
        "", _target_line(summary.get("evaluation_target") or config.get("target", {})), "",
    ]
    if params:
        ident = summary.get("best_sim_id")
        heading = "## 最终选点" + (f" · 来源 #{ident}" if type(ident) is int and ident > 0 else "")
        lines += [heading, "", "| 参数 | 数值 | 单位 |", "| --- | ---: | --- |"]
        for item, value in zip(config["parameters"], params):
            lines.append(f"| {_cell(item['name'])} | {value} | {_cell(item.get('unit') or '—')} |")
        lines += ["", f"选点评分为 {_number(summary.get('best_cost'), 4)}。"]
        objectives = summary.get("best_objectives")
        if objectives:
            definitions = (config.get("target", {}).get("multi_objective") or {}).get("objectives") or []
            lines += ["", "| 最终选点的目标 | 数值 |", "| --- | ---: |"]
            for i, value in enumerate(objectives):
                item = definitions[i] if i < len(definitions) else {}
                label = (item.get("name") or item.get("type")) if isinstance(item, dict) else item
                lines.append(f"| {_cell(label or f'目标 {i+1}')} | {_number(value, 4)} |")
            lines += ["", "约束违反量为 " + _number(summary.get("best_constraint_violation"), 4) + "。"]
        band = summary.get("best_s11_band")
        if band:
            lines += ["", "| S11 达标采样点 | 带内最差 S11 | 最小余量 | 余量最小处 |",
                      "| ---: | ---: | ---: | ---: |",
                      f"| {band['passed']} / {band['samples']} | {band['worst_db']:.2f} dB "
                      f"| {band['margin_db']:+.2f} dB | {band['limiting_ghz']:g} GHz |",
                      "", "余量等于该频点的上限减去 S11。统计只覆盖已采样频点，整体判定还取决于其他启用的目标。"]
        lines.append("")
    lines += ["## 求解记录", "", "| 搜索求解 | 其中有效 | 导出复验 | 求解合计 |",
              "| ---: | ---: | ---: | ---: |",
              f"| {summary['solve_attempts']} | {summary['valid_simulations']} "
              f"| {summary['export_verification_solve_attempts']} | {summary['total_solve_attempts']} |", "",
              f"导入历史 {summary['history_loaded']} 点，复用结果 {summary['cache_reused']} 次，"
              f"拒绝重复候选 {summary['cache_rejected']} 次。以上均不计入新求解。", "",
              _links(folder, {"optimization_summary.json": "任务摘要", "opt_history.csv": "搜索记录",
                              "cases.jsonl": "逐案记录", "opt_pareto_front.json": "Pareto 前沿",
                              "config.json": "运行配置"})]
    return "\n".join(lines).rstrip() + "\n"


def sweep_markdown(config, records, folder: Path, total, failures=(), stop_reason=None) -> str:
    """Compare actual parameter combinations, keeping S11 and S12 results distinct."""
    study = config.get("study", {})
    rows = [row for row in records if isinstance(row.get("sweep_summary"), dict)]
    missing = max(0, total - len(rows) - len(failures))
    lines = [
        "# 扫参报告 · " + _cell(config.get("name", "sweep")), "",
        f"**{len(rows)} 个有效扫点**，{len(failures)} 个失败，{missing} 个未执行。共计划 {total} 个。", "",
        _target_line({"s11_threshold": -10, **study}),
    ]
    if stop_reason:
        lines += ["", "停止原因为" + _cell(REASONS.get(stop_reason, stop_reason)) + "。"]
    if rows:
        rows.sort(key=lambda row: row["sweep_summary"]["s11_worst_db"])
        best = rows[0]
        score = best["sweep_summary"]["s11_worst_db"]
        lines += ["", f"第 {best['sim_id']} 个扫点的带内最差 S11 最低，为 {_number(score)} dB。"
                  "排序只比较 S11，其他指标需分别核对。", ""]
        if len(rows) > 20:
            lines += ["下表按带内最差 S11 列出前 20 个扫点。全部结果见指标表。", ""]
        secondary = any(row["sweep_summary"].get("s12_worst_db") is not None for row in rows)
        lines += ["| 编号 | 参数组合 | 带内最差 S11 (dB) | S11 达标采样点 |"
                  + (" 带内最差 S12 (dB) |" if secondary else ""),
                  "| ---: | --- | ---: | ---: |" + (" ---: |" if secondary else "")]
        for row in rows[:20]:
            data = row["sweep_summary"]
            params = row.get("parameter_expressions") or row.get("params") or {
                row.get("variable", ""): row.get("value", "")}
            values = "，".join(f"{_cell(name)} = {_cell(value)}" for name, value in params.items())
            lines.append(f"| {row['sim_id']} | {values} | {_number(data['s11_worst_db'])} "
                         f"| {data['s11_pass_count']} / {data['point_count']} |"
                         + (f" {_number(data.get('s12_worst_db'))} |" if secondary else ""))
    if failures:
        lines += ["", "## 失败扫点", ""]
        for row in failures:
            lines.append(f"- 第 {row['sim_id']} 个扫点，{_cell(row.get('failure_reason') or '详见逐案记录')}。")
    lines += ["", _links(folder, {"sweep_summary.csv": "指标表", "sweep_summary.png": "趋势图",
                                   "sweep_data.jsonl": "逐点曲线", "cases.jsonl": "逐案记录",
                                   "config.json": "运行配置"})]
    return "\n".join(lines).rstrip() + "\n"


def validation_markdown(config: dict, rows: list[dict], folder: Path, failures=(), stop_reason=None) -> str:
    passed = sum(bool(row.get("target_met")) for row in rows)
    count = len(config.get("cases") or []) or (len(rows) + len(failures))
    pending = max(0, count - len(rows) - len(failures))
    lines = [
        "# 验证报告 · " + _cell(config.get("name", "val")), "",
        f"**{passed} 项达标**，{len(rows) - passed} 项有效但未达标，{len(failures)} 项失败，"
        f"{pending} 项未执行。共计划 {count} 项。", "",
        _target_line(config.get("target", {})),
        "本次读取已有结果。" if config.get("evaluation_mode") == "existing_results" else "本次按案例求解。",
    ]
    if stop_reason:
        lines += ["", "停止原因为" + _cell(REASONS.get(stop_reason, stop_reason)) + "。"]
    if rows:
        columns = [("s11_max", "带内最差 S11 (dB)", 2), ("s12_max", "带内最差 S12 (dB)", 2),
                   ("pointing_error_worst_deg", "最大指向误差 (°)", 3), ("peak_loss_worst_db", "最大峰值损失 (dB)", 2),
                   ("cost", "评分", 4)]
        columns = [col for col in columns if any(row.get(col[0]) is not None for row in rows)]
        lines += ["", "## 有效案例", "", "| 序号 | 案例 | 判定 | " + " | ".join(c[1] for c in columns) + " |",
                  "| ---: | --- | --- |" + " ---: |" * len(columns)]
        for i, row in enumerate(rows, 1):
            result = "达标" if row.get("target_met") else "未达标"
            fields = [_number(row.get(key), digits) for key, _, digits in columns]
            lines.append(f"| {row.get('case_index', i)} | {_cell(row.get('case_name', ''))} | {result} | "
                         + " | ".join(fields) + " |")
    if failures:
        lines += ["", "## 失败案例", "", "| 序号 | 案例 | 原因 |", "| ---: | --- | --- |"]
        for case in failures:
            lines.append(f"| {case['case_index']} | {_cell(case['case_name'])} | "
                         f"{_cell(case.get('failure_reason') or '详见逐案记录')} |")
    lines += ["", _links(folder, {"val_results.csv": "指标表", "cases.jsonl": "逐案记录", "config.json": "运行配置"})]
    return "\n".join(lines).rstrip() + "\n"
