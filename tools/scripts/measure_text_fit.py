#!/usr/bin/env python3
"""Measure whether text fits cleanly inside a normalized slide bounding box (16:9 canvas)."""

import argparse
import json
import math
from PIL import ImageFont


# Reference 16:9 canvas: 13.333 in x 7.5 in -> at 96 DPI: 1280 x 720 px
CANVAS_W_PX = 1280.0
CANVAS_H_PX = 720.0


def load_font(font_path: str | None, font_size_pt: float):
    px_size = max(8, int(round(font_size_pt * (96.0 / 72.0))))
    if font_path:
        try:
            return ImageFont.truetype(font_path, px_size)
        except Exception:
            pass
    for fallback in [
        "DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "arial.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]:
        try:
            return ImageFont.truetype(fallback, px_size)
        except Exception:
            continue
    return ImageFont.load_default()


def wrap_lines(text: str, font, max_width_px: float):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for w in words[1:]:
            candidate = current + " " + w
            bbox = font.getbbox(candidate)
            width = bbox[2] - bbox[0]
            if width <= max_width_px:
                current = candidate
            else:
                lines.append(current)
                current = w
        lines.append(current)
    return lines


def measure_text_fit(
    text: str,
    font_size_pt: float,
    box_width_pct: float,
    box_height_pct: float,
    line_height_mult: float = 1.25,
    font_path: str | None = None,
):
    font = load_font(font_path, font_size_pt)
    max_w_px = CANVAS_W_PX * (box_width_pct / 100.0) * 0.96
    max_h_px = CANVAS_H_PX * (box_height_pct / 100.0)

    lines = wrap_lines(text, font, max_w_px)
    px_per_line = (font_size_pt * (96.0 / 72.0)) * line_height_mult
    total_h_px = len(lines) * px_per_line
    max_lines = max(1, int(math.floor(max_h_px / px_per_line)))

    fits = total_h_px <= max_h_px
    overflow_ratio = round(max(0.0, (total_h_px - max_h_px) / max(1.0, max_h_px)), 3)
    overflow_chars = 0
    if len(lines) > max_lines:
        overflow_chars = sum(len(l) for l in lines[max_lines:])

    recommendation = "ok"
    if not fits:
        if overflow_ratio > 0.15:
            recommendation = "distill_copy_required"
        else:
            recommendation = "minor_trim_or_expand_box"

    return {
        "fits": fits,
        "actual_lines": len(lines),
        "max_lines": max_lines,
        "overflow_ratio": overflow_ratio,
        "overflow_chars": overflow_chars,
        "recommendation": recommendation,
        "wrapped_preview": lines,
    }


def main():
    parser = argparse.ArgumentParser(description="Measure text fit on a 16:9 slide.")
    parser.add_argument("--text", required=True)
    parser.add_argument("--font-size", type=float, required=True)
    parser.add_argument("--box-width-pct", type=float, required=True)
    parser.add_argument("--box-height-pct", type=float, required=True)
    parser.add_argument("--line-height", type=float, default=1.25)
    parser.add_argument("--font-path", default=None)
    args = parser.parse_args()

    res = measure_text_fit(
        text=args.text,
        font_size_pt=args.font_size,
        box_width_pct=args.box_width_pct,
        box_height_pct=args.box_height_pct,
        line_height_mult=args.line_height,
        font_path=args.font_path,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
