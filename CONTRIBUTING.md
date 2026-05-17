# Contributing Guide / 贡献指南

感谢有兴趣贡献。这个 skill 的核心价值是 **prompt 工程 + 数据流设计**，所以贡献的方式可能和传统代码项目不太一样。

## 最有价值的三种贡献

### 1. 边界案例（最重要）

`references/labeling_prompt.md` 里有一张"10 个边界案例"的表。每加一个真实评论案例（特别是当前 prompt 标错的那种），就能提升一类标注的准确率。

**贡献流程**：
1. 在 issue 里贴出错标的评论原文 + 当前 prompt 的输出 + 你认为的正确标注
2. 经过 1-2 位 maintainer 确认是真实的失败案例（而不是个人风格分歧），合并到 prompt
3. 在 README 的 Acknowledgments 里署名

**好的边界案例长什么样**：
- ✅ "终于学会做游戏了 [doge]"——讽刺 + emoji 提示，单独看任何一个都不够
- ✅ "yyds"——网络黑话不在词典里
- ❌ "这游戏真好玩"——太简单，所有 prompt 都能正确标
- ❌ "我个人觉得这条应该是 4 分而不是 5 分"——主观分歧不算 bug

### 2. 产品词表

`references/glossary_template.json` 提供了"洛克王国世界"作为示例。如果你在做其他产品/行业的分析，欢迎贡献你的词表作为参考案例（放到 `examples/glossaries/` 目录下）。

匿名化要求：
- ✅ 公开 IP 的实体名（角色、地名、机制）可以保留
- ❌ 不要提交真实玩家评论原文（除非已公开发表）
- ❌ 不要提交内部商业敏感信息（如未发布的产品代号、KPI 数据）

### 3. 脚本鲁棒性

`scripts/` 下的 Python 代码处理边界情况的能力还可以加强：
- 空批次（某批没有任何抱怨评论）
- 极端不均衡（99% 正面 / 1% 负面）
- 输入格式异常（带 BOM 的 UTF-8、CRLF 换行、引号嵌套）

发现 bug 直接开 issue 或 PR。

## 不接受的贡献

- 把 SnowNLP / jieba / 词典匹配加回来（请阅读 `references/methodology.md` 理解为什么抛弃它们）
- 让 LLM 做聚合统计（同上，会引入不可估计的误差）
- 增加配置项让 skill 行为变得"灵活"（每加一个配置项，结果的可重复性就降一档；这个 skill 的设计哲学是约束 > 灵活）

## 提交流程

```bash
# Fork → clone → branch
git checkout -b feat/your-improvement

# 改完后跑测试
python scripts/validate_schema.py examples/labels_sample.json

# 提交
git commit -m "feat: add sarcasm edge case for gaming slang"
git push origin feat/your-improvement

# 在 GitHub 上发 PR
```

PR 里请说明：
- 解决了什么问题
- 改之前的预期失败案例
- 改之后该案例的预期表现

## 致谢

方法论根基：**深身不息团队**（论文：《此景何以触情？短视频助力非遗传播的场景样态与情感表征》）

工具与 skill 框架：**Anthropic Claude Skills**
