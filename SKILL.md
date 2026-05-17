---
name: sentiment-analysis-campaign
description: "量化分析产品/广告/内容推广的评论区情感效果。每条评论输出极性、强度、转化信号、抱怨标记的多维标签，再按批次聚合成可追踪的推广效果报告。当用户提到'情感分析'、'评论分析'、'推广效果'、'舆情'、'口碑'、'好评率'、'差评原因'、'安利转化'，或上传评论数据（CSV/JSON/TXT）希望了解受众反馈、产品口碑、营销效果时务必使用本 skill。即使用户只说'帮我看看这些评论'也应该考虑触发——评论数据 + 量化诉求 = 本 skill。"
---

# Sentiment Analysis for Campaign Effectiveness

> **For first-time install, agent registration, or troubleshooting, read `install.md`.** This file (`SKILL.md`) is day-to-day usage only.

## What this skill does

把任意中文评论数据（产品发布、广告投放、内容推广的评论区）转成**可重复、可聚合、可追踪**的情感量化报告，回答四个核心问题：

1. **正负面比例和趋势** — 推广效果整体如何？随时间/批次是否在劣化？
2. **情感强度** — 受众反应是平淡还是激烈？（强烈正面 ≠ 微弱正面）
3. **转化意向信号** — 评论里有多少人表达了想下载/想回坑/想留存？
4. **负面抱怨点聚类** — 差评具体在骂什么？（不预设标签，从数据中浮现）

理论根基来自场景理论 + 大连理工情感本体的三层分析框架（极性 / 类型 / 强度），但实现上**完全抛弃** SnowNLP、jieba、词典匹配那套 2014 年的传统 NLP 工具——LLM 自己就是最好的情感分析引擎，skill 的价值在于**锁定方法论、固定输出格式、保证 N 次跑的结果可对齐**。

## 何时触发

- 用户上传评论数据（任何格式）并问推广效果/口碑/反馈
- 用户提到"情感分析"、"舆情"、"好评率"、"差评原因"、"安利转化"
- 用户在做产品发布、广告投放、内容推广的复盘
- 用户问"用户对 X 怎么看"且提供了评论数据

## 核心工作流（5 步）

```
[1] 输入诊断 → [2] 单条标注 → [3] 批次聚合 → [4] 抱怨二次聚类 → [5] 生成报告
```

每一步都有明确的输入输出和质量门槛，不允许跳步。

---

## Step 1: 输入诊断

读取用户提供的评论数据，输出诊断信息：

```python
# 必须先确认这三件事
- 评论总数（决定要分多少批次）
- 是否有时间戳（影响是否能做时间趋势）
- 评论平均长度（短评 vs 长评影响 batch size）
```

**默认按用户偏好分批（每 500 条一批为一个时间点）**。如果总数 < 200 条，作为一个批次直接出报告，不做趋势。

**关于产品词表**：检查工作目录是否存在 `product_glossary.json`。如果存在，加载后在 Step 2 的 prompt 中注入实体列表和已知抱怨类型，提升标注准确率。格式见 `references/glossary_template.json`。如果用户在对话中提到了产品名（如"洛克王国世界"），但没有词表文件，主动询问是否需要生成一个。

---

## Step 2: 单条标注（核心步骤）

这是 skill 的核心。对每条评论调用 LLM，输出**严格的 JSON schema**。不允许自由发挥字段。

### 输出 schema（每条评论）

```json
{
  "id": "评论序号或原始 ID",
  "polarity": -1 | 0 | 1,
  "intensity": 1 | 2 | 3 | 4 | 5,
  "emotion_type": "joy" | "praise" | "anger" | "sadness" | "fear" | "disgust" | "surprise" | "neutral",
  "conversion_signal": "pull" | "return" | "retain" | "churn" | "none",
  "is_complaint": true | false,
  "complaint_topic": "若 is_complaint=true，用 5-15 字描述抱怨内容；否则 null",
  "is_sarcasm": true | false,
  "quote": "原评论的关键支持片段，最多 30 字（用于事后人工核查）"
}
```

### 字段定义（agent 必须严格遵守）

**polarity（极性）**：
- `1` = 正面（表扬、喜爱、推荐、感动）
- `0` = 中性（提问、客观描述、无明显情感）
- `-1` = 负面（批评、失望、愤怒、抱怨）
- 阴阳怪气（看似正面实则讽刺）按真实情感判，并标记 `is_sarcasm: true`

**intensity（强度，1-5）**：
- `1` = 几乎平淡，仅有微弱倾向（"还行"、"一般"）
- `2` = 温和（"挺好的"、"有点失望"）
- `3` = 明确（"喜欢"、"不行"）
- `4` = 强烈（"太牛了"、"真的烂"）
- `5` = 极致（"哭了"、"血压上来了"、"yyds"、emoji 堆叠表达激动）

**emotion_type（情感类型，参考大连理工 7 大类）**：
- `joy` 乐 / `praise` 好（赞美认同） / `anger` 怒 / `sadness` 哀 / `fear` 惧 / `disgust` 恶 / `surprise` 惊 / `neutral`
- 若一条评论混合多种，取最主导的那种

**conversion_signal（转化信号，本 skill 最关键的推广指标）**：
- `pull` = 拉新意向："想下载"、"准备入坑"、"看完想玩了"
- `return` = 回流意向："勾起回忆，回坑了"、"重新下载"
- `retain` = 留存表态："一直在玩"、"继续氪"、"不会弃坑"
- `churn` = 流失信号："卸载"、"退游"、"不玩了"
- `none` = 未表达任何转化倾向（大部分评论是这个）

**is_sarcasm（讽刺标记）**：
- 中文评论区阴阳怪气大量存在（"你又把我大老爷们整哭了"明面负面实为正面；"这特效真用心啊呵呵"明面正面实为负面）
- 检测到时必须标记，并按**真实情感**填 polarity

**quote（支持引用）**：
- 必填，不超过 30 字
- 用于事后人工核查标注质量
- 论文里强调"量化指标 + 代表性原文"的对应关系，这是数据可信度的来源

### Prompt 模板

见 `references/labeling_prompt.md`。这是一个经过校准的中文 prompt，包含 10 个边界案例（讽刺、emoji-only、转化信号识别等）。**批处理一次发 20-50 条**（取决于评论长度），让 LLM 一次性返回 JSON 数组，token 效率最优。

### 失败处理

如果某条评论 LLM 返回的 JSON 不符合 schema，**不要重试整批**，单独把这条挑出来重标。批量重试浪费 token。

---

## Step 3: 批次聚合（纯统计，不过 LLM）

**这一步必须用 Python 脚本，不用 LLM**。LLM 做聚合会引入二次误差，而且贵。

每 500 条评论作为一个批次（按时间顺序或上传顺序），计算：

```
positive_ratio = count(polarity=1) / batch_size
negative_ratio = count(polarity=-1) / batch_size
neutral_ratio = count(polarity=0) / batch_size
intensity_mean = mean(intensity)  # 整体反应有多激烈
intensity_positive_mean = mean(intensity where polarity=1)
intensity_negative_mean = mean(intensity where polarity=-1)
conversion_rate = count(conversion_signal in [pull, return]) / batch_size
churn_rate = count(conversion_signal=churn) / batch_size
complaint_rate = count(is_complaint=true) / batch_size
sarcasm_rate = count(is_sarcasm=true) / batch_size
emotion_distribution = {emotion_type: count} / batch_size
```

直接调用 `scripts/aggregate.py`。

---

## Step 4: 抱怨二次聚类（关键洞察来源）

把所有 `is_complaint=true` 的 `complaint_topic` 收集起来，**再过一次 LLM** 做聚类（不是单条标的时候聚，是事后聚——这样标签是从数据中浮现的，不是预设的）。

- 输入：所有抱怨文本片段
- 输出：3-8 个抱怨类别 + 每类的频次 + 每类的代表性原文 3 条
- Prompt：见 `references/cluster_complaints_prompt.md`

如果产品词表（`product_glossary.json`）里预设了候选抱怨类别，作为参考但不强制对齐——允许新类别浮现。

---

## Step 5: 生成报告

调用 `scripts/report.py`，输出一个 Markdown 报告，结构固定：

```
# 推广效果情感分析报告

## 一、整体概览
- 评论总数 / 正负面比例 / 平均强度 / 转化信号占比

## 二、批次趋势
- 折线图：positive_ratio / negative_ratio / conversion_rate 随批次的变化
- 是否检测到拐点（某批次正面率突然下跌 > 10pp）

## 三、转化信号分布
- pull / return / retain / churn 各占多少
- 列出 5 条最典型的转化意向评论原文

## 四、负面抱怨聚类
- 3-8 个抱怨类别，按频次降序
- 每类的代表性原文 3 条

## 五、关键发现与建议
- 基于以上数据，agent 用 3-5 句话总结推广效果

## 附录：抽样核查
- 随机抽 10 条标注，展示 quote 和标签，供人工质量检查
```

---

## Token 优化（这是用户的硬要求）

- ✅ 批处理：每次 LLM 调用处理 20-50 条评论，不是一条一条调
- ✅ 严格 JSON schema：减少 LLM 自由发挥的废话 token
- ✅ 聚合用 Python：不让 LLM 做能用 `count()` 解决的事
- ✅ 抱怨聚类只跑 `is_complaint=true` 的子集：通常 < 30% 总量
- ✅ 报告模板化：除了"关键发现"段，其他字段都是统计值填充

**预估 token 成本**：1000 条评论约消耗 ~15k 输出 token（标注阶段）+ ~2k（聚类阶段），不到 20k。

---

## 资源文件

- `references/labeling_prompt.md` — 单条标注的核心 prompt（含边界案例）
- `references/cluster_complaints_prompt.md` — 抱怨聚类的 prompt
- `references/glossary_template.json` — 产品词表模板（可选）
- `references/methodology.md` — 方法论详解（论文理论根基 + 设计决策依据）
- `scripts/aggregate.py` — 批次聚合统计
- `scripts/report.py` — 报告生成
- `scripts/validate_schema.py` — 标注结果的 JSON schema 校验

## 工作守则

1. **永远不要跳过抽样核查**。Step 5 的附录是数据可信度的最后一道防线。
2. **永远不要让 LLM 做聚合**。统计是 Python 的事。
3. **永远不要相信单条 LLM 标注的绝对值**。看趋势、看比例、看分布，不看绝对数字。
4. **遇到 < 50 条评论的小样本**，跳过批次趋势，直接出整体快照。
5. **遇到非中文评论**，告诉用户本 skill 主要面向中文语料，prompt 没有针对其他语言优化。
