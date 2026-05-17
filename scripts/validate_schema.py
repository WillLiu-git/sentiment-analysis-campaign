"""
JSON Schema 校验脚本。

用法：
    python validate_schema.py labels.json

如果标注结果不符合 schema，打印每条错误并退出。
"""

import json
import sys
from pathlib import Path

VALID_POLARITY = {-1, 0, 1}
VALID_INTENSITY = {1, 2, 3, 4, 5}
VALID_EMOTION = {"joy", "praise", "anger", "sadness", "fear",
                 "disgust", "surprise", "neutral"}
VALID_CONVERSION = {"pull", "return", "retain", "churn", "none"}
REQUIRED_FIELDS = ["id", "polarity", "intensity", "emotion_type",
                   "conversion_signal", "is_complaint", "complaint_topic",
                   "is_sarcasm", "quote"]


def validate_one(record: dict, idx: int) -> list[str]:
    """校验一条标注记录，返回错误信息列表（空表示无错）。"""
    errors = []

    # 字段完整性
    for f in REQUIRED_FIELDS:
        if f not in record:
            errors.append(f"[{idx}] missing field: {f}")

    if errors:
        return errors

    # 枚举值
    if record["polarity"] not in VALID_POLARITY:
        errors.append(f"[{idx}] polarity must be in {VALID_POLARITY}, "
                      f"got {record['polarity']}")
    if record["intensity"] not in VALID_INTENSITY:
        errors.append(f"[{idx}] intensity must be in {VALID_INTENSITY}, "
                      f"got {record['intensity']}")
    if record["emotion_type"] not in VALID_EMOTION:
        errors.append(f"[{idx}] emotion_type must be in {VALID_EMOTION}, "
                      f"got {record['emotion_type']}")
    if record["conversion_signal"] not in VALID_CONVERSION:
        errors.append(f"[{idx}] conversion_signal must be in "
                      f"{VALID_CONVERSION}, got {record['conversion_signal']}")

    # 类型
    if not isinstance(record["is_complaint"], bool):
        errors.append(f"[{idx}] is_complaint must be bool")
    if not isinstance(record["is_sarcasm"], bool):
        errors.append(f"[{idx}] is_sarcasm must be bool")

    # 条件性字段
    if record.get("is_complaint") is True and not record.get("complaint_topic"):
        errors.append(f"[{idx}] is_complaint=true but complaint_topic empty")
    if record.get("is_complaint") is False and record.get("complaint_topic"):
        errors.append(f"[{idx}] is_complaint=false but complaint_topic "
                      f"non-null: {record['complaint_topic']}")

    # quote 长度
    quote = record.get("quote", "")
    if not quote:
        errors.append(f"[{idx}] quote is empty")
    elif len(quote) > 30:
        errors.append(f"[{idx}] quote exceeds 30 chars: {len(quote)}")

    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_schema.py <labels.json>")
        sys.exit(1)

    path = Path(sys.argv[1])
    with path.open(encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        print("ERROR: top-level must be a JSON array")
        sys.exit(1)

    all_errors = []
    for i, record in enumerate(data):
        all_errors.extend(validate_one(record, i))

    if all_errors:
        print(f"Found {len(all_errors)} validation errors:")
        for err in all_errors:
            print(f"  {err}")
        sys.exit(1)
    else:
        print(f"OK: {len(data)} records, all valid.")


if __name__ == "__main__":
    main()
