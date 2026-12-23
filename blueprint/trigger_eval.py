"""重放工单调度决策。输入、标注和逐条报告均可在仓库内查看。"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from blueprint.mock import _guess_features, _keyword_features
from blueprint.plain import FEATURE_PLAIN
from blueprint.rules import DECISIONS, decisions_by_id, select_components

CASES = Path(__file__).resolve().parents[1] / "evals/forward/ticket-triage"
REPORT = CASES / "results.md"
NEXT = {
    "必选": "确认工作日历、时区和具体执行时间，约定漏跑补偿与去重策略。",
    "二期": "记录计划启用的版本，本期暂不配置周期任务。",
    "放弃": "核对替代触发方式和负责人，避免排除定时任务后遗漏工单。",
    "待确认": FEATURE_PLAIN["scheduled"],
}


def compare(text: str) -> dict:
    def verdict(features: dict) -> dict:
        item = decisions_by_id(select_components(features))["s12"]
        return {"decision": item.decision, "evidence": features["scheduled"]["evidence"]}

    before, after = verdict(_keyword_features(text)), verdict(_guess_features(text))
    return {"before": before, "after": after, "followup": NEXT[after["decision"]]}


def evaluate(path: Path = CASES / "triggers.csv") -> list[dict]:
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    seen, inputs = set(), set()
    for row in rows:
        if (not all(row.get(k, "").strip() for k in ("id", "group", "text", "expected", "rationale"))
                or None in row or row["expected"] not in DECISIONS
                or row["id"] in seen or row["text"].strip() in inputs):
            raise ValueError(f"样本缺失、重复或标注无效：{row}")
        seen.add(row["id"])
        inputs.add(row["text"].strip())
        row.update(compare(row["text"]))
    if not rows or {r["expected"] for r in rows} != set(DECISIONS):
        raise ValueError("需要覆盖全部四类决策")
    return rows


def metrics(rows: list[dict], key: str) -> dict:
    pairs = [(r["expected"], r[key]["decision"]) for r in rows]
    return {
        "correct": sum(y == p for y, p in pairs),
        "positive": sum(y == "必选" for y, p in pairs),
        "fp": sum(y != "必选" and p == "必选" for y, p in pairs),
        "fn": sum(y == "必选" and p != "必选" for y, p in pairs),
    }


def accepted(rows: list[dict]) -> bool:
    old, new = metrics(rows, "before"), metrics(rows, "after")
    return (new["correct"] / len(rows) >= 0.90 and new["fp"] < old["fp"]
            and new["fn"] <= old["fn"]
            and not any(r["expected"] == "放弃" and r["after"]["decision"] == "必选" for r in rows))


def report(rows: list[dict]) -> str:
    lines = ["# 工单调度评测结果", "",
             f"{len(rows)} 条合成需求，按四类选型结果精确匹配。命令 `python -m blueprint.trigger_eval --write`。",
             "本表仅反映离线规则在这组回归样本上的表现。查看[标注依据](triggers.csv)和[产品决策记录](../../../docs/调度决策记录.md)。", "",
             "| 版本 | 四类准确率 | 误选必选 / 非必选 | 漏选必选 / 应必选 |", "|---|---:|---:|---:|"]
    for label, key in (("关键词基线", "before"), ("分句判断", "after")):
        m = metrics(rows, key)
        lines.append(f"| {label} | {m['correct']}/{len(rows)}（{m['correct']/len(rows):.1%}）"
                     f" | {m['fp']}/{len(rows)-m['positive']} | {m['fn']}/{m['positive']} |")
    lines += ["", "## 分场景命中数", "", "| 场景 | 基线 | 当前 |", "|---|---:|---:|"]
    for group in dict.fromkeys(r["group"] for r in rows):
        part = [r for r in rows if r["group"] == group]
        lines.append(f"| {group} | {metrics(part, 'before')['correct']}/{len(part)} "
                     f"| {metrics(part, 'after')['correct']}/{len(part)} |")
    lines += ["", "## 未通过的样本", ""]
    misses = [r for r in rows if r["expected"] != r["after"]["decision"]]
    lines += [f"- {r['id']} · {r['text']} 预期 {r['expected']}，实际 {r['after']['decision']}。{r['rationale']}。" for r in misses] or ["本组未发现偏差。"]
    lines += ["", "## 逐条重放", "", "| ID | 需求 | 预期 | 基线 | 当前 | 判断依据 |", "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['text']} | {r['expected']} | {r['before']['decision']} "
                     f"| {r['after']['decision']} | {r['after']['evidence']} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="生成逐条报告")
    mode.add_argument("--check", action="store_true", help="核对报告和验收门槛")
    args = parser.parse_args()
    rows = evaluate()
    text = report(rows)
    print(text.partition("## 逐条重放")[0])
    if args.write:
        REPORT.write_text(text, encoding="utf-8")
    if args.check:
        if not REPORT.exists() or text != REPORT.read_text(encoding="utf-8"):
            parser.error("评测结果与报告不符，请核对样本和规则后重新生成")
        if not accepted(rows):
            parser.error("调度判断未达到验收门槛")


if __name__ == "__main__":
    main()
