"""
Markdown 报告生成脚本。

用法：
    python report.py \
        --labels labels.json \
        --aggregated aggregated.json \
        --clusters clusters.json \
        --output report.md \
        --product-name "洛克王国世界"

输出固定结构的 Markdown 报告，agent 只需要在最后填写 3-5 句关键发现。
"""

import argparse
import json
import random
from pathlib import Path


def section_overview(agg: dict, product_name: str) -> str:
    o = agg["overall"]
    return f"""# 推广效果情感分析报告 — {product_name}

## 一、整体概览

- **评论总数**：{agg['total_comments']:,} 条
- **批次划分**：每 {agg['batch_size']} 条一个批次，共 {agg['n_batches']} 批
- **正面比例**：{o['positive_ratio'] * 100:.1f}%
- **负面比例**：{o['negative_ratio'] * 100:.1f}%
- **中性比例**：{o['neutral_ratio'] * 100:.1f}%
- **平均情感强度**：{o['intensity_mean']:.2f} / 5
- **正面评论平均强度**：{o['intensity_positive_mean'] or 'N/A'}
- **负面评论平均强度**：{o['intensity_negative_mean'] or 'N/A'}
- **抱怨评论占比**：{o['complaint_rate'] * 100:.1f}%
- **阴阳怪气占比**：{o['sarcasm_rate'] * 100:.1f}%
"""


def section_trend(agg: dict) -> str:
    if agg["n_batches"] < 2:
        return "\n## 二、批次趋势\n\n样本量较小，未做趋势分析。\n"

    lines = ["\n## 二、批次趋势\n",
             "| 批次 | 样本量 | 正面率 | 负面率 | 转化率(pull+return) | 抱怨率 |",
             "|------|--------|--------|--------|----------------------|--------|"]

    for b in agg["batches"]:
        conv = b["conversion_rate_pull"] + b["conversion_rate_return"]
        lines.append(
            f"| {b['batch_id']} | {b['size']} | "
            f"{b['positive_ratio'] * 100:.1f}% | "
            f"{b['negative_ratio'] * 100:.1f}% | "
            f"{conv * 100:.1f}% | "
            f"{b['complaint_rate'] * 100:.1f}% |"
        )

    if agg["alerts"]:
        lines.append("\n### ⚠️ 拐点警告\n")
        for a in agg["alerts"]:
            lines.append(
                f"- 批次 {a['batch_id']}：{a['type']}, "
                f"变化 {a['delta_pp']:+.1f}pp "
                f"({a['from'] * 100:.1f}% → {a['to'] * 100:.1f}%)"
            )

    return "\n".join(lines) + "\n"


def section_conversion(agg: dict, labels: list[dict]) -> str:
    o = agg["overall"]
    lines = ["\n## 三、转化信号分布\n",
             f"- **拉新意向**（pull）：{o['conversion_rate_pull'] * 100:.2f}%",
             f"- **回流意向**（return）：{o['conversion_rate_return'] * 100:.2f}%",
             f"- **留存表态**（retain）：{o['conversion_rate_retain'] * 100:.2f}%",
             f"- **流失信号**（churn）：{o['churn_rate'] * 100:.2f}%",
             "",
             "### 典型转化意向评论\n"]

    # 抽 5 条 pull/return 的代表性原文
    conv_records = [r for r in labels
                    if r["conversion_signal"] in ("pull", "return")]
    sample = random.sample(conv_records, min(5, len(conv_records)))
    for r in sample:
        lines.append(f"- [{r['conversion_signal']}] {r['quote']}")

    if not sample:
        lines.append("（无明确转化意向评论）")

    return "\n".join(lines) + "\n"


def section_complaints(clusters: dict | None) -> str:
    if not clusters or not clusters.get("clusters"):
        return ("\n## 四、负面抱怨聚类\n\n"
                "无足够抱怨样本进行聚类分析。\n")

    lines = ["\n## 四、负面抱怨聚类\n",
             "按抱怨数量降序排列：\n"]

    sorted_clusters = sorted(clusters["clusters"],
                             key=lambda c: c["count"], reverse=True)
    for c in sorted_clusters:
        lines.append(f"### {c['label']}（{c['count']} 条）\n")
        for q in c.get("representative_quotes", [])[:3]:
            lines.append(f"- {q}")
        lines.append("")

    return "\n".join(lines)


def section_emotion(agg: dict) -> str:
    dist = agg["overall"]["emotion_distribution"]
    label_map = {
        "joy": "乐",
        "praise": "好(赞美)",
        "anger": "怒",
        "sadness": "哀",
        "fear": "惧",
        "disgust": "恶",
        "surprise": "惊",
        "neutral": "中性",
    }

    lines = ["\n## 五、情感类型分布\n"]
    for emotion, ratio in dist.items():
        cn = label_map.get(emotion, emotion)
        lines.append(f"- {cn}（{emotion}）：{ratio * 100:.1f}%")
    return "\n".join(lines) + "\n"


def section_audit(labels: list[dict]) -> str:
    """抽样核查：随机抽 10 条展示标签 ↔ quote 对应关系。"""
    sample = random.sample(labels, min(10, len(labels)))

    lines = ["\n## 附录：抽样核查（人工质量检查）\n",
             "随机抽 10 条标注，人工可核查准确率：\n",
             "| 极性 | 强度 | 情感 | 转化 | 讽刺 | 引用 |",
             "|------|------|------|------|------|------|"]

    polarity_label = {1: "正", 0: "中", -1: "负"}
    for r in sample:
        lines.append(
            f"| {polarity_label[r['polarity']]} | "
            f"{r['intensity']} | "
            f"{r['emotion_type']} | "
            f"{r['conversion_signal']} | "
            f"{'✓' if r['is_sarcasm'] else ''} | "
            f"{r['quote']} |"
        )

    return "\n".join(lines) + "\n"


def section_findings_placeholder() -> str:
    return """
## 六、关键发现与建议

> 📝 **TODO（由 agent 填写）**：基于以上数据，用 3-5 句话总结：
>
> 1. 推广效果整体如何？正负面比例和强度说明什么？
> 2. 是否有批次拐点？发生了什么可能的事件？
> 3. 转化信号告诉我们什么？拉新还是回流为主？
> 4. 抱怨聚类中最优先要处理的是哪一类？
> 5. 给推广团队的下一步建议。
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", required=True)
    ap.add_argument("--aggregated", required=True)
    ap.add_argument("--clusters", default=None, help="抱怨聚类 JSON（可选）")
    ap.add_argument("--output", default="report.md")
    ap.add_argument("--product-name", default="（产品名待填）")
    ap.add_argument("--seed", type=int, default=42, help="抽样种子")
    args = ap.parse_args()

    random.seed(args.seed)

    with Path(args.labels).open(encoding="utf-8") as f:
        labels = json.load(f)
    with Path(args.aggregated).open(encoding="utf-8") as f:
        agg = json.load(f)
    clusters = None
    if args.clusters and Path(args.clusters).exists():
        with Path(args.clusters).open(encoding="utf-8") as f:
            clusters = json.load(f)

    sections = [
        section_overview(agg, args.product_name),
        section_trend(agg),
        section_conversion(agg, labels),
        section_complaints(clusters),
        section_emotion(agg),
        section_findings_placeholder(),
        section_audit(labels),
    ]

    with Path(args.output).open("w", encoding="utf-8") as f:
        f.write("\n".join(sections))

    print(f"Report written to {args.output}")


if __name__ == "__main__":
    main()
