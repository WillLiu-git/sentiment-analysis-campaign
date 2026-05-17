# Install

> First-time install for `sentiment-analysis-campaign`. After install, the agent reads `SKILL.md` for day-to-day usage.
>
> 本文件只用于首次安装与跨平台 skill 注册。日常使用规则在 `SKILL.md`。

## What this skill is

A reproducible Chinese-comment sentiment analysis workflow for measuring campaign / advertising / content-marketing effectiveness. The skill itself is platform-agnostic — Python scripts, JSON schemas, and prompt templates. This file just tells the agent **how to register the skill so future sessions auto-load it**.

## Setup prompt (paste this into your agent)

Copy-paste this into Claude Code, Codex, OpenClaw, Hermes, or any agent with shell access:

```
Set up https://github.com/WillLiu-git/sentiment-analysis-campaign for me.
Read `install.md` and follow the steps to install the skill and register
it with whichever agent you are running under. Then read `SKILL.md` for
daily usage. After install, don't analyze anything on your own —
just tell me it's ready and wait for me to point you at a comments file.
```

The agent will read this file, clone the repo to a stable location, install the Python dependencies, and register the skill with itself.

---

## Step 1: Clone to a durable location

Use a stable path. **Don't put it in `/tmp`**, the install would not survive a reboot. We recommend `~/Developer/sentiment-analysis-campaign`:

```bash
mkdir -p ~/Developer
git clone https://github.com/WillLiu-git/sentiment-analysis-campaign.git ~/Developer/sentiment-analysis-campaign
cd ~/Developer/sentiment-analysis-campaign
```

## Step 2: Install Python dependencies

The skill's scripts use only the Python standard library (`json`, `argparse`, `pathlib`, `statistics`, `collections`, `random`) — **no external dependencies**. As long as you have Python 3.10+, you are done:

```bash
python3 --version  # must be >= 3.10
python3 scripts/validate_schema.py examples/labels_sample.json
```

If the last command prints `OK: 30 records, all valid.`, the install works.

## Step 3: Register the skill with your agent

This is the platform-specific bit. **The agent should detect which harness it is running under and execute the matching block automatically.** Users who run the steps manually pick the block that matches their agent.

### 3a. Claude Code

Add an `@`-import to your global `CLAUDE.md` so every new session auto-loads the skill:

```bash
mkdir -p ~/.claude
echo "" >> ~/.claude/CLAUDE.md
echo "@~/Developer/sentiment-analysis-campaign/SKILL.md" >> ~/.claude/CLAUDE.md
```

Alternative (works with Claude Code's directory-based skill discovery):

```bash
mkdir -p ~/.claude/skills
ln -sfn ~/Developer/sentiment-analysis-campaign ~/.claude/skills/sentiment-analysis-campaign
```

Either path is fine; the `@`-import is cleaner if you already have a global CLAUDE.md, the symlink is cleaner if you don't.

### 3b. Codex (OpenAI Codex CLI / app)

Symlink the repo into Codex's global skills directory:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
ln -sfn ~/Developer/sentiment-analysis-campaign "${CODEX_HOME:-$HOME/.codex}/skills/sentiment-analysis-campaign"
```

Codex's skill scanner looks for the file literally named `SKILL.md` inside each skill directory — which is exactly what this repo provides at the top level.

### 3c. OpenClaw

OpenClaw follows the same convention as Claude Code:

```bash
mkdir -p ~/.openclaw/skills
ln -sfn ~/Developer/sentiment-analysis-campaign ~/.openclaw/skills/sentiment-analysis-campaign
```

If you keep your skills in a single source-of-truth directory and want all three harnesses to share them:

```bash
# Pick one canonical location
mkdir -p ~/skills
mv ~/Developer/sentiment-analysis-campaign ~/skills/sentiment-analysis-campaign  # or symlink it here

# Point every agent at the same directory
ln -sfn ~/skills ~/.claude/skills
ln -sfn ~/skills ~/.codex/skills
ln -sfn ~/skills ~/.openclaw/skills
```

### 3d. Hermes Agent

Hermes's skill loader requires (a) a file literally named `SKILL.md`, and (b) YAML frontmatter with `name` and `description`. Both are satisfied by this repo's top-level `SKILL.md`. To register:

```bash
# Edit ~/.hermes/config.yaml and add this repo's parent dir to skills.external_dirs:
#
# skills:
#   external_dirs:
#     - ~/Developer/sentiment-analysis-campaign/..
```

Or paste this prompt into a Hermes session whenever you want to use the skill, without permanent registration:

```
Read ~/Developer/sentiment-analysis-campaign/SKILL.md in full before
analyzing my comments. The scripts/ directory has the aggregation and
report tools; the references/ directory has the labeling prompt.
```

### 3e. Other agent harnesses (Cursor, Cline, Aider, etc.)

If your harness reads `AGENTS.md` (an emerging convention adopted by Codex, Cursor in some modes, and others):

```bash
cd ~/Developer/sentiment-analysis-campaign
# Symlink AGENTS.md -> SKILL.md so AGENTS.md-aware tools see the same content
ln -sf SKILL.md AGENTS.md
```

If your harness has no auto-load mechanism, just paste this at the start of any session:

```
Read ~/Developer/sentiment-analysis-campaign/SKILL.md and follow its workflow when I ask you to analyze comments.
```

## Step 4: Verify

Quick end-to-end smoke test using the synthetic sample data:

```bash
cd ~/Developer/sentiment-analysis-campaign

python3 scripts/validate_schema.py examples/labels_sample.json
python3 scripts/aggregate.py examples/labels_sample.json --batch-size 15 --force-batching --output /tmp/agg.json
python3 scripts/report.py \
    --labels examples/labels_sample.json \
    --aggregated /tmp/agg.json \
    --clusters examples/clusters_sample.json \
    --product-name "Demo Product" \
    --output /tmp/report.md

head -30 /tmp/report.md
```

You should see a report like:

```
# 推广效果情感分析报告 — Demo Product

## 一、整体概览

- **评论总数**：30 条
- **批次划分**：每 15 条一个批次，共 2 批
- **正面比例**：50.0%
...
```

If you got this, everything works.

## Step 5: Try it for real

Start a new agent session (Claude Code, Codex, OpenClaw, whichever you registered with) and say:

> 我有一批评论需要做推广效果情感分析，文件在 `~/path/to/comments.csv`

The agent should automatically consult the skill, walk through the 5-step workflow (input diagnosis → LLM labeling → Python aggregation → complaint clustering → report), and produce a report.

If the skill doesn't trigger, paste this manually:

> 用 `sentiment-analysis-campaign` skill 分析 `~/path/to/comments.csv`

## Updates

To update an installed skill:

```bash
cd ~/Developer/sentiment-analysis-campaign
git pull --ff-only
```

That's it — no daemon to restart, no PATH to refresh. The symlinks point at the repo directly, so any update propagates immediately.

## Uninstall

```bash
rm -f ~/.claude/skills/sentiment-analysis-campaign
rm -f ~/.codex/skills/sentiment-analysis-campaign
rm -f ~/.openclaw/skills/sentiment-analysis-campaign
# Optionally also remove the repo itself:
rm -rf ~/Developer/sentiment-analysis-campaign
# And remove the @-import line from ~/.claude/CLAUDE.md if you added one.
```

## Troubleshooting

**"Permission denied" on `ln -sfn`**: On most systems this happens because you are trying to symlink across a filesystem boundary or onto a path you don't own. Fall back to `cp -r` (skill files are tiny and rarely change between updates):

```bash
cp -r ~/Developer/sentiment-analysis-campaign ~/.claude/skills/
```

**`python3` is not Python 3.10+**: macOS Monterey and earlier ship with Python 3.9. Install a newer version via [pyenv](https://github.com/pyenv/pyenv) or `brew install python@3.12`.

**The skill doesn't auto-trigger in Claude Code**: Run `/skills` inside Claude Code to confirm it's loaded. If not, double-check that `~/.claude/CLAUDE.md` actually contains the `@`-import line, or that `~/.claude/skills/sentiment-analysis-campaign/SKILL.md` exists and has YAML frontmatter (it should — the top-level `SKILL.md` does).

**Codex doesn't see the skill**: Codex requires `$CODEX_HOME/skills/<name>/SKILL.md` to exist. If you used a symlink to the directory, check the symlink resolves: `ls -L ~/.codex/skills/sentiment-analysis-campaign/SKILL.md`.

**Hermes Agent surfaces 0 skills**: Confirm `skills.external_dirs` in `~/.hermes/config.yaml` points at the **parent** directory of `sentiment-analysis-campaign/`, not at the skill folder itself. Hermes scans children of the configured dirs.
