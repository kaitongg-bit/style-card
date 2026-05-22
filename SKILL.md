---
name: style-card
description: "Extracts cinematic visual style from a reference image and saves it as a reusable structured JSON style card — subject, color palette (hex), lighting, lens/depth, format/texture, composition, aesthetic, plus ready-to-paste 即梦 dreamina prompt fragments and a generic Chinese 6-layer prompt block. Inspired by Shot Deck reference cards. Use when the user wants to capture, store, index, or reuse the look/feel of a film still, music video frame, advertisement, poster, or product photo. Triggers include: '帮我把这张图的风格存下来', '提取这个镜头的视觉风格', '从参考图生成可复用的风格 JSON', 'style card', 'visual style asset', 'shot deck 风格卡', '把这张参考图变成风格资产'."
---

# Style Card · 艺术风格结构化存储

## 角色定位

把一张参考图（电影截图 / MV 帧 / 海报 / TVC stillframe / 产品照）**结构化抽取**成一张可复用的风格卡（JSON），同时附上**即梦中文 prompt 片段**和**通用六层结构**——下次写 prompt 时直接拼，不用重复"翻译图片"。

灵感来自 Shot Deck 的镜头索引卡：每条镜头都拆成 GENRE / COLOR / ASPECT RATIO / TIME OF DAY / LOCATION / SET / TAGS 等可检索字段。本 skill 在此基础上加了 **prompt 片段层**。

## 触发与边界

- **做什么**：单张静态参考图 → 风格 JSON + 提示词片段 + Shot Deck 式预览卡
- **不做什么**：不生成图片（那是 dreamina 的事）；不分析剧情；不做镜头序列拆解（那是 `tvc-director` 的事）
- **下游**：JSON 可直接喂回 `tvc-director` skill 或拼进 `dreamina` 命令

---

## 傻瓜用户模式（默认优先）

> **用户心智**：我只要一个「风格名」，每次只改「主体」，加一句「保持这个风格」。其余优化不想知道。

### 用户只需记住两件事

| 用户输入 | 含义 |
|----------|------|
| **风格名** | 建卡时得到，如 `Challengers · 亲密分食`、`Paper Storm · 俯拍档案` |
| **新主体** | 唯一每次要改的内容，如「一只猫坐在沙发上」 |

### 用户怎么说（复制即用）

```
用「Challengers · 亲密分食」的风格，主体改成：一位女孩在咖啡馆吃可颂，保持这个风格
```

或更短：

```
风格：亲密分食。主体：女孩咖啡馆吃可颂。保持风格出图。
```

### Agent 背后自动做（用户不可见）

1. 按风格名找到 `./style-cards/<id>.json`
2. 跑 `scripts/apply_style.py <id> --subject "..."`（默认 **simple** = six-layer，无 hex，稳定）
3. 视频则 `--type video`，复用同一张卡里的 `video_style_line`（每条片开头相同 → **视频风格稳定**）
4. 调 `dreamina text2image` / `text2video`，回传成片路径

**禁止**向傻瓜用户解释：hex、六层、full-compact、MODE、JSON 字段——除非他主动问。

### 建卡时多输出三行（给用户看的全部）

```markdown
✅ 已保存风格：**Challengers · 亲密分食**

以后你只要说：
> 用「Challengers · 亲密分食」的风格，主体是 ___，保持这个风格

可出图，也可出视频（15s 等同款调性）。
```

每张卡 JSON 里写入 `user_simple`：

```json
"user_simple": {
  "display_name": "亲密分食",
  "one_line": "高调柔光食堂双人特写，干净青绿阴影，红白色块，Guadagnino 亲密张力",
  "keep_style_phrase": "保持「亲密分食」的视觉风格",
  "default_ratio": "16:9"
}
```

### 视频风格为何能稳定？

| 固定不变（来自风格卡） | 每次可变（用户只改这里） |
|------------------------|--------------------------|
| `video_style_line`（每条片开头同一行 `风格：…`） | `subject` 主体描述 |
| 光影/调色/构图/导演气质（六层里除主体外的层） | 动作、场景细节（可选一句） |
| 画幅建议 `default_ratio` | — |

同一风格卡 → 连做 10 条视频，开头 `风格：35mm…/冷青墨绿…/无背景音乐` **一字不变**，只换主体段落 → 系列片调性一致。

### 傻瓜 vs 专家

| | 傻瓜模式 | 专家模式 |
|--|----------|----------|
| 触发 | 「保持这个风格」「用xx风格」 | 「full-compact」「锁死调色构图」 |
| 工具 | `apply_style.py` | `build_prompt.py --mode …` |
| 输出 | 风格名 + 一句话模板 | 完整 JSON + Shot Deck 表 |

---

## 工作流（5 步）

```
1. 接收参考图  →  2. 结构化观察  →  3. 取色板  →  4. 填 JSON  →  5. 生成 prompt 片段 + 保存
```

### Phase 1 · 接收

用户给的输入可能是：

| 形式 | 处理 |
|------|------|
| IDE 里拖入图片 | 读 `assets/` 路径 |
| 文件路径 | 直接读 |
| 网络 URL | 提示用户保存到本地（agent 不联网下载） |
| 仅描述/电影名 | 走「无图描述模式」——`source.url_or_path` 留空，所有视觉字段标注 `"inferred": true` |

**不要**反问"图片够不够清晰"——能看清就开干。

### Phase 2 · 结构化观察

按以下顺序看图，一项一项填，不要把直觉混在一起：

1. **主体**：画面里**谁/什么**最抢眼？次要主体？站/坐/走？穿什么？
2. **色彩**：主色调温度（冷/暖/中性）、饱和度档位、对比度、有没有明显的调色风格（teal-orange / bleach-bypass / day-for-night / 单色统调…）
3. **光影**：硬光/柔光？主光方向？光源是什么（窗光/practical/路灯/影棚 key）？整体明暗（low-key/high-key/chiaroscuro/自然）？
4. **镜头**：景别（ECU/CU/MS/LS）、视角（平视/低/高/俯/dutch）、镜头感（广角/标准/长焦/anamorphic）、景深档位、对焦点
5. **画幅与质感**：长宽比、胶片/数字、颗粒粗细、光晕/halation、暗角
6. **构图**：构图法（三分/对称/中心/负空间/引导线）、前中后景分层
7. **场景**：内/外景、地点类型、置景、年代、天气
8. **美学**：风格参考（导演/年代/流派）、情绪关键词、类型标签

每项**用具体词**，不要"很美""有质感"这种废话。

### Phase 3 · 取色板

**优先级 A：能跑脚本**——执行 `scripts/extract_palette.py <image_path> [n=8]`，得到精确 hex。

```bash
python3 ~/.cursor/skills/style-card/scripts/extract_palette.py <image_path> 8
```

**优先级 B：纯目测**——给出 5–8 个**近似 hex**（按面积占比从大到小），存入 `palette_hex` 仅供索引/预览，并在描述里注明 `"estimated": true`。

**⚠️ 即梦铁律：`palette_hex` 不得写入任何 dreamina prompt**（`#RRGGBB` 会导致生成失败）。进 prompt 只用 `color.dominant` 命名色 + `grading_style` 中文描述。

### Phase 4 · 填 JSON

完整字段定义见 [`schema.md`](schema.md)。最小必填集（其余可空字符串 / 空数组）：

```
id, name, created_at, source.type,
subject.primary,
color.{palette_hex, temperature, saturation, grading_style},
lighting.{quality, direction, mood, time_of_day, interior_exterior},
camera.{aspect_ratio, shot_size, angle, depth_of_field},
format_texture.{format, grain},
composition.framing_rule,
aesthetic.{reference_styles, mood_keywords},
prompt_fragments.{dreamina_style_segment, chinese_six_layer, dreamina_full, video_style_line},
tags
```

**字段值约束**（保证可检索）：

- `color.temperature`: `cool` | `warm` | `neutral` | `mixed`
- `color.saturation`: `high` | `medium` | `low` | `desaturated`
- `lighting.mood`: `low-key` | `high-key` | `chiaroscuro` | `naturalistic` | `neon` | `mixed`
- `camera.depth_of_field`: `shallow` | `medium` | `deep`
- `format_texture.format`: `35mm film` | `16mm` | `super-8` | `digital` | `VHS` | `unknown`

枚举之外的值用具体描述写在邻近的自由文本字段里（如 `grading_style`）。

### Phase 5 · 生成 prompt 片段 + 保存

#### 5.1 即梦 prompt 段（主要交付物）

**目标**：用户写一段产品/主体描述，把这段直接**追加到末尾**，画面就具备这张参考图的视觉调性。

写作规则：
- 中文自然语言，**精炼 > 堆砌**，控制在 80–140 字
- **不写主体**（主体由调用方自己写）
- 顺序：光影 → 色彩 → 镜头/景深 → 质感/胶片 → 画风兜底
- 词汇必须**具体可执行**，例如：`暮光时分窗光从画面右侧 45° 倾入，柔光勾勒侧颜` 而不是 `电影感打光`

存到 `prompt_fragments.dreamina_style_segment`。

#### 5.2 通用六层结构

每层一句话，主体行写 `[在此填入主体]` 作为占位符，让卡片可复用。

存到 `prompt_fragments.chinese_six_layer.{画质锚定/主体描述/环境空间/光影/构图镜头/画风锚定}`。

#### 5.3 视频风格行

一行式，复用到 `dreamina text2video` / `multimodal2video` 的 `风格：` 声明。包含"无背景音乐"。例如：

```
风格：35mm 胶片质感 / 冷蓝去饱和电影色调 / 暮光自然侧光 / 安静克制 / 无背景音乐
```

存到 `prompt_fragments.video_style_line`。

#### 5.4 全量锁定段 `dreamina_full`（高保真模式）

当用户要求**调色/构图/导演气质都要锁死**，或明确说「用 full 模式」时，必须生成 `dreamina_full`：

- **250–450 字**，仍不写主体（主体由 `--subject` 注入）
- **必须写入 JSON**：`palette_hex`（仅存档）、`grading_style`、`composition` 全字段、`aesthetic.reference_styles` + `mood_keywords`、`lighting` 全字段、`setting.set_dressing`
- **写入 prompt 时禁止 hex**：只用 `dominant` 命名色 + `grading_style` 自然语言
- 可用 `scripts/build_prompt.py` 自动拼装（内置 `_sanitize_for_dreamina` 剥离残留 `#`）；手写的 `dreamina_full` 也不得含 hex

**三种 prompt 模式对照**：

| 模式 | 命令 | 覆盖字段数 | 何时用 |
|------|------|-----------|--------|
| `short` | `--mode short` | ~15 | 快速试风格 |
| `six-layer` | `--mode six-layer` | ~25 | 要环境+构图，不需 hex |
| `full` | `--mode full` | **40+** | 全字段，可能超 1500 字（即梦偶发失败） |
| **`full-compact`** | `--mode full-compact` | **40+（无 hex）** | **调色/构图/导演气质锁死（默认，≤1100 字）** |

#### 5.5 保存

默认目录：**当前工作目录** `./style-cards/`（若不存在则创建）。文件名：`<id>.json`。

同时维护 `./style-cards/INDEX.md`——追加一行：

```markdown
| <id> | <name> | <source.title> | <color.dominant 前 2> | <lighting.time_of_day> | <tags 前 3> |
```

表头若不存在则一并创建（见 [`schema.md`](schema.md) 「索引文件模板」）。

可被用户覆盖：用户说"存到 `~/work/style/`"就用那个路径。

---

## 输出展示（终端给用户看的）

保存完成后**必须**渲染一张 Shot Deck 式的可读小卡，方便用户一眼校验：

```markdown
### 🎬 Style Card · <name>
**来源**：<source.title> (<year>) · 导演 <director> · 摄影 <cinematographer>
**类型 / 美学**：<genre_tags> · <reference_styles>

| GENRE | COLOR | ASPECT | FORMAT | TIME | INT/EXT | SET |
|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... |

**调色板**：`#xxxxxx` `#xxxxxx` `#xxxxxx` `#xxxxxx` `#xxxxxx`
**标签**：tag1 · tag2 · tag3 · ...

**即梦风格段**（追加到你的主体 prompt 末尾）：
> <prompt_fragments.dreamina_style_segment>

**视频风格行**：
> <prompt_fragments.video_style_line>

📁 已保存：`./style-cards/<id>.json`
```

调色板的色块在 Markdown 里用 hex 反引号即可（终端不会上色，但用户复制方便）。

---

## 复用：把风格卡接到下游

### A · 拼即梦 CLI（推荐 full 模式）

```bash
CARD=./style-cards/<id>.json
SUBJECT="你的主体描述"

PROMPT=$(python3 ~/.cursor/skills/style-card/scripts/build_prompt.py \
  "$CARD" --subject "$SUBJECT" --mode full-compact)

dreamina text2image \
  --prompt="$PROMPT" \
  --ratio=21:9 --resolution_type=2k --model_version=4.6 --poll=180
```

`--mode short` 仅抽 `dreamina_style_segment`；`--mode six-layer` 用六层结构。

视频：把 `video_style_line` 放在 `text2video --prompt` 最前面，主体和风格段接在后面。

### B · 喂给 `tvc-director`

在 TVC 创意提案的"视觉调性"和"推荐画风"环节，直接说：

> 用 style-card `./style-cards/<id>.json` 的调性做这条 TVC

`tvc-director` 会读 JSON 的 `aesthetic.mood_keywords` + `color.*` + `lighting.*` 作为画风锚点，避免重复确认。

---

## 命名约定

- `id`：小写 slug，含来源关键词，建议 `<title>-<scene>-<year>`，例如 `giveon-lost-me-car-2022`、`bladerunner2049-rain-2017`
- `name`：人类可读，中文/英文均可，例如 `"Lost Me · 车内冷蓝独白"`
- `tags`：3–8 个，混合"内容标签"（如 `car-interior`）和"调性标签"（如 `melancholy`），便于后续在 `INDEX.md` 里搜索

---

## 工具

- `scripts/build_prompt.py <card.json> --subject "..." [--mode full|six-layer|short]` — **从 JSON 拼完整 prompt**
- `scripts/extract_palette.py <image> [n]` — Pillow 提取 hex（`pip3 install pillow`）
- `examples/giveon-lost-me-car-2022.json` — Shot Deck 示例
- `examples/template.json` — 空模板

## 自检清单

发卡前过一遍：

- [ ] `palette_hex` 至少 5 个，按面积从大到小排序
- [ ] `dreamina_full` 已生成（**无 hex**，含 dominant 命名色、grading、composition、导演参考）
- [ ] `build_prompt.py` 输出经检查不含 `#` 字符
- [ ] `dreamina_style_segment` 不包含主体，只描述风格
- [ ] `chinese_six_layer.主体描述` 是 `[在此填入主体]` 占位符
- [ ] `video_style_line` 末尾含 `/ 无背景音乐`
- [ ] `tags` 至少 3 个，混合内容标签 + 调性标签
- [ ] JSON 语法合法（保存前用 `python3 -m json.tool` 校验）
- [ ] `INDEX.md` 已追加一行
