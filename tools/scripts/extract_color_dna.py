#!/usr/bin/env python3
"""Extract quantitative Color DNA (HEX palette, coverage %, and semantic roles) from a reference slide image."""

import argparse
import json
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans


def rgb_to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def relative_luminance(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    def f(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast_ratio(rgb1, rgb2):
    l1, l2 = relative_luminance(rgb1), relative_luminance(rgb2)
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def rgb_saturation(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    _, s, _ = colorsys.rgb_to_hsv(r, g, b)
    return s


def extract_color_dna(image_path: str, n_clusters: int = 6):
    img = Image.open(image_path).convert("RGB")
    img.thumbnail((320, 180))
    pixels = np.array(img).reshape(-1, 3).astype(np.float32)

    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = km.fit_predict(pixels)
    counts = np.bincount(labels)
    total = float(len(labels))

    clusters = []
    for idx, center in enumerate(km.cluster_centers_):
        rgb = [int(round(c)) for c in center]
        clusters.append({
            "hex": rgb_to_hex(rgb),
            "rgb": rgb,
            "coverage_pct": round((counts[idx] / total) * 100.0, 2),
            "luminance": round(relative_luminance(rgb), 4),
            "saturation": round(rgb_saturation(rgb), 4),
        })

    clusters.sort(key=lambda x: x["coverage_pct"], reverse=True)

    bg = clusters[0]
    others = clusters[1:]

    # Accent: highest saturation among non-background colors with noticeable presence
    accent_candidates = sorted(others, key=lambda c: (c["saturation"], -abs(c["coverage_pct"] - 8.0)), reverse=True)
    accent = accent_candidates[0] if accent_candidates else bg

    # Text primary: highest contrast against background
    text_candidates = sorted(others, key=lambda c: contrast_ratio(c["rgb"], bg["rgb"]), reverse=True)
    text_primary = text_candidates[0] if text_candidates else {"hex": "#111111" if bg["luminance"] > 0.5 else "#F8F9FA", "rgb": [17, 17, 17]}

    # Surface: closest luminance to background (other than bg)
    surface_candidates = sorted(others, key=lambda c: abs(c["luminance"] - bg["luminance"]))
    surface = surface_candidates[0] if surface_candidates else bg

    # Text muted: medium contrast against background
    muted_candidates = [c for c in others if c["hex"] not in (text_primary["hex"], accent["hex"])]
    text_muted = muted_candidates[0] if muted_candidates else text_primary

    return {
        "image": str(image_path),
        "is_dark_theme": bg["luminance"] < 0.35,
        "suggested_roles": {
            "background": bg["hex"],
            "surface": surface["hex"],
            "text_primary": text_primary["hex"],
            "text_muted": text_muted["hex"],
            "accent": accent["hex"],
            "bg_text_contrast": contrast_ratio(bg["rgb"], text_primary["rgb"]),
        },
        "palette_clusters": clusters,
    }


def main():
    parser = argparse.ArgumentParser(description="Extract Color DNA from slide image.")
    parser.add_argument("--image", required=True, help="Path to reference slide image")
    parser.add_argument("--clusters", type=int, default=6, help="Number of K-Means clusters")
    parser.add_argument("--out", help="Optional JSON output file path")
    args = parser.parse_args()

    result = extract_color_dna(args.image, args.clusters)
    output_str = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(output_str + "\n", encoding="utf-8")
    print(output_str)


if __name__ == "__main__":
    main()
