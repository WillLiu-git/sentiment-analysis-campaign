# sentiment-analysis-campaign

> 一个面向**推广效果分析**的中文评论情感量化 skill。基于场景理论与大连理工情感本体的三层分析框架，重新设计为 LLM 原生的可重复、可聚合、可追踪的标注流程。
>
> An LLM-native sentiment-analysis skill for Chinese campaign / advertising / content-marketing comments. Works across Claude Code, Codex, OpenClaw, Hermes, and any agent harness that reads `SKILL.md`.

---

## 🚀 Setup prompt — 一句话喂给你的 agent

Paste this into Claude Code, Codex, OpenClaw, Hermes, or any agent with shell access:

```
Set up https://github.com/WillLiu-git/sentiment-analysis-campaign for me.
Read `install.md` and follow the steps to install the skill and register
it with whichever agent you are running under. Then read `SKILL.md` for
daily usage. After install, don't analyze anything on your own —
just tell me it's ready and wait for me to point you at a comments file.
```

The agent will clone the repo, install (zero external Python deps), register the skill with itself, and stand by. From then on, any session can just say *"分析这批评论"* and the workflow auto-loads.

完整安装步骤见 [install.md](install.md)。日常使用规则在 [SKILL.md](SKILL.md)。

---

[English](#english) | [中文](#中文)

---

## 中文

### 这是什么

一个 platform-agnostic 的 AI agent skill，把任意中文评论数据（产品发布、广告投放、内容推广的评论区）转成**可重复、可聚合、可追踪**的情感量化报告。

传统中文情感分析（SnowNLP + jieba + 词典匹配）在 LLM 时代已经过时——它们识别不了 yyds、阴阳怪气、emoji-only 表达，对游戏/二次元/网络黑话语料的准确率惨不忍睹。但简单地"把评论丢给 LLM 让它分析"又会导致**结果不可复现、不可聚合、不可审计**。

这个 skill 解决的就是这个张力：**用 LLM 做单条标注、用确定性方法做聚合统计**，把不确定性收敛到一个可估计的环节。

### 四个核心维度

| 维度 | 字段 | 取值 |
|---|---|---|
| 极性 | `polarity` | -1 / 0 / +1 |
| 强度 | `intensity` | 1 / 2 / 3 / 4 / 5 |
| 情感类型 | `emotion_type` | 7 大类（乐/好/怒/哀/惧/恶/惊）+ 中性 |
| 转化信号 | `conversion_signal` | pull / return / retain / churn / none |
| 抱怨标记 | `is_complaint` + `complaint_topic` | 自由文本，事后聚类 |
| 讽刺标记 | `is_sarcasm` | 阴阳怪气检测 |
| 原文引用 | `quote` | <= 30 字，可审计 |

### 工作流

```
[1] 输入诊断 → [2] 单条 LLM 标注 → [3] Python 聚合 → [4] LLM 抱怨二次聚类 → [5] 报告生成
```

- **Step 1-2 用 LLM**：单条评论的语义判断 LLM 最强
- **Step 3 用 Python**：算正面占比这种事不该让 LLM 做，确定性方法误差为零
- **Step 4 用 LLM**：抱怨标签事后聚类，让类别从数据中浮现（而非预设）
- **Step 5 用 Python**：报告模板化填充

### Token 成本

1000 条评论标注 ≈ 15k 输出 token，聚类 ≈ 2k，总成本 < 20k。

### Why "platform-agnostic"

这个 skill 的核心资产是：
- **`SKILL.md`** —— 给 agent 看的人话指令
- **`references/labeling_prompt.md`** —— 经过校准的中文标注 prompt
- **`scripts/*.py`** —— 零外部依赖的 Python 工具（标准库即可）
- **JSON schema** —— 固定的输出格式，跨模型可对齐

这些都是平台无关的。`install.md` 里告诉 agent 如何把 `SKILL.md` 注册到 Claude Code / Codex / OpenClaw / Hermes 各自的 skill 发现机制下——一处定义，多处运行。

### 关于方法论

> **Methodology by 深身不息 Team**
>
> 本 skill 的三层情感分析框架（极性 / 类型 / 强度）和"量化指标 + 代表性原文"的审计思想，提炼自深身不息团队的研究《此景何以触情？——短视频助力非遗传播的场景样态与情感表征——基于光武堂麒麟舞的实证调研》。详见 `references/methodology.md`。

实现层面做了大量适配（抛弃 SnowNLP/jieba/LDA，改用 LLM 原生标注 + Python 聚合），分析目标从学术解释（场景-情感映射）转向业务量化（推广效果指标），但核心方法论的智识贡献属于原论文作者。

### 贡献

最容易改进 skill 准确率的方式是**扩充 `references/labeling_prompt.md` 里的边界案例表**。每加一个真实评论的标注示例（特别是阴阳怪气、emoji-only、网络黑话），整类标注的准确率都会提升。欢迎 PR。

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

### License

MIT — 见 [LICENSE](LICENSE)。

---

## English

### What is this

A platform-agnostic AI agent skill for **reproducible, aggregatable, auditable** sentiment analysis of Chinese comment data, focused on campaign effectiveness measurement.

Traditional Chinese sentiment tools (SnowNLP + jieba + dictionary matching) are obsolete in the LLM era — they fail on internet slang, sarcasm, and emoji-only expressions. But simply asking an LLM to "analyze these comments" produces non-reproducible, non-aggregatable, non-auditable results.

This skill resolves the tension: **LLM for per-comment labeling, deterministic methods for aggregation.** All uncertainty is concentrated in one estimable step.

### Four core dimensions

| Dimension | Field | Values |
|---|---|---|
| Polarity | `polarity` | -1 / 0 / +1 |
| Intensity | `intensity` | 1-5 |
| Emotion type | `emotion_type` | 7 categories + neutral |
| Conversion signal | `conversion_signal` | pull / return / retain / churn / none |
| Complaint | `is_complaint` + `complaint_topic` | free text, clustered later |
| Sarcasm | `is_sarcasm` | yin-yang detection |
| Quote | `quote` | <= 30 chars, auditable |

### Workflow

```
[1] Input diagnosis → [2] LLM labeling → [3] Python aggregation → [4] LLM complaint clustering → [5] Report
```

### Why "platform-agnostic"

The skill ships:
- **`SKILL.md`** — human-readable instructions for agents
- **`references/labeling_prompt.md`** — calibrated labeling prompt
- **`scripts/*.py`** — Python tools with zero external deps (stdlib only)
- **JSON schemas** — fixed output format, cross-model alignment

All platform-independent. `install.md` shows the agent how to register `SKILL.md` with Claude Code / Codex / OpenClaw / Hermes skill discovery — define once, run anywhere.

### Methodology credit

> **Methodology by 深身不息 (ShenShenBuXi) Team**
>
> The three-layer sentiment framework (polarity / type / intensity) and the "quantitative metric + representative quote" audit principle are distilled from their research on intangible cultural heritage short-video propagation. See `references/methodology.md`.

### License

MIT — see [LICENSE](LICENSE).
