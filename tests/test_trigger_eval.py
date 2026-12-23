"""回归样本、验收门槛和实际推导路径保持一致。"""
import pytest

from blueprint.forward import run_plan
from blueprint.mock import MockRunner, _guess_features, _keyword_features
from blueprint.trigger_eval import CASES, REPORT, accepted, compare, evaluate, metrics, report


def test_replay_matches_report_and_baseline():
    rows = evaluate()
    assert len(rows) >= 48
    assert accepted(rows)
    assert report(rows) == REPORT.read_text(encoding="utf-8")
    assert metrics(rows[:48], "before") == {"correct": 19, "positive": 16, "fp": 24, "fn": 5}
    for row in rows:
        old, new = _keyword_features(row["text"]), _guess_features(row["text"])
        del old["scheduled"], new["scheduled"]
        assert old == new


def test_reject_duplicate_or_empty_cases(tmp_path):
    lines = (CASES / "triggers.csv").read_text(encoding="utf-8").splitlines()
    path = tmp_path / "bad.csv"
    for data in ([lines[0]], [*lines, lines[1]]):
        path.write_text("\n".join(data), encoding="utf-8")
        with pytest.raises(ValueError):
            evaluate(path)


def test_overselecting_or_deferring_everything_fails_gate():
    for default in ("必选", "待确认"):
        data = evaluate()
        for row in data:
            row["after"]["decision"] = default
        assert not accepted(data)


@pytest.mark.parametrize("index,expected", [(0, "必选"), (1, "待确认"), (2, "待确认")])
def test_full_ticket_pipeline_matches_preview(tmp_path, index, expected):
    original = (CASES / "input.md").read_text(encoding="utf-8")
    volume = original.replace("每天早上 8 点自动跑一遍夜间积压的工单。", "")
    cases = [original, volume, volume.replace("每天收到", "日均收到")]
    assert len(set(cases)) == 3
    text = cases[index]
    plan, _ = run_plan(text, MockRunner(), tmp_path, log=lambda _: None)
    actual = next(c["decision"] for c in plan.components if c["id"] == "s12")
    assert actual == compare(text)["after"]["decision"] == expected


@pytest.mark.parametrize("text,expected", [
    ("每周五自动发送工单汇总，未来再增加定时检查", "必选"),
    ("每天汇总收到的退款申请", "必选"),
    ("每天收到工单，后续增加每周汇总", "二期"),
    ("每天收到工单，是否需要定时处理？", "待确认"),
    ("定期自动跑对账任务", "必选"),
    ("Run a daily check for open returns", "必选"),
    ("客服组长每天手动检查", "待确认"),
    ("不需要定时任务", "放弃"),
])
def test_scope_of_evidence(text, expected):
    assert compare(text)["after"]["decision"] == expected
