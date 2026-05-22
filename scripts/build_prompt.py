#!/usr/bin/env python3
"""
Build a dreamina prompt from a style-card JSON.

Usage:
    python3 build_prompt.py <card.json> --subject "你的主体描述" [--mode full|six-layer|short]

Modes:
    short      — subject + dreamina_style_segment only (~15 fields)
    six-layer  — subject + chinese_six_layer merged (~25 fields)
    full       — subject + all lockable style fields (color names, grading,
                 composition, lighting, setting, aesthetic, format) (~40+ fields)

Output:
    Plain text prompt on stdout. Optional --json for metadata.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _join(parts: list[str], sep: str = "，") -> str:
    return sep.join(p for p in parts if p and p.strip())


def _color_palette_prompt(color: dict) -> str:
    """Color lock for 即梦 — use named colors only. Hex is JSON-only (即梦 rejects #RRGGBB)."""
    parts: list[str] = []
    dominant = color.get("dominant") or []
    if dominant:
        parts.append(f"主色调 {'、'.join(dominant[:4])}")
    if color.get("temperature"):
        parts.append(f"色温{color['temperature']}")
    if color.get("saturation"):
        parts.append(f"饱和度{color['saturation']}")
    if color.get("contrast"):
        parts.append(f"对比度{color['contrast']}")
    if color.get("grading_style"):
        parts.append(color["grading_style"])
    return _join(parts)


def _sanitize_for_dreamina(text: str) -> str:
    """Strip hex codes — 即梦 prompt must not contain #RRGGBB."""
    import re

    text = re.sub(r"#[0-9A-Fa-f]{3,8}\b", "", text)
    text = re.sub(r"调色板严格参照\s*", "", text)
    text = re.sub(r"调色板\s*", "", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.replace("，，", "，").strip(" ，")


def build_short(card: dict, subject: str) -> str:
    style = card.get("prompt_fragments", {}).get("dreamina_style_segment", "")
    return _sanitize_for_dreamina(_join([subject, style]))


def build_six_layer(card: dict, subject: str) -> str:
    layers = card.get("prompt_fragments", {}).get("chinese_six_layer", {})
    if not layers:
        return build_short(card, subject)
    return _sanitize_for_dreamina(
        _join(
            [
                layers.get("画质锚定", ""),
                subject,
                layers.get("环境空间", ""),
                layers.get("光影", ""),
                layers.get("构图镜头", ""),
                layers.get("画风锚定", ""),
            ]
        )
    )


def build_full(card: dict, subject: str) -> str:
    """Lock color, composition, director tone — maximum field coverage."""
    pf = card.get("prompt_fragments", {})
    if pf.get("dreamina_full"):
        return _sanitize_for_dreamina(_join([subject, pf["dreamina_full"]]))

    color = card.get("color", {})
    lighting = card.get("lighting", {})
    camera = card.get("camera", {})
    fmt = card.get("format_texture", {})
    comp = card.get("composition", {})
    setting = card.get("setting", {})
    aesthetic = card.get("aesthetic", {})
    layers = pf.get("chinese_six_layer", {})

    refs = aesthetic.get("reference_styles") or []
    moods = aesthetic.get("mood_keywords") or []
    genres = aesthetic.get("genre_tags") or []

    direction = lighting.get("direction") or []
    sources = lighting.get("sources") or []

    blocks: list[str] = []

    # 1. 画质 + 导演气质锚定（前置权重）
    quality = layers.get("画质锚定") or _join(
        [
            "真人电影剧照质感",
            f"{fmt.get('format', '35mm film')}拍摄",
            "8K超清分辨率",
        ]
    )
    if refs:
        quality += f"，导演气质参照 {' / '.join(refs[:3])}"
    if moods:
        quality += f"，情绪基调 {'、'.join(moods[:5])}"
    if genres:
        quality += f"，类型 {'、'.join(genres[:3])}"
    blocks.append(quality)

    # 2. 主体
    blocks.append(subject)

    # 3. 环境 + 置景
    env = layers.get("环境空间") or ""
    if setting.get("location_type"):
        env = _join([env, f"场景类型 {setting['location_type']}"])
    if setting.get("set_dressing"):
        env = _join([env, f"置景细节 {setting['set_dressing']}"])
    if setting.get("era"):
        env = _join([env, f"年代感 {setting['era']}"])
    blocks.append(env)

    # 4. 光影（全字段）
    light_parts = [
        layers.get("光影", ""),
        f"光质 {lighting.get('quality', '')}" if lighting.get("quality") else "",
        f"主光方向 { '、'.join(direction) }" if direction else "",
        f"光源 { '、'.join(sources) }" if sources else "",
        f"明暗比 {lighting.get('key_to_fill_ratio', '')}" if lighting.get("key_to_fill_ratio") else "",
        f"整体明暗情绪 {lighting.get('mood', '')}" if lighting.get("mood") else "",
        f"时段 {lighting.get('time_of_day', '')}" if lighting.get("time_of_day") and lighting.get("time_of_day") != "unknown" else "",
        f"{lighting.get('interior_exterior', '')}景" if lighting.get("interior_exterior") else "",
    ]
    blocks.append(_join(light_parts))

    # 5. 构图（全字段 — 用户强调的「构图锁死」）
    comp_parts = [
        layers.get("构图镜头", ""),
        f"构图法则 {comp.get('framing_rule', '')}" if comp.get("framing_rule") else "",
        f"景深层次 {comp.get('layers', '')}" if comp.get("layers") else "",
        f"视觉引导 {comp.get('leading_elements', '')}" if comp.get("leading_elements") else "",
        f"负空间 {comp.get('negative_space', '')}" if comp.get("negative_space") else "",
        f"景别 {camera.get('shot_size', '')}" if camera.get("shot_size") else "",
        f"视角 {camera.get('angle', '')}" if camera.get("angle") else "",
        f"镜头感 {camera.get('lens_feel', '')}" if camera.get("lens_feel") else "",
        f"景深 {camera.get('depth_of_field', '')}" if camera.get("depth_of_field") else "",
        f"焦点 {camera.get('focus_point', '')}" if camera.get("focus_point") else "",
        f"画幅 {camera.get('aspect_ratio', '')}" if camera.get("aspect_ratio") else "",
    ]
    blocks.append(_join(comp_parts))

    # 6. 调色（全字段 — 用户强调的「调色锁死」）
    color_parts = [
        _color_palette_prompt(color),
        f"色温 {color.get('temperature', '')}" if color.get("temperature") else "",
        f"饱和度 {color.get('saturation', '')}" if color.get("saturation") else "",
        f"对比度 {color.get('contrast', '')}" if color.get("contrast") else "",
        f"调色风格 {color.get('grading_style', '')}" if color.get("grading_style") else "",
    ]
    blocks.append(_join(color_parts))

    # 7. 质感
    tex_parts = [
        f"颗粒 {fmt.get('grain', '')}" if fmt.get("grain") else "",
        "高光区轻微halation" if fmt.get("halation_bloom") else "",
        f"暗角 {fmt.get('vignette', '')}" if fmt.get("vignette") and fmt.get("vignette") != "none" else "",
        fmt.get("noise_artifacts", ""),
    ]
    blocks.append(_join(tex_parts))

    # 8. 画风兜底
    grade = layers.get("画风锚定") or pf.get("dreamina_style_segment", "")
    blocks.append(grade)

    return _sanitize_for_dreamina(_join(blocks))


def build_full_compact(card: dict, subject: str, max_chars: int = 1100) -> str:
    """Full lock in Chinese; drop English field labels; cap length for 即梦."""
    color = card.get("color", {})
    lighting = card.get("lighting", {})
    camera = card.get("camera", {})
    fmt = card.get("format_texture", {})
    comp = card.get("composition", {})
    setting = card.get("setting", {})
    aesthetic = card.get("aesthetic", {})
    layers = card.get("prompt_fragments", {}).get("chinese_six_layer", {})

    refs = "、".join((aesthetic.get("reference_styles") or [])[:3])
    moods = "、".join((aesthetic.get("mood_keywords") or [])[:5])
    direction = "、".join(lighting.get("direction") or [])

    blocks = [
        layers.get("画质锚定", "真人电影剧照质感，35mm胶片，8K超清"),
        f"导演气质参照{refs}，情绪{moods}" if refs else "",
        subject,
        layers.get("环境空间", "") or f"{setting.get('location_type', '')}，{setting.get('set_dressing', '')}",
        _join(
            [
                layers.get("光影", ""),
                f"光质{lighting.get('quality', '')}主光{direction}",
                f"明暗比{lighting.get('key_to_fill_ratio', '')}{lighting.get('mood', '')}调",
            ]
        ),
        _join(
            [
                layers.get("构图镜头", ""),
                f"构图{comp.get('framing_rule', '')}",
                comp.get("leading_elements", ""),
                f"景别{camera.get('shot_size', '')}视角{camera.get('angle', '')}",
                f"景深{camera.get('depth_of_field', '')}画幅{camera.get('aspect_ratio', '')}",
            ]
        ),
        _color_palette_prompt(color),
        _join(
            [
                f"{fmt.get('format', '')}颗粒{fmt.get('grain', '')}",
                "高光halation" if fmt.get("halation_bloom") else "",
                f"暗角{fmt.get('vignette', '')}" if fmt.get("vignette") != "none" else "",
            ]
        ),
        layers.get("画风锚定", ""),
    ]
    # Priority: subject first, then color/composition/lighting locks
    priority_keys = [1, 5, 4, 3, 0, 2, 6, 7]  # blocks[1]=subject
    kept: list[str] = []
    for i in priority_keys:
        if i < len(blocks) and blocks[i]:
            trial = _join(kept + [blocks[i]])
            if len(trial) <= max_chars:
                kept.append(blocks[i])
            elif i == 1:  # always keep subject even if tight
                kept.append(blocks[i])
    prompt = _join(kept)
    if len(prompt) > max_chars:
        prompt = prompt[: max_chars - 1] + "…"
    return _sanitize_for_dreamina(prompt)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build dreamina prompt from style card JSON")
    parser.add_argument("card", type=Path, help="Path to style card JSON")
    parser.add_argument("--subject", "-s", required=True, help="Subject description (your new content)")
    parser.add_argument(
        "--mode",
        "-m",
        choices=["short", "six-layer", "full", "full-compact"],
        default="full-compact",
        help="Prompt mode (default: full-compact, locks style within ~1100 chars)",
    )
    parser.add_argument("--max-chars", type=int, default=1100, help="Max chars for full-compact mode")
    parser.add_argument("--json", action="store_true", help="Output JSON with prompt and char count")
    args = parser.parse_args()

    if not args.card.is_file():
        print(json.dumps({"error": f"not found: {args.card}"}), file=sys.stderr)
        sys.exit(1)

    card = json.loads(args.card.read_text(encoding="utf-8"))

    builders = {
        "short": build_short,
        "six-layer": build_six_layer,
        "full": build_full,
        "full-compact": lambda c, s: build_full_compact(c, s, args.max_chars),
    }
    prompt = builders[args.mode](card, args.subject)

    if args.json:
        print(
            json.dumps(
                {
                    "mode": args.mode,
                    "card_id": card.get("id", ""),
                    "char_count": len(prompt),
                    "prompt": prompt,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(prompt)


if __name__ == "__main__":
    main()
