#!/usr/bin/env python3
"""Quantitative Deck Cohesion Metrics: whitespace ratio, accent color coverage, and safe margin compliance."""

import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], dtype=np.float32)


def compute_metrics(preview_path: str, style_dna: dict):
    img = Image.open(preview_path).convert("RGB")
    arr = np.array(img, dtype=np.float32)
    h, w, _ = arr.shape

    bg_rgb = hex_to_rgb(style_dna["colors"]["background"])
    accent_rgb = hex_to_rgb(style_dna["colors"]["accent"])
    target_ws = float(style_dna["layout_grammar"].get("target_whitespace_ratio", 0.4))
    max_accent_pct = float(style_dna["colors"].get("accent_max_coverage_pct", 15.0))
    margin_x_pct = float(style_dna["layout_grammar"].get("margin_x_pct", 5.0))
    margin_y_pct = float(style_dna["layout_grammar"].get("margin_y_pct", 6.0))

    # Distance from background color
    bg_dist = np.linalg.norm(arr - bg_rgb, axis=2)
    is_bg = bg_dist < 24.0
    whitespace_ratio = float(np.mean(is_bg))

    # Distance from accent color
    accent_dist = np.linalg.norm(arr - accent_rgb, axis=2)
    accent_coverage_pct = float(np.mean(accent_dist < 48.0) * 100.0)

    # Check outer margin band for unintended content overflow (ignore if full_bleed image style)
    mx = max(1, int(w * (margin_x_pct * 0.6 / 100.0)))
    my = max(1, int(h * (margin_y_pct * 0.6 / 100.0)))
    border_mask = np.zeros((h, w), dtype=bool)
    border_mask[:my, :] = True
    border_mask[-my:, :] = True
    border_mask[:, :mx] = True
    border_mask[:, -mx:] = True
    border_non_bg_ratio = float(np.mean(~is_bg[border_mask]))

    warnings = []
    if abs(whitespace_ratio - target_ws) > 0.18:
        warnings.append(f"Whitespace ratio ({whitespace_ratio:.2f}) deviates from target ({target_ws:.2f}).")
    if accent_coverage_pct > max_accent_pct:
        warnings.append(f"Accent color overused ({accent_coverage_pct:.1f}% > {max_accent_pct:.1f}%).")
    if style_dna.get("image_direction", {}).get("style") != "full_bleed" and border_non_bg_ratio > 0.12:
        warnings.append(f"Safe margin violation suspected (outer border non-bg ratio={border_non_bg_ratio:.2f}).")

    return {
        "preview": str(preview_path),
        "whitespace_ratio": round(whitespace_ratio, 3),
        "target_whitespace_ratio": target_ws,
        "accent_coverage_pct": round(accent_coverage_pct, 2),
        "accent_max_coverage_pct": max_accent_pct,
        "border_non_bg_ratio": round(border_non_bg_ratio, 3),
        "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description="Compute quantitative deck cohesion metrics.")
    parser.add_argument("--preview", required=True)
    parser.add_argument("--style-dna", required=True)
    parser.add_argument("--out", help="Optional JSON output path")
    args = parser.parse_args()

    style_dna = json.loads(Path(args.style_dna).read_text(encoding="utf-8"))
    res = compute_metrics(args.preview, style_dna)
    out_str = json.dumps(res, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(out_str + "\n", encoding="utf-8")
    print(out_str)


if __name__ == "__main__":
    main()
