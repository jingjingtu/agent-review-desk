# Agent 评测设计与复现

## 工单分诊 · 定时调度评测

目标是判断 s12 是否需要纳入当前版本。工程上将“必选、二期、待确认、放弃”视为四类不同决策，每条样本只允许一个预期值。[标注样本](forward/ticket-triage/triggers.csv) · [逐条报告](forward/ticket-triage/results.md) · [决策记录](../docs/调度决策记录.md)

在仓库根目录安装依赖后运行。默认命令只读，不访问模型。

```bash
.venv/bin/python -m blueprint.trigger_eval
.venv/bin/python -m blueprint.trigger_eval --check
.venv/bin/python -m pytest tests/test_trigger_eval.py -q
```

- 评测把同一份原始文本分别交给原关键词逻辑和当前离线提取逻辑，再走相同的组件选型规则。标注和理由只参与评分。
- 四类准确率按决策完全匹配计算。误选的分母是 32 条预期非必选的样本，漏选的分母是 16 条预期必选的样本。
- 另有三条完整管线测试使用[原始工单需求](forward/ticket-triage/input.md)。保留早上 8 点的任务时应为必选，去掉该任务后，“每天收到”和“日均收到”都应为待确认。
- 更新样本时使用唯一 ID 并记录理由。确认变化后用 `.venv/bin/python -m blueprint.trigger_eval --write` 重新生成报告。持续集成会检查验收条件和报告一致性。
- 这些样本由项目内构造并用于规则迭代。测试不会发送消息或实际注册定时任务。若需要验证真实模型，需单独进行评估。

## 离线回归与真实调用

| 命令 | 检查范围 | 结果边界 |
| --- | --- | --- |
| `python -m blueprint eval` | 3 个正向规则用例、3 个模拟方案、4 个模拟反向检查 | 校验规则和产物结构。反向的两组 `agent_only` 用例只校验结构 |
| `python -m blueprint eval --real --repeat 3` | 正向需求拆解与特征判断的一致性 | 调用真实模型，不能替代端到端交付评审 |
| `python -m blueprint eval --real-audit --repeat 3` | 检查代码证据及组件识别 | 调用真实模型。先核对样本权限、调用预算和数据去向 |

## 评测集口径

`forward/*/expected.json` 是特征判断与组件选型的预期结果，`blueprint eval` 和 `eval --real` 都对照它。三个用例共用同一套标注口径，避免在优化一个场景时引入其他场景的回归。

### 特征取值口径

| 取值 | 什么时候用 | 例子 |
|---|---|---|
| `yes` | 输入明确需要，或产品闭环里必然包含 | 工单用例「所有自动回复要留审计记录」→ audit_needed |
| `later` | 原文有「未来 / 二期 / 以后」字样 | 玩具用例「未来希望记住孩子的年龄」→ cross_session_memory |
| `no` | 输入已经把闭环说清楚，这个特征不在闭环里，也与产品形态明显无关 | 工单用例没有任何跨会话个性化 → cross_session_memory=no |
| `unknown` | 特征可能在闭环里，但要不要这个机制取决于输入没给的信息（规模、频率、时延） | 论文用例「长会话 / 日志量」取决于一次读几篇 → long_sessions=unknown |

两个容易判错的特征：

- `multi_step`（s05 任务规划）：问的是「需不需要跟踪进度的计划」。一次交付内部固定调用三个工具不算多步任务；只有输入提到「进度 / 阶段 / 多轮推进」才判 yes。
- `fixed_orchestration`（s16 工作流运行时）：只有输入把流程写成明确的固定阶段序列（论文用例「完整流程：上传→翻译→标注→…」）才判 yes；描述的是产品体验或含模型分支决策的流程（工单用例「能回答的直接回复，不能的升级」）判 no。

## 更新评测集时

1. 改完 `features` 后，`components` 必须是 `select_components(features)` 的输出，`blueprint eval` 的「规则回归」会校验。
2. `must_be_unknown_or_pending` 里的词用子串匹配待确认清单，写短一点（「年龄」优于「孩子年龄」）。
3. 跑一次 `blueprint eval --real`，把一致率记进 `docs/维护手册.md` 的基线表。

### 历史标注变更

2026-10-20：工单用例 8 个 `unknown` 按上表改为 `no`，与玩具用例对齐。

2026-10-20：论文用例 `multi_step` 由 yes 改为 no（s05 放弃）。「上传→翻译→标注→入库」是固定流水线，不是需要先列计划再跟踪进度的任务；与上表 multi_step 的边界一致，真实模型连续三次也判 no。
