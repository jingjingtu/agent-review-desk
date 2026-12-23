"""离线需求评审中的定时触发判断。只分析文本，不注册或执行任务。"""
from __future__ import annotations

import re

# 保留 09:30，不把时间拆成两句。先分句，再在同一个动作附近找否定和版本。
_CLAUSES = re.compile(r"[^。；;！!？?\n，,]+[？?]?")
_INTERVAL = re.compile(
    r"定时|定期(?=\s*自动跑)|\bcron\b|\b(?:daily|weekly|nightly|hourly)\b|每(?:天|日|晚|周|月|小时|分钟|个?工作日)"
    r"|工作日|每(?:隔)?\s*(?:\d+|[一二三四五六七八九十半两]+)\s*(?:分钟|小时|天|周)"
)
_TASK = re.compile(
    r"定时|自动|执行|运行|触发|扫描|检查|汇总|整理|拉取|同步|推送|发送|导出|生成|派发|归档|重试|分配|清理|轮询|提醒|备份"
    r"|\b(?:run|send|check|sync|export|scan|generate|schedule|backup)\b"
)
_CONTEXT = re.compile(r"收到|接到|新增|有\s*\d|高峰|人工|手工|手动|(?:客服|坐席|专员|组长|同事)(?:组长)?(?:会|手动|手工)|用户提交|人均|均有|平均|处理量")
_REJECT = re.compile(r"不需要?|无需|不用|不要|禁止|不得|不做|取消|关闭|不允许|暂不(?:启用|支持)?|不启用|不支持|不再|不能|不应|不自动")
_UNSURE = re.compile(r"是否|要不要|待确认|未确定|待定|还是|考虑一下|[?？]")
_FUTURE = re.compile(r"二期|以后|未来|后续|下个版本|下一版|下期|later|phase 2|v2")


def assess_schedule(text: str) -> dict[str, str]:
    """区分任务执行周期与业务发生频率；混合需求优先保留已有的明确任务。"""
    evidence: dict[str, str] = {}
    for clause in _CLAUSES.findall(text.lower()):
        match = _INTERVAL.search(clause)
        if not match:
            continue
        prefix, after = clause[:match.start()], clause[match.end():]
        action = _TASK.search(after)
        # 只看动作之前的语境。例如“每天汇总收到的工单”仍是调度。
        context = after[:action.start()] if action else after
        explicit = match.group() in {"定时", "cron"}
        if _UNSURE.search(clause):
            value, reason = "unknown", "触发方式尚未确认"
        elif not explicit and (_CONTEXT.search(context) or re.search(r"(?:人工|手动|手工)$", prefix)):
            value, reason = "unknown", "业务频次或人工操作不足以确定系统触发方式"
        elif _REJECT.search(prefix[-10:]) or _REJECT.search(context) or after.startswith("不自动"):
            value, reason = "no", "明确排除周期任务"
        elif not explicit and not action and not _TASK.search(prefix[-12:]):
            value, reason = "unknown", "有时间描述，缺少系统执行动作"
        elif _FUTURE.search(clause):
            value, reason = "later", "仅后续版本需要周期任务"
        else:
            value, reason = "yes", "存在按时间执行的要求"
        evidence.setdefault(value, f"{reason} · {clause.strip()[:80]}")
    for value in ("yes", "later", "no", "unknown"):
        if value in evidence:
            return {"value": value, "evidence": evidence[value]}
    return {"value": "unknown", "evidence": "未找到明确的时间触发要求"}
