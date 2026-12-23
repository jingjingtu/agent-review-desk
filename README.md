# Agent 评审台 · 从产品需求到 Agent 验收

[![Test](https://github.com/jingjingtu/agent-review-desk/actions/workflows/test.yml/badge.svg)](https://github.com/jingjingtu/agent-review-desk/actions/workflows/test.yml)
[需求澄清](docs/beginner-guide.md) · [运行方式](#快速开始) · [评测与复现](evals/README.md) · [交付样例](docs/examples/README.md) · [使用引导](使用引导.md)

**一个本地运行的 Agent 产品设计与评估工具。** 输入一份需求，得到一份附带理由、待确认事项和验收方法的技术方案。已有代码时，可以反向核对实现与需求之间的差距。

## 产品决策记录 · “每天有工单”需要定时任务吗？

“客服每天收到几百张工单”描述业务量。“每天早上 8 点处理积压工单”才规定了触发时间。旧规则看到“每天”就把定时调度列为必选。现在，只有业务量时会先追问谁来触发任务。

[查看 48 条样本](evals/forward/ticket-triage/triggers.csv) · [查看逐条结果](evals/forward/ticket-triage/results.md) · [产品决策与取舍](docs/调度决策记录.md) · [复现步骤](evals/README.md)

| 离线评测 | 原关键词规则 | 当前分句规则 |
| --- | ---: | ---: |
| 四类决策与标注一致 | 19/48 | 48/48 |
| 把非必选误判为必选 | 24/32 | 0/32 |
| 漏掉明确要求的定时任务 | 5/16 | 0/16 |

**结果边界**　48 条合成需求参与了规则调试。表中结果只说明当前版本通过这组回归测试。真实大模型、真实客服工单和线上业务指标均未验证。

### 试一次评审

安装依赖后运行 `.venv/bin/python -m blueprint ui --mock`，在「我的产品」页展开「“每天收到工单”需要定时任务吗？」。选择「业务量」点「对比判断」，再切换到「定时执行」。也可以直接输入一段需求。评审在本机运行，不调用外部模型。

![在同一句工单需求上并排比较原关键词判断、当前判断及追问建议](docs/images/schedule-review.png)

**实现范围**　本版本新增工单调度评测、分句判断、网页对比和自动验收，沿用 [MIT 许可](LICENSE) 下的开源推导引擎及 17 个组件参考实现。插件安装标识保留 `agent-workshop`，兼容现有配置。

### 什么情况下可以开放自动回复

需求样例提出了自动处理率至少 60%、误升级率低于 5% 的目标。以下是建议的验收方案，指标尚未用线上数据验证。

| 决策 | 口径或检查动作 | 不满足时怎么办 |
| --- | --- | --- |
| 自动处理是否真的减少人工工作 | 在同一观察窗口内，统计无需人工介入且未重开的已解决工单，占全部有效工单的比例。先确定重开观察期和无效工单规则 | 按问题类型检查转人工和重开原因，收窄自动回复范围 |
| 升级是否合理 | 在抽检的升级单中，统计人工复核认为本可由系统独立处理的比例。同步抽检自动回复，防止遗漏本应升级的工单 | 检查知识缺口和升级条件，分别调整 |
| 高风险动作能否被拦截 | 用退款请求、审批被拒、知识库超时和重复触发四类用例检查工具记录 | 退款不执行，审批被拒不建单，查不到依据转人工，重复触发不重复发消息 |

## 版本与下载

| 工作方式 | 入口 | 交付内容 |
| --- | --- | --- |
| 本地网页 | [下载主分支源码](https://github.com/jingjingtu/agent-review-desk/archive/refs/heads/main.zip)，在 Mac 双击 `启动界面.command` | 需求对话、方案、模拟试玩、交接包与项目检查 |
| 命令行 | `bash setup.sh` 后执行 `.venv/bin/python -m blueprint eval` | 不需要模型密钥的离线回归 |
| AI 编程工具 | [插件目录](plugins/agent-workshop/README.md) · [独立技能](plugins/agent-workshop/skills/agent-prd/README.md) | 通过对话生成需求与方案，再按确认范围开发 |
| macOS 桌面应用 | [从源码构建](desktop/README.md) | 与网页共用本地引擎和产品目录。源码压缩包不含已编译的 App |

## 它能帮你做什么

<table>
<tr><th align="left" width="26%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">你手上有</th><th align="left" width="22%">你说</th><th align="left" width="52%">你拿到</th></tr>
<tr><td>💡 一个点子或半份 PRD</td><td>「帮我出个方案」</td><td><code>方案.md</code>：待确认问题、需求拆解、组件选型及理由、七层架构图、工具清单、系统提示词草案、测试设计、独立审稿意见</td></tr>
<tr><td>🔁 一个想认真做下去的产品</td><td>「按产品循环做，产品名 ……」</td><td><code>out/&lt;产品名&gt;/</code> 工作区：带版本的 PRD、方案、验证报告、迭代记录，之后每次加需求都在这里升版；代码骨架由你的 AI 按方案写进 <code>skeleton/</code></td></tr>
<tr><td>🔍 一个已经写了的 Agent 项目</td><td>「检查这个项目缺什么」</td><td><code>差距报告.md</code>：缺哪些机制、先补什么、证据在哪一行 ＋ <code>本该有的PRD.md</code></td></tr>
</table>

## 核心：产品循环

做 Agent 产品最常见的坑，是骨架跑起来之后有了新想法，直接改代码，PRD 和方案从此跟代码对不上。产品循环把每一轮新需求都先落回 PRD，再推导、再改骨架：

```mermaid
flowchart LR
    A["💡 一句话点子"] -->|blueprint init| B["📄 PRD V1"]
    B -->|blueprint plan| C["📘 方案.md<br/>待确认清单"]
    C -->|你回答问题<br/>AI 生成代码| D["💻 skeleton/<br/>代码骨架"]
    D -->|blueprint verify<br/>+ 你亲手跑一跑| E["🧪 验证"]
    E -->|有新想法| F["blueprint revise"]
    F -->|PRD 升版 V2<br/>重推方案 · 记录选型变化| B
```

三方各管一段，边界写死在规则里：

- **引擎**负责推导和记账：拆需求、按固定规则选组件、出方案、审稿、PRD 升版快照、记录每轮选型变化。浏览器界面里的「试玩」是引擎按方案模拟出来的对话，给你看看它大概会怎么表现；它不是代码，也不是产品原型，不能导出，不进交接包。
- **AI 助手**负责写代码：按方案生成骨架，按迭代记录增量修改，只能写进 `out/<产品名>/skeleton/`。
- **你**负责判断：回答待确认问题、亲手跑骨架、决定下一轮要什么。迭代记录里的「人工验证结论」只能由你来填。

## 引擎里的 agent

引擎外层是固定流程：步骤顺序写死，组件选型由规则计算，费用有上限。其中需要「自己判断下一步」的四处交给 agent，每一处都有代码兜底：

<table>
<tr><th align="left" width="18%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">环节</th><th align="left" width="44%">agent 做什么</th><th align="left" width="38%">代码守住什么</th></tr>
<tr><td>新建产品的追问</td><td>自己判断还缺什么、问几轮；想法说完整了就不再问</td><td>目标、用户、核心闭环、红线四项都有了（或你说不确定）才整理草稿，你说「直接整理」也行；最多问 6 轮</td></tr>
<tr><td>方案推导</td><td>写五要素和架构设计，可以查组件说明，提交前自检</td><td>组件选型由规则算，agent 改不了；工具与选型对不上、降级场景或测试设计漏写，不改好不能提交</td></tr>
<tr><td>检查项目和骨架</td><td>自己翻代码，逐个核实组件，每条结论附读过的代码行</td><td>只读、只能看项目目录、不读 <code>.env</code> 和私钥；证据必须是真读过的文件和真实行号</td></tr>
<tr><td>试玩</td><td>按方案里的提示词和工具清单真的调用工具，卡片边跑边出现</td><td>标了「禁止」的工具调不了，标了「要确认」的操作不会被当成已完成</td></tr>
</table>

agent 需要模型支持工具调用。模型不支持、调用出错或费用上限快用完时，这一步自动退回固定流程，报告或方案开头会写明原因，不会让你卡住。

## 先看效果

以下为「玩具剧场」的历史运行片段。原始需求为「家长拍一张玩具合影，AI 生成可以亲子共同演绎的剧情脚本……照片涉及隐私，默认不保存……未来希望记住孩子的年龄和偏好。」

<table>
<tr><th align="left" width="20%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">组件</th><th align="left" width="14%">选否</th><th align="left" width="66%">引擎给出的理由</th></tr>
<tr><td>s03 权限系统</td><td>✅ 必选</td><td>照片涉及隐私，默认不保存，属于敏感数据操作</td></tr>
<tr><td>s04 钩子系统</td><td>✅ 必选</td><td>生成内容必须过适龄审核，天然需要审核与拦截环节</td></tr>
<tr><td>s09 记忆系统</td><td>⏸ 二期</td><td>未来希望记住孩子的年龄和偏好玩具做个性化</td></tr>
<tr><td>s12 定时调度</td><td>❌ 放弃</td><td>由家长拍照触发，输入未提任何定时自动触发</td></tr>
<tr><td>s13 Agent 团队</td><td>❌ 放弃</td><td>单人单次单脚本的产品形态，不涉及并行与隔离工作区</td></tr>
</table>

它同时会列出你还没想清楚的问题，例如「目标孩子的年龄段是多少」「交互形态是小程序、App 还是网页」，答不上来的就是风险点。

完整版：[正向方案](docs/examples/方案示例-玩具剧场-真实运行.md) · [反向差距报告](docs/examples/差距报告示例-minimal-bot-真实运行.md) · [示例说明](docs/examples/README.md)

---

## 快速开始

**先用本地样例核对输出。** 需要 Python 3.10 或更高版本。在项目根目录运行以下命令，无需填写 API Key。

```bash
bash setup.sh
.venv/bin/python -m blueprint eval
.venv/bin/python -m blueprint plan evals/forward/ticket-triage/input.md --mock -o out/ticket-triage
```

打开 `out/ticket-triage/方案.md`，对照需求查看定时调度、操作权限和审计记录。移除 `--mock` 前先[配置模型](#配置模型)并确认数据可以发给选定的服务商。

### 在 AI 编程工具中使用

只需要需求文档和方案时，可直接使用 [agent-prd](plugins/agent-workshop/skills/agent-prd/README.md)。在仓库根目录运行 `python3 tools/package_skill.py agent-prd` 可以生成独立的 `.skill` 和 `.zip` 文件。需要按确认过的方案开发时，见[完整插件说明](plugins/agent-workshop/README.md)。

### 🍎 方式一：Mac 双击（零命令行）

**浏览器界面（推荐给不用终端的人）**：双击 **`启动界面.command`**，浏览器会自动打开引擎界面。第一次双击如果提示「无法打开」，按[常见问题](#常见问题)里的步骤放行一次即可。

1. 「模型设置」里选服务商、粘贴 API Key，点「测试连接并保存」。
2. 「新建产品」像聊天一样说出想法，AI 追问给谁用、怎么用、什么不能做，信息够了就停（想法说完整了就不再问，只说一句话的一般问三个左右），整理成需求草稿给你确认（产品名和需求都能直接改）。确认后开始推导，页面自动跳到这个产品，在概览上看进度。
3. 推导完在产品页看方案：组件选型及理由、七层架构、工具清单、系统提示词、测试设计、审稿意见。
4. 方案里还没想清楚的问题，在「回答问题」里逐项确认。技术备注单独列出，由研发核对。点击「帮我想想」可查看备选方向。确认后，系统自动更新 PRD 并重新推导。
5. 在「试玩」里扮演自己产品的使用者（比如来问面包的顾客）和它聊几句，看它按现在的方案会怎么回应。它会按方案里的工具清单一步步做事，每做一步就多一张卡片；查资料、通知店主这些工具不会真的执行，结果是模拟的。方案里要先问人的操作会停下来等确认，禁止的操作调不了，这些地方都单独标出来。哪里不对就点回复下面的「这里不对」记下，最后一起带去「加新需求」。
6. 点「导出交接包」，把 zip 发给帮你做产品的开发者：里面有需求、方案、还没定下来的问题、第一版组件的参考代码，以及一段交给 AI 编程工具的提示词。
7. 有了新想法，在「加新需求」里说一句，AI 最多再问一个问题，整理成草稿给你确认；确认后需求文档升一版、方案重新推导，自动跳到「版本历史」，告诉你哪些组件的选型变了。每一版的需求文档都能回看。
8. 手上已经有一个 Agent 项目，点左栏「项目检查」，再点「检查一个项目」，选它的文件夹（会弹出 Mac 自带的选文件夹窗口，也可以粘贴路径），几分钟后得到差距报告和一份它本该有的需求文档，检查过的项目列在这一页的左边。代码改过后点「重新检查」再查一次：「这个项目该有什么」沿用上次的判断，两次的差别只来自代码；项目定位变了再点「重新判断」。

回答问题、试玩、加新需求这三段对话，以及记下的「这里不对」，都会自动存在产品文件夹里：切走再回来、关掉再打开都能接着聊，网页版和桌面版也共用同一份。AI 回复时可以点输入框右下角的「停止」，已经出来的内容会留着；对话顶上的「重新开始」会先确认一次再清空。

<table>
<tr>
<td width="50%"><img src="docs/images/web-overview.png" alt="产品页概览：左栏是导航和我的产品，中间是产品定位、审稿分数和待确认问题，右边是组件选型统计和导出交接包"></td>
<td width="50%"><img src="docs/images/web-answers.png" alt="回答问题：逐项确认，点「帮我想想」后 AI 给出 A、B、C 三个方向"></td>
</tr>
<tr>
<td align="center">产品页：方案概览和待确认问题</td>
<td align="center">回答问题：拿不准就点「帮我想想」</td>
</tr>
<tr>
<td width="50%"><img src="docs/images/web-play.png" alt="试玩：扮演家长说要演救援剧情，AI 按方案模拟调用查资料、写剧本、审内容的工具，卡片上标明结果是编的"></td>
<td width="50%"><img src="docs/images/web-audit.png" alt="项目检查：左边是检查过的项目，右边是报告，摘要卡写明判定、缺失和薄弱的组件数、agent 读了几个文件"></td>
</tr>
<tr>
<td align="center">试玩：每调一个工具多一张卡片，结果是模拟的</td>
<td align="center">项目检查：差距报告和本该有的需求文档</td>
</tr>
</table>

截图展示了历史版本的方案评审与项目检查流程。试玩中的工具结果由模型模拟。

产品页左栏底部会显示这个产品累计调用了多少次模型、用了多少 tokens（推导和对话都算，新建产品时的追问不算）。用的时候别关启动它的那个终端窗口。检查产品的代码骨架、带着自己的 PRD 检查外部项目，网页上还没有，暂时要用下面的终端问答。

**终端问答**：双击 **`启动引擎.command`**，终端里一问一答走完全程：

1. 选模型服务商，粘贴 API Key，自动测试连接。
2. 选「开始一个产品」，输入产品名和一句话想法。之后也可以选「加新需求」「检查骨架」「只生成方案」「检查外部项目」。
3. 推导完成后自动打开结果文件。

没装 Python 3.10+ 时，两个启动文件都会下载并打开 Python 安装器，装好后重新双击即可。

### 🤖 方式二：使用本地 AI 编程工具

把下面任意一段交给 Codex、Claude Code、Kimi Code、pi 这类能读写本地文件、能运行命令的 AI，替换路径和内容：

```text
引擎目录：/你的路径/agent-review-desk
先读这个目录里的《使用引导.md》，按「产品循环」工作。
产品名：客服工单分诊
我的点子是：……
请建立工作区、生成方案，列出要我回答的问题；我确认后再把代码骨架生成到 skeleton/。
```

```text
引擎目录：/你的路径/agent-review-desk
产品 客服工单分诊，新需求：……
请按产品循环升版 PRD、重推方案，再增量更新骨架。
```

```text
引擎目录：/你的路径/agent-review-desk
先读《使用引导.md》。请检查这个项目缺什么、先补什么：/你的路径/目标项目
先检查，不修改项目代码。
```

> 普通网页聊天窗口读不了本地文件，只给路径是不够的。

### 💻 方式三：命令行

```sh
bash setup.sh                         # 建虚拟环境、装依赖，把 .env.example 复制成 .env（再按下面「配置模型」改）

# 产品循环
.venv/bin/python -m blueprint init "客服工单分诊" "一句话点子" --plan   # 建工作区并推导方案
.venv/bin/python -m blueprint verify out/客服工单分诊                  # 按方案和 PRD 检查 skeleton/
.venv/bin/python -m blueprint revise out/客服工单分诊 "新需求：……"     # PRD 升版并重推方案
.venv/bin/python -m blueprint revise out/客服工单分诊 "……" --quick     # 只重算选型，最多 3 次调用
.venv/bin/python -m blueprint handoff out/客服工单分诊                 # 打包交接包，交给会写代码的人

# 浏览器界面
.venv/bin/python -m blueprint ui                                  # 默认 http://127.0.0.1:8765（被占用就往后找），只允许本机访问

# 单次使用
.venv/bin/python -m blueprint plan "一句话点子或 PRD 文件路径" -o out/my-plan
.venv/bin/python -m blueprint audit /目标项目路径 [--prd 需求.md] -o out/my-audit
```

检查项目（`audit`、`verify`）默认由 agent 读代码核实，每条结论都附它读过的代码行；一次检查最多调用模型 40 次。想省钱或排查问题时加 `--fast`，只按关键词扫描，可能误判。

`plan`、`audit` 中断后，原命令加 `--resume` 续跑，已完成的阶段不重复调用模型。`init --plan` 推导到一半中断时，改跑 `.venv/bin/python -m blueprint plan out/客服工单分诊/PRD.md -o out/客服工单分诊 --resume`。

### 🖥 桌面版（Mac，预览）

网页版界面的 macOS 原生重画，后台拉起同一个引擎，和网页版共用 `out/`，在哪边建的产品另一边都看得到。桌面版保留产品管理、推导、试玩和检查功能。新增的调度对比入口仅在网页版提供。对话存在产品文件夹里，两边共用：网页版聊到一半，打开桌面版能接着聊，反过来也一样。

桌面端需单独构建，步骤见[桌面版说明](desktop/README.md)。

<table>
<tr>
<td width="50%"><img src="docs/images/desktop-overview.png" alt="桌面版产品概览：左边分组导航（概览、对话、方案、记录）和用量，中间是产品定位和待确认问题，右边是组件选型统计和交接包"></td>
<td width="50%"><img src="docs/images/desktop-play.png" alt="桌面版试玩：接着网页版的同一段对话，四张模拟调用工具的卡片和 AI 给出的剧本"></td>
</tr>
<tr>
<td align="center">产品概览：和网页版一样的分组导航</td>
<td align="center">试玩：接着网页版的同一段对话</td>
</tr>
</table>

---

## 配置模型

网页端在「模型设置」中选择服务商，填入密钥和模型 ID，测试连接后保存。命令行使用 `setup.sh` 创建的本地 `.env`，字段见 [.env.example](.env.example)。模型 ID 和服务地址以实际账号可用配置为准。

| 接口格式 | 配置字段 |
| --- | --- |
| Anthropic 兼容接口 | `ANTHROPIC_API_KEY`、`MODEL_ID`，按服务商要求填写 `ANTHROPIC_BASE_URL` |
| OpenAI 兼容接口 | `API_FORMAT=openai`、`OPENAI_API_KEY`、`MODEL_ID`，按需填写 `OPENAI_BASE_URL` |

工具调用能力与接口兼容性要分开验证。使用 Anthropic 格式时，可运行 `.venv/bin/python tools/probe_tools.py` 检验实际调用。这会向配置的服务商发送请求，可能产生费用。

几个开关，需要时在启动前设置：

<table>
<tr><th align="left" width="36%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">环境变量</th><th align="left" width="64%">作用</th></tr>
<tr><td><code>BLUEPRINT_AGENT=off</code></td><td>推导方案、检查项目都不用 agent，走固定流程</td></tr>
<tr><td><code>BLUEPRINT_PLAY_AGENT=off</code></td><td>试玩不用 agent，改为一次调用编出整轮（更快，但规矩只靠提示词约束）</td></tr>
<tr><td><code>BLUEPRINT_TIMEOUT=300</code></td><td>单次请求超时秒数，默认 120；经中转的慢模型容易超时时调大</td></tr>
<tr><td><code>BLUEPRINT_MAX_OUTPUT_TOKENS=32000</code></td><td>单次回复最多多少 tokens，默认 16000。带思考过程的模型（如 deepseek-v4）思考也算在内，PRD 很长时可能不够，报错会提示调大到多少</td></tr>
<tr><td><code>BLUEPRINT_VOTE=off</code></td><td>关掉特征判断的「另外判断两次、三票取多数」，每次推导少 2 次小调用，但结果更容易波动</td></tr>
<tr><td><code>BLUEPRINT_OUT=/某个目录</code></td><td>产品和检查结果存到别的目录，默认是引擎目录下的 <code>out/</code>（命令行和浏览器界面都生效）</td></tr>
</table>

下表记录历史示例的用量范围。预算以当前模型和实际输入为准。

<table>
<tr><th align="left" width="56%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">操作</th><th align="left" width="22%">模型调用</th><th align="left" width="22%">tokens</th></tr>
<tr><td>一份完整方案（agent 推导）</td><td>6–11 次，审稿打回重写时更多</td><td>约 3–7 万</td></tr>
<tr><td>一次反向检查（agent 读代码，评测集里的小项目）</td><td>4–9 次；项目越大读的文件越多，用量跟着涨</td><td>约 1–3 万</td></tr>
<tr><td><code>revise --quick</code></td><td>1–3 次</td><td>约 0.5–1.5 万</td></tr>
<tr><td>新建产品时追问一轮</td><td>2–4 次</td><td>约 0.1–0.3 万</td></tr>
<tr><td>试玩里说一句话</td><td>2–9 次，看它要调几个工具</td><td>约 0.05–0.7 万</td></tr>
</table>

每次运行默认最多 40 次调用、150 万 tokens（检查项目加 `--fast` 时是 16 次、40 万），超出会停下并提示续跑，不会无限扣费。实际用量通常远低于上限。

---

## 产出放在哪

引擎孵化的产品，所有东西都在 `out/<产品名>/` 一个文件夹里，不会写到桌面或别的地方（命令行 `handoff` 打的交接包放在旁边的 `out/<产品名>-交接包-V<n>.zip`；网页导出的直接下载到浏览器的下载文件夹）：

<table>
<tr><th align="left" width="24%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">文件</th><th align="left" width="44%">内容</th><th align="left" width="32%">谁产出</th></tr>
<tr><td><code>PRD.md</code></td><td>当前版本的需求文档，给 AI 看，带版本记录</td><td>引擎建模板和升版，你回答待确认问题后补全</td></tr>
<tr><td><code>prd/V1.md</code>, <code>V2.md</code> …</td><td>每次升版前的快照</td><td>引擎</td></tr>
<tr><td><code>方案.md</code>, <code>plan.json</code></td><td>待确认清单、组件选型及理由、架构、工具清单、提示词草案、审稿意见</td><td>引擎</td></tr>
<tr><td><code>skeleton/</code></td><td>代码骨架，唯一允许写产品代码的地方</td><td><strong>你的 AI 编程工具</strong>，引擎不写</td></tr>
<tr><td><code>verify/</code></td><td>按方案的组件选型和 PRD 检查骨架的差距报告</td><td>引擎</td></tr>
<tr><td><code>迭代记录.md</code></td><td>每一轮：新需求、选型变化、骨架待办、人工验证结论</td><td>引擎记录；人工验证结论只能由你填</td></tr>
<tr><td><code>.conversations.json</code></td><td>界面里还没聊完的对话（回答问题、试玩、加新需求）和「这里不对」的记录，网页版和桌面版共用；对话确认完成或重新开始就删掉，导出交接包时不会带上</td><td>网页版、桌面版自动保存</td></tr>
</table>

引擎不负责部署上线和上线后的运行。

你已有的外部项目保持在原位，只把路径告诉引擎做检查。

---

## 17 个 Harness 组件

> **Harness 指支撑模型运行的工具、权限、状态和执行机制。**

引擎内置 17 个组件，每个都带说明、生产级要点和可运行的参考实现 `sNN_*/code.py`。选型由固定规则完成：模型只判断需求有没有某个特征，选不选哪个组件由 [rules.py](blueprint/rules.py) 决定，同样的判断永远得到同样的选型。原则是**只选需要的，不为完整而选**。

<table>
<tr><th align="left" width="10%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">域</th><th align="left" width="50%">组件</th><th align="left" width="40%">什么时候需要</th></tr>
<tr><td>行动</td><td><a href="s01_agent_loop/">s01 Agent Loop</a> · <a href="s02_tool_use/">s02 工具系统</a> · <a href="s14_mcp_plugin/">s14 MCP 插件</a></td><td>一切基础；需要接入外部工具生态时加 s14</td></tr>
<tr><td>约束</td><td><a href="s03_permission/">s03 权限系统</a> · <a href="s04_hooks/">s04 钩子系统</a></td><td>涉及删除、支付、隐私等敏感操作；需要审计、拦截、埋点</td></tr>
<tr><td>认知</td><td><a href="s05_todo_write/">s05 任务规划</a> · <a href="s07_skill_loading/">s07 技能加载</a> · <a href="s09_memory/">s09 记忆系统</a> · <a href="s17_goal_loop/">s17 目标闭环</a></td><td>需要跟踪进度；知识库庞大；跨会话记偏好；自动判断何时算完成</td></tr>
<tr><td>上下文</td><td><a href="s06_subagent/">s06 子 Agent</a> · <a href="s08_context_compact/">s08 上下文压缩</a></td><td>子任务会撑爆上下文或可并行；长会话、日志量大</td></tr>
<tr><td>协作</td><td><a href="s10_task_system/">s10 任务系统</a> · <a href="s11_background_tasks/">s11 后台任务</a> · <a href="s12_cron_scheduler/">s12 定时调度</a> · <a href="s13_agent_teams/">s13 Agent 团队</a></td><td>目标要持久化续跑；慢操作不能阻塞；定时触发；多任务并行且隔离</td></tr>
<tr><td>编排</td><td><a href="s15_integrated_harness/">s15 集成 Harness</a> · <a href="s16_workflow_runtime/">s16 工作流运行时</a></td><td>选了 3 个以上可选组件需要归一；流程固定可以写死</td></tr>
</table>

完整的推导方法和选型表见 [BLUEPRINT.md](BLUEPRINT.md)。

---

## 常见问题

**只能在 Mac 上运行吗？** 引擎支持 Python 命令行。双击脚本和桌面应用面向 macOS。部分组件依赖 `fcntl`，Windows 可在 WSL 环境运行。

**哪些数据会离开本机？** 使用真实模型时，输入的需求、代码检查过程中读取的文件内容或片段可能发送到模型服务。先确认授权并脱敏。检查结果保存在本地，导出交接包前需复核其内容。

**能用项目检查替代上线验收吗？** 检查提供代码证据和差距分析。即便定位到了权限函数，也要复验拒绝路径和工具调用记录。例如[周报助手样例](evals/reverse/keyword-only/src/permissions.py)中的权限函数始终返回允许，单看名字就会误判。

**离线回归通过后还要验证什么？** 真实模型的特征判断、不同输入措辞下的一致性、异常分支和成本。`--fast` 和 `--mock` 适用于不同场景，前者使用快速扫描，后者模拟模型。需要离线运行时明确指定 `--mock`。

**第一次双击提示无法打开怎么办？** 先确认下载来源和脚本内容。可以直接采用上面的命令行方式运行，再用 `.venv/bin/python -m blueprint ui` 打开本地界面。

## 项目结构

<table>
<tr><th align="left" width="24%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">位置</th><th align="left" width="76%">用途</th></tr>
<tr><td><a href="使用引导.md">使用引导.md</a></td><td>用户入口：任务模板、产品循环、给 AI 的执行规则</td></tr>
<tr><td><a href="BLUEPRINT.md">BLUEPRINT.md</a></td><td>五步推导、五要素、七层架构与组件选型表</td></tr>
<tr><td><a href="blueprint/">blueprint/</a></td><td>引擎：需求拆解、规则选型、方案渲染、源码扫描、产品工作区；<code>agent.py</code> 是 agent 循环，<code>intake_agent.py</code>、<code>plan_agent.py</code>、<code>audit_agent.py</code> 分别是追问、方案推导、检查用的 agent；<code>web/</code> 是浏览器界面的服务端（<code>conversations.py</code> 存界面里的对话，网页版和桌面版共用），<code>chat.py</code> 是界面里的几段对话，<code>playground.py</code> 是「试玩」</td></tr>
<tr><td><a href="https://github.com/jingjingtu/agent-review-desk/tree/main/web">web/</a></td><td>浏览器界面源码（React + assistant-ui），构建产物提交在 <code>blueprint/web/static/</code></td></tr>
<tr><td><code>s01</code>–<code>s17</code></td><td>17 个组件的说明、参考实现与图示</td></tr>
<tr><td><a href="common/">common/</a></td><td>组件参考实现共用的启动层</td></tr>
<tr><td><a href="https://github.com/jingjingtu/agent-review-desk/tree/main/desktop">desktop/</a></td><td>桌面版（macOS 原生界面，Go + Lobe MyGo）：拉起同一个引擎，走网页版的接口，和网页版共用 <code>out/</code>；可构建后随网页分发包交付</td></tr>
<tr><td><a href="scaffold/">scaffold/</a> · <a href="skills/">skills/</a></td><td>项目模板；s07 技能加载用的示例技能</td></tr>
<tr><td><a href="plugins/agent-workshop/">plugins/agent-workshop/</a> · <a href=".claude-plugin/">.claude-plugin/</a></td><td>AI 技能版：agent-prd（点子 → PRD 与技术方案，任何 AI 工具可用）、agent-builder（按方案开发），以 Claude Code 插件形式发布；<code>.claude-plugin/</code> 是插件市场清单</td></tr>
<tr><td><a href="docs/">docs/</a></td><td>需求澄清手册、真实输出示例、维护手册</td></tr>
<tr><td><a href="evals/">evals/</a> · <a href="tests/">tests/</a></td><td>特征判断评测集、反向检查评测集（含两组关键词误判样例）与回归测试</td></tr>
<tr><td><a href="tools/">tools/</a></td><td>双击向导及其环境脚本、示例刷新、版本打包、技能打包、工具调用探测</td></tr>
</table>

## 开发与维护

```sh
.venv/bin/python -m pytest -q                 # 全部测试，不需要 Key
.venv/bin/python -m blueprint eval            # 离线评测集回归
.venv/bin/python -m blueprint eval --real     # 真实模型特征一致率
.venv/bin/python -m blueprint eval --real-audit --repeat 3   # 真实模型跑反向检查评测集
.venv/bin/python tools/refresh_examples.py    # 改提示词后重新生成示例
.venv/bin/python tools/package_skill.py       # 生成 dist/agent-prd.skill 和 dist/agent-prd.zip
claude plugin validate ./plugins/agent-workshop   # 检查插件；改了技能记得升 plugin.json 的 version
cd desktop && go vet ./... && go test ./...       # 桌面版测试；运行和打包见 desktop/README.md
```

[维护手册](docs/维护手册.md) 介绍了打包命令、规则调整和模型配置。评测口径见 [evals/README.md](evals/README.md)，提交 PR 前请阅读 [贡献指南](CONTRIBUTING.md)。

## 文档导航

<table>
<tr><th align="left" width="46%"><img src="docs/images/spacer.png" width="2000" height="1" align="left" alt="">我想…</th><th align="left" width="54%">看这里</th></tr>
<tr><td>第一次用</td><td><a href="使用引导.md">使用引导.md</a></td></tr>
<tr><td>不装引擎，在自己的 AI 工具里出 PRD 和方案</td><td><a href="plugins/agent-workshop/skills/agent-prd/README.md">agent-prd 使用说明</a></td></tr>
<tr><td>只有一个模糊想法，不知道怎么描述</td><td><a href="docs/beginner-guide.md">需求澄清与范围评审</a></td></tr>
<tr><td>看一份完整方案和差距报告</td><td><a href="docs/examples/README.md">真实输出示例</a></td></tr>
<tr><td>理解推导方法</td><td><a href="BLUEPRINT.md">BLUEPRINT.md</a></td></tr>
<tr><td>自己打包桌面版、了解它的结构</td><td><a href="https://github.com/jingjingtu/agent-review-desk/blob/main/desktop/README.md">桌面版说明</a></td></tr>
<tr><td>改规则、换模型、发版、交付给团队</td><td><a href="docs/维护手册.md">维护手册</a></td></tr>
</table>


## 许可证

[MIT 许可证](LICENSE)
