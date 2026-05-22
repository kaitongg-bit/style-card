# Style Card · JSON Schema 详表

每个 Style Card 是一个 JSON 文件。本文件定义字段含义、取值范围和填写约定。

## 顶层结构

```json
{
  "$schema": "style-card@1",
  "id": "string (slug)",
  "name": "string (人类可读)",
  "created_at": "YYYY-MM-DD",
  "source": { ... },
  "subject": { ... },
  "color": { ... },
  "lighting": { ... },
  "camera": { ... },
  "format_texture": { ... },
  "composition": { ... },
  "setting": { ... },
  "aesthetic": { ... },
  "prompt_fragments": { ... },
  "tags": ["string", ...]
}
```

---

## `source` — 来源信息

| 字段 | 类型 | 取值 / 说明 |
|------|------|-------------|
| `type` | enum | `film` \| `mv` \| `tvc` \| `poster` \| `photo` \| `painting` \| `game` \| `unknown` |
| `title` | string | 作品名（如 `"Lost Me"`） |
| `year` | int \| null | 上映/发布年 |
| `director` | string | 导演 |
| `cinematographer` | string | 摄影指导 |
| `production_designer` | string | 美术指导 |
| `url_or_path` | string | 原图本地路径或外链 |
| `frame_note` | string | 该帧的时间码或镜头描述（如 `"01:23 · 车内独白"`） |

---

## `subject` — 主体

| 字段 | 类型 | 说明 |
|------|------|------|
| `primary` | string | 最抢眼的主体（"年轻男性侧颜半侧光" / "银色轿跑 3/4 仰角" / "极简水杯置于桌面中心"） |
| `secondary` | string[] | 次要主体 |
| `placement` | string | 在画面中的位置（"右三分之一" / "中心对称" / "左下角占 15%"） |
| `action_state` | string | 动作或静止状态 |
| `wardrobe_styling` | string | 服装/造型（如适用） |

---

## `color` — 色彩

| 字段 | 类型 | 取值 / 说明 |
|------|------|-------------|
| `palette_hex` | string[] | 5–8 个 hex，**按面积从大到小**。⚠️ **仅 JSON 存档/预览，禁止写入即梦 prompt** |
| `dominant` | string[] | 主色的命名描述（`"cyan-steel"`, `"desaturated sage"`） |
| `temperature` | enum | `cool` \| `warm` \| `neutral` \| `mixed` |
| `saturation` | enum | `high` \| `medium` \| `low` \| `desaturated` |
| `contrast` | enum | `high` \| `medium` \| `low` |
| `grading_style` | string | 调色风格描述：`"teal-orange"`, `"bleach-bypass"`, `"day-for-night"`, `"cyan shadows + steel highlights"` 等 |
| `estimated` | bool | 是否目测估计（未跑取色脚本时为 `true`） |

---

## `lighting` — 光影

| 字段 | 类型 | 取值 / 说明 |
|------|------|-------------|
| `quality` | enum | `hard` \| `soft` \| `diffused` \| `mixed` |
| `direction` | string[] | 多个：`"side"`, `"three-quarter"`, `"backlight"`, `"top"`, `"bottom"`, `"front"` |
| `sources` | string[] | 具体光源：`"window light"`, `"practical headlights"`, `"neon signage"`, `"studio key"` |
| `key_to_fill_ratio` | enum | `high`（明暗对比强） \| `medium` \| `low`（平光） |
| `mood` | enum | `low-key` \| `high-key` \| `chiaroscuro` \| `naturalistic` \| `neon` \| `mixed` |
| `time_of_day` | enum | `dawn` \| `morning` \| `day` \| `golden-hour` \| `dusk` \| `night` \| `magic-hour` \| `unknown` |
| `interior_exterior` | enum | `interior` \| `exterior` \| `mixed` |

---

## `camera` — 镜头与景深

| 字段 | 类型 | 取值 / 说明 |
|------|------|-------------|
| `aspect_ratio` | string | `"1.78"`, `"1.85"`, `"2.39"`, `"4:3"` 等 |
| `shot_size` | enum | `ECU` \| `CU` \| `MCU` \| `MS` \| `MLS` \| `LS` \| `ELS` |
| `angle` | enum | `eye-level` \| `low` \| `high` \| `dutch` \| `overhead` \| `pov` |
| `lens_feel` | enum | `wide` \| `standard` \| `telephoto` \| `anamorphic` \| `macro` |
| `depth_of_field` | enum | `shallow` \| `medium` \| `deep` |
| `focus_point` | string | 焦点描述：`"主体眼部"`, `"前景车窗水珠"`, `"远景霓虹"` |

---

## `format_texture` — 画幅与质感

| 字段 | 类型 | 取值 / 说明 |
|------|------|-------------|
| `format` | enum | `35mm film` \| `16mm` \| `super-8` \| `digital` \| `VHS` \| `unknown` |
| `grain` | enum | `fine` \| `coarse` \| `none` |
| `halation_bloom` | bool | 是否有高光晕染 |
| `vignette` | enum | `subtle` \| `strong` \| `none` |
| `noise_artifacts` | string | 其他可见质感：`"光学耀斑"`, `"扫描线"`, `"灰尘划痕"` |

---

## `composition` — 构图

| 字段 | 类型 | 说明 |
|------|------|------|
| `framing_rule` | string | `"rule-of-thirds"`, `"center"`, `"symmetry"`, `"negative-space"`, `"leading-lines"`, `"frame-within-frame"` |
| `layers` | string | `"foreground+midground+background"` \| `"flat"` \| `"midground only"` |
| `leading_elements` | string | 引导线/视觉引导：`"车窗框边引导视线至侧颜"`, `"路面延伸到消失点"` |
| `negative_space` | string | 留白方位与比例：`"右侧 40% 干净空间"` |

---

## `setting` — 场景

| 字段 | 类型 | 说明 |
|------|------|------|
| `location_type` | string | `"interior car"`, `"empty street"`, `"forest"`, `"studio"` |
| `set_dressing` | string | 关键置景物件 |
| `era` | string | 年代感：`"1970s"`, `"contemporary"`, `"near-future"` |
| `weather` | string | `"overcast"`, `"rain"`, `"clear"`, `"haze"` |

---

## `aesthetic` — 美学

| 字段 | 类型 | 说明 |
|------|------|------|
| `reference_styles` | string[] | 风格锚点：导演 / 年代 / 流派，如 `["Salomon Ligthelm", "70s New Hollywood", "Kodachrome"]` |
| `mood_keywords` | string[] | 情绪：`["melancholy", "introspective", "isolated"]` |
| `genre_tags` | string[] | 类型：`["music video", "performance", "concept"]` |

---

## `prompt_fragments` — 提示词片段（核心复用价值）

### `dreamina_style_segment` — 即梦风格段

- 80–140 字中文
- **不含主体**，纯风格描述
- 顺序：光影 → 色彩 → 镜头/景深 → 质感/胶片 → 画风兜底
- 使用方式：`"<用户的主体描述>，<dreamina_style_segment>"`

### `chinese_six_layer` — 通用六层结构

```json
{
  "画质锚定": "电影级摄影，35mm 胶片质感，8K 超清",
  "主体描述": "[在此填入主体]",
  "环境空间": "车内特写，前景方向盘、背景车窗外虚化的街景",
  "光影": "暮光时分窗光从右侧 45° 倾入，柔光勾勒侧颜，左侧暗部自然过渡",
  "构图镜头": "中近景，主体置于画面右三分之一，1.78 球面镜头，浅景深聚焦面部",
  "画风锚定": "真人电影剧照质感，冷蓝去饱和调色，胶片颗粒，电影级调色"
}
```

**主体描述固定写 `[在此填入主体]`** 作为占位符，复用时替换。

### `dreamina_full` — 全量锁定段（高保真）

- **250–450 字**中文，**不含主体**
- **必须包含**（从 JSON 其它字段展开，不可省略）：
  - `color.dominant` + `grading_style` + temperature/saturation/contrast（**禁止** `palette_hex`）
  - `composition` 全部字段（framing_rule, leading_elements, negative_space…）
  - `lighting` 全部字段（direction, sources, mood, key_to_fill_ratio…）
  - `aesthetic.reference_styles`（至少前 3 个）+ `mood_keywords`
  - `setting.location_type` + `set_dressing`
  - `camera` + `format_texture`
- 使用：`python3 scripts/build_prompt.py card.json --subject "..." --mode full`
- 若手写 `dreamina_full`，`build_prompt.py --mode full` 会优先使用手写版本

### `video_style_line` — 视频风格行

一行用于视频提示词起手的 `风格：` 声明。

要求：
- 末尾必须包含 `/ 无背景音乐`
- 元素以 ` / ` 分隔
- 4–6 段
- 示例：

```
风格：35mm 胶片电影感 / 冷蓝去饱和色调 / 暮光自然侧光 / 安静克制 / 1.78 球面 / 无背景音乐
```

---

## `user_simple` — 傻瓜用户入口（必填）

让用户**永远不用打开 JSON**。Agent 读此块即可对话。

| 字段 | 说明 |
|------|------|
| `display_name` | 短风格名，2–8 字，如 `亲密分食`、`冷青档案` |
| `one_line` | 一句话人话描述风格，给用户确认「是不是这个味」 |
| `keep_style_phrase` | 魔法句，如 `保持「亲密分食」的视觉风格` |
| `default_ratio` | 即梦默认画幅 `16:9` / `21:9` / `9:16` |

---

## `tags` — 检索标签

3–8 个，混合两类：

- **内容标签**：`car-interior`, `night-driving`, `necklace`, `windshield`
- **调性标签**：`melancholy`, `cool-blue`, `lo-fi`, `chiaroscuro`

用于 `INDEX.md` 的快速浏览。

---

## 索引文件模板（`./style-cards/INDEX.md`）

不存在则创建：

```markdown
# Style Cards Index

| ID | Name | Source | Dominant Color | Time | Tags |
|----|------|--------|----------------|------|------|
```

之后每张卡追加一行。

---

## 完整最小骨架（复制开始）

参见 [`examples/template.json`](examples/template.json)。
