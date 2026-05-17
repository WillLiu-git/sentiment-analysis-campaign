# Examples

这个目录包含合成的示例数据，用于演示 skill 的端到端工作流。

## 文件说明

- `labels_sample.json` — 30 条合成的单条标注示例（不是真实玩家评论），覆盖各种边界情况：阴阳怪气、emoji、网络黑话、转化信号、抱怨等
- `clusters_sample.json` — 这 30 条数据的抱怨二次聚类结果示例

## 端到端跑通

从仓库根目录执行：

```bash
# 校验
python scripts/validate_schema.py examples/labels_sample.json

# 聚合（强制分批演示趋势）
python scripts/aggregate.py examples/labels_sample.json \
    --batch-size 15 \
    --force-batching \
    --output /tmp/agg.json

# 出报告
python scripts/report.py \
    --labels examples/labels_sample.json \
    --aggregated /tmp/agg.json \
    --clusters examples/clusters_sample.json \
    --product-name "示例产品" \
    --output /tmp/report.md

cat /tmp/report.md
```

## 为什么没有真实评论数据？

为了避免 PII 和版权问题，本仓库不包含任何真实的玩家评论。`.gitignore` 里也明确禁止了 `raw_comments/` 目录和顶层的 CSV 文件被提交。

如果你想测试真实数据：
1. 自己爬虫拿到的评论数据，放到本地的 `raw_comments/`（会被 gitignore）
2. 跑标注 prompt 得到 `labels.json`
3. 不要把 labels.json 提交到公开仓库（除非数据本身已可公开）
