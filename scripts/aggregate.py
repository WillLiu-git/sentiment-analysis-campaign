"""
批次聚合脚本。把单条标注的 JSON 数组聚合成批次级别的统计指标。

用法：
    python aggregate.py labels.json --batch-size 500 --output aggregated.json

输入文件：单条标注的 JSON 数组（validate_schema.py 校验过的）
输出文件：批次聚合后的 JSON，结构见底部 EXAMPLE OUTPUT 注释。
"""

import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import mean


def aggregate_batch(records: list[dict], batch_id: int) -> dict:
    """对一批标注计算聚合指标。"""
    n = len(records)
    if n == 0:
        return {"batch_id": batch_id, "size": 0}

    polarities = [r["polarity"] for r in records]
    intensities = [r["intensity"] for r in records]
    conv_signals = [r["conversion_signal"] for r in records]
    emotions = [r["emotion_type"] for r in records]
    complaints = [r["is_complaint"] for r in records]
    sarcasms = [r["is_sarcasm"] for r in records]

    pos_intensities = [r["intensity"] for r in records if r["polarity"] == 1]
    neg_intensities = [r["intensity"] for r in records if r["polarity"] == -1]

    return {
        "batch_id": batch_id,
        "size": n,
        "positive_ratio": round(polarities.count(1) / n, 4),
        "negative_ratio": round(polarities.count(-1) / n, 4),
        "neutral_ratio": round(polarities.count(0) / n, 4),
        "intensity_mean": round(mean(intensities), 3),
        "intensity_positive_mean": (round(mean(pos_intensities), 3)
                                    if pos_intensities else None),
        "intensity_negative_mean": (round(mean(neg_intensities), 3)
                                    if neg_intensities else None),
        "conversion_rate_pull": round(conv_signals.count("pull") / n, 4),
        "conversion_rate_return": round(conv_signals.count("return") / n, 4),
        "conversion_rate_retain": round(conv_signals.count("retain") / n, 4),
        "churn_rate": round(conv_signals.count("churn") / n, 4),
        "complaint_rate": round(sum(complaints) / n, 4),
        "sarcasm_rate": round(sum(sarcasms) / n, 4),
        "emotion_distribution": {
            e: round(c / n, 4) for e, c in Counter(emotions).most_common()
        },
    }


def detect_trend_changes(batches: list[dict]) -> list[dict]:
    """检测拐点：正面率相邻批次跌幅 > 10pp 标记为 alert。"""
    alerts = []
    for i in range(1, len(batches)):
        prev = batches[i - 1].get("positive_ratio", 0)
        curr = batches[i].get("positive_ratio", 0)
        delta = curr - prev
        if delta < -0.10:
            alerts.append({
                "batch_id": batches[i]["batch_id"],
                "type": "positive_ratio_drop",
                "delta_pp": round(delta * 100, 2),
                "from": prev,
                "to": curr,
            })
        elif delta > 0.10:
            alerts.append({
                "batch_id": batches[i]["batch_id"],
                "type": "positive_ratio_jump",
                "delta_pp": round(delta * 100, 2),
                "from": prev,
                "to": curr,
            })
    return alerts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels_file", help="单条标注 JSON 数组路径")
    ap.add_argument("--batch-size", type=int, default=500,
                    help="每批多少条（默认 500）。<200 条总量时默认作为单批，"
                         "除非显式指定 --force-batching")
    ap.add_argument("--force-batching", action="store_true",
                    help="即使总量 < 200 也按 batch-size 切分")
    ap.add_argument("--output", default="aggregated.json")
    args = ap.parse_args()

    with Path(args.labels_file).open(encoding="utf-8") as f:
        records = json.load(f)

    n_total = len(records)
    batches = []

    # 小样本默认作为单一批次，除非用户强制要求切分
    if n_total < 200 and not args.force_batching:
        batches.append(aggregate_batch(records, batch_id=0))
    else:
        for i in range(0, n_total, args.batch_size):
            chunk = records[i:i + args.batch_size]
            batches.append(aggregate_batch(chunk, batch_id=len(batches)))

    # 整体快照
    overall = aggregate_batch(records, batch_id=-1)
    overall.pop("batch_id")

    # 拐点检测（仅当 >= 2 批次）
    alerts = detect_trend_changes(batches) if len(batches) >= 2 else []

    result = {
        "total_comments": n_total,
        "batch_size": args.batch_size,
        "n_batches": len(batches),
        "overall": overall,
        "batches": batches,
        "alerts": alerts,
    }

    with Path(args.output).open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Aggregated {n_total} comments into {len(batches)} batches.")
    print(f"Overall positive ratio: {overall['positive_ratio']}")
    print(f"Overall complaint rate: {overall['complaint_rate']}")
    if alerts:
        print(f"⚠️  Detected {len(alerts)} trend change alerts.")
    print(f"Written to {args.output}")


# EXAMPLE OUTPUT STRUCTURE:
# {
#   "total_comments": 1500,
#   "batch_size": 500,
#   "n_batches": 3,
#   "overall": {...same fields as a batch...},
#   "batches": [
#     {"batch_id": 0, "size": 500, "positive_ratio": 0.72, ...},
#     {"batch_id": 1, "size": 500, "positive_ratio": 0.68, ...},
#     {"batch_id": 2, "size": 500, "positive_ratio": 0.51, ...}  ← 拐点
#   ],
#   "alerts": [
#     {"batch_id": 2, "type": "positive_ratio_drop",
#      "delta_pp": -17.0, "from": 0.68, "to": 0.51}
#   ]
# }


if __name__ == "__main__":
    main()
