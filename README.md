# Style Card · Cursor Skill

从参考图提取可复用的**艺术风格 JSON**，并稳定对接即梦官方 `dreamina` CLI 出图/出视频。镜头索引卡思路参考 Shot Deck。

## 功能

- 参考图 → 结构化风格卡（色调 / 打光 / 构图 / 导演气质等）
- **傻瓜模式**：用户只说「风格名 + 新主体 + 保持这个风格」
- 自动拼即梦 prompt（**禁止 hex 进 prompt**，`#RRGGBB` 会导致即梦失败）
- 视频风格稳定：同一张卡的 `video_style_line` 每条片固定复用

## 安装（Cursor Agent Skill）

```bash
git clone https://github.com/<YOUR_USER>/style-card.git ~/.cursor/skills/style-card
```

重启 Cursor 或新开对话后，Agent 会在你说「存风格」「保持这个风格」时自动加载。

## 傻瓜用法

### 1. 建风格（一次）

在 Cursor 里发一张参考图：

> 帮我把这张图存成风格资产

得到例如：**亲密分食**、**冷青档案**。

### 2. 用风格（每次只改主体）

> 用「亲密分食」的风格，主体改成：一位女孩在咖啡馆吃可颂，保持这个风格

Agent 会自动读 `style-cards/*.json` 并调用即梦 CLI。

### 3. 命令行（可选）

```bash
# 拼 prompt（不提交即梦）
python3 ~/.cursor/skills/style-card/scripts/apply_style.py \
  challengers-intimate-churro-2024 \
  --subject "一位女孩在咖啡馆吃可颂"

# 出图
PROMPT=$(python3 ~/.cursor/skills/style-card/scripts/apply_style.py \
  examples/style-cards/paper-storm-overhead-investigation.json \
  -s "白色浴缸里的产品" -t image)

dreamina text2image --prompt="$PROMPT" --ratio=21:9 --resolution_type=2k --model_version=4.6 --poll=180
```

视频：

```bash
python3 scripts/apply_style.py <style-id> -s "你的主体与动作" -t video
```

## 目录结构

```
style-card/
├── SKILL.md              # Cursor Agent 主指令
├── schema.md             # JSON 字段说明
├── README.md
├── scripts/
│   ├── apply_style.py    # 傻瓜模式：风格 + 主体 → prompt
│   ├── build_prompt.py   # 专家模式：short / six-layer / full-compact
│   └── extract_palette.py # 可选：从图片提取 hex（仅 JSON 存档，不进 prompt）
└── examples/
    ├── template.json
    ├── giveon-lost-me-car-2022.json
    └── style-cards/      # 示例风格卡
```

## 即梦重要约束

| 规则 | 说明 |
|------|------|
| **hex 不进 prompt** | `palette_hex` 只存在 JSON 里给人看，写入 prompt 会失败 |
| **调色用命名色** | `dominant` + `grading_style` 自然语言描述 |
| **稳定推荐** | `apply_style.py` 默认 `six-layer`；视频复用 `video_style_line` |

## 示例风格卡

| ID | 显示名 | 一句话 |
|----|--------|--------|
| `challengers-intimate-churro-2024` | 亲密分食 | 食堂高调柔光、青绿阴影、双人特写 |
| `paper-storm-overhead-investigation` | 冷青档案 | 俯拍对称、深青地板、黄色便利贴 |

## 依赖

- Cursor（Agent Skills）
- 可选：即梦官方 `dreamina` CLI + 已 `dreamina login`
- 可选：`pip3 install pillow`（仅 `extract_palette.py` 取色用）

## License

MIT — see [LICENSE](LICENSE).
