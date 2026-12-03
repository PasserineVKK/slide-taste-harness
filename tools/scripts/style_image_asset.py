#!/usr/bin/env python3
"""Crop, round corners, and apply color/scrim treatment to images according to style_dna.json."""

import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageOps


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def smart_center_crop(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_w, src_h = img.size
    target_ratio = target_w / float(target_h)
    src_ratio = src_w / float(src_h)

    if src_ratio > target_ratio:
        new_w = int(round(src_h * target_ratio))
        left = (src_w - new_w) // 2
        box = (left, 0, left + new_w, src_h)
    else:
        new_h = int(round(src_w / target_ratio))
        # Slight upper bias (40%) to preserve heads/subjects
        top = int((src_h - new_h) * 0.4)
        box = (0, top, src_w, top + new_h)

    return img.crop(box).resize((target_w, target_h), Image.Resampling.LANCZOS)


def apply_rounded_mask(img: Image.Image, radius_px: int) -> Image.Image:
    if radius_px <= 0:
        return img.convert("RGBA")
    img = img.convert("RGBA")
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), img.size], radius=radius_px, fill=255)
    img.putalpha(mask)
    return img


def style_image(image_path: str, style_dna: dict, width: int, height: int, out_path: str):
    img_dir = style_dna.get("image_direction", {})
    colors = style_dna.get("colors", {})

    img = Image.open(image_path).convert("RGB")
    img = smart_center_crop(img, width, height)

    flt = img_dir.get("filter", "natural")
    opacity = float(img_dir.get("overlay_opacity", 0.35))

    if flt == "monochrome":
        img = ImageOps.grayscale(img).convert("RGB")
    elif flt == "desaturated":
        img = ImageEnhance.Color(img).enhance(0.45)
    elif flt == "dark_scrim":
        overlay = Image.new("RGB", img.size, (12, 16, 24))
        img = Image.blend(img, overlay, opacity)
    elif flt == "brand_tint":
        tint_rgb = hex_to_rgb(colors.get("accent", "#2563EB"))
        overlay = Image.new("RGB", img.size, tint_rgb)
        img = Image.blend(img, overlay, min(0.45, opacity))

    radius = int(img_dir.get("border_radius_px", 0))
    if img_dir.get("style") in ("full_bleed", "framed_sharp"):
        radius = 0
    out_img = apply_rounded_mask(img, radius)

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    out_img.save(out_path, format="PNG")
    print(json.dumps({"status": "ok", "output": str(out_path), "size": [width, height], "filter": flt, "radius": radius}))


def main():
    parser = argparse.ArgumentParser(description="Style image asset using style_dna.json.")
    parser.add_argument("--image", required=True)
    parser.add_argument("--style-dna", required=True)
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--height", type=int, default=640)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    style_dna = json.loads(Path(args.style_dna).read_text(encoding="utf-8"))
    style_image(args.image, style_dna, args.width, args.height, args.out)


if __name__ == "__main__":
    main()
