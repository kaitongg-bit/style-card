#!/usr/bin/env python3
"""
傻瓜模式：用风格卡 + 新主体 → 即梦 prompt（用户无需懂 JSON/六层/hex）

Usage:
    python3 apply_style.py <card.json|style-id> --subject "你的主体" [--type image|video]

Examples:
    python3 apply_style.py challengers-intimate-churro-2024 -s "一位女孩在咖啡馆吃可颂"
    python3 apply_style.py ./style-cards/paper-storm-overhead-investigation.json -s "手表在桌面" -t video
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow importing build_prompt from same directory
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_prompt import build_six_layer, build_short, _sanitize_for_dreamina  # noqa: E402


def resolve_card(path_or_id: str, search_dirs: list[Path]) -> Path:
    p = Path(path_or_id)
    if p.is_file():
        return p
    stem = path_or_id.removesuffix(".json")
    for d in search_dirs:
        candidate = d / f"{stem}.json"
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"style card not found: {path_or_id}")


def build_video_prompt(card: dict, subject: str) -> str:
    pf = card.get("prompt_fragments", {})
    style_line = pf.get("video_style_line", "")
    # Video: 风格行 + 主体 + 六层里的环境与运镜（不含原图主体）
    layers = pf.get("chinese_six_layer", {})
    tail = "，".join(
        x
        for x in [
            subject,
            layers.get("环境空间", ""),
            layers.get("光影", ""),
            layers.get("构图镜头", ""),
            layers.get("画风锚定", ""),
        ]
        if x
    )
    if style_line and not style_line.startswith("风格："):
        style_line = f"风格：{style_line}"
    return _sanitize_for_dreamina(f"{style_line}。{tail}" if style_line else tail)


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply a saved style card to a new subject (傻瓜模式)")
    parser.add_argument("card", help="Path to .json or style id (e.g. challengers-intimate-churro-2024)")
    parser.add_argument("--subject", "-s", required=True, help="新主体描述（唯一需要用户写的部分）")
    parser.add_argument("--type", "-t", choices=["image", "video"], default="image")
    parser.add_argument("--mode", choices=["simple", "rich"], default="simple",
                        help="simple=six-layer (稳定), rich=full-compact")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    search = [
        Path.cwd() / "style-cards",
        Path.home() / ".cursor/skills/style-card/examples",
    ]
    card_path = resolve_card(args.card, search)
    card = json.loads(card_path.read_text(encoding="utf-8"))

    us = card.get("user_simple", {})
    display = us.get("display_name") or card.get("name", card.get("id", ""))
    keep_phrase = us.get("keep_style_phrase", f"保持「{display}」的视觉风格")

    if args.type == "video":
        prompt = build_video_prompt(card, args.subject)
    elif args.mode == "rich":
        from build_prompt import build_full_compact
        prompt = build_full_compact(card, args.subject, 900)
    else:
        prompt = build_six_layer(card, args.subject)

    ratio = us.get("default_ratio", "16:9")
    out = {
        "style_id": card.get("id"),
        "display_name": display,
        "keep_style_phrase": keep_phrase,
        "type": args.type,
        "prompt": prompt,
        "char_count": len(prompt),
        "user_says": f"{args.subject}，{keep_phrase}",
    }

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"【风格】{display}")
        print(f"【你说】{out['user_says']}")
        print(f"【即梦 prompt】\n{prompt}")
        if args.type == "image":
            print(f"\n【命令】dreamina text2image --prompt=\"...\" --ratio={ratio} --resolution_type=2k --model_version=4.6 --poll=180")
        else:
            print(f"\n【命令】dreamina text2video --prompt=\"...\" --duration=5 --ratio={ratio} --model_version=seedance2.0 --poll=300")


if __name__ == "__main__":
    main()
