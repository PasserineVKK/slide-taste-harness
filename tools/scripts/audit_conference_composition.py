#!/usr/bin/env python3
"""Check editable slide content against the conference presentation guardrails."""

import argparse
import json
import re
from pathlib import Path

from deck_cohesion_metrics import hex_to_rgb, wcag_contrast_ratio


ROLE_MIN_PT = {
    "title": 32,
    "section": 24,
    "body": 18,
    "caption": 12,
    "source": 12,
    "axis_label": 12,
    "kpi_value": 28,
}
LARGE_ROLES = {"title", "section", "kpi_value"}
WORD_LIMIT = 36


def visible_text(element):
    content = element.get("content", "")
    kind = element.get("type")
    if kind == "text":
        return " ".join(map(str, content)) if isinstance(content, list) else str(content)
    if kind == "kpi_card" and isinstance(content, dict):
        return " ".join(str(content.get(key, "")) for key in ("value", "label", "delta"))
    if kind == "table" and isinstance(content, dict):
        cells = content.get("headers", []) + [cell for row in content.get("rows", []) for cell in row]
        return " ".join(map(str, cells))
    return ""


def audit(style_dna, composition):
    mode = style_dna.get("ux_mode")
    result = {"ux_mode": mode, "slides": [], "critical_violations": []}
    if mode != "conference_pitch":
        result["skipped"] = "Conference checks apply only to ux_mode=conference_pitch."
        return result

    typography = style_dna["typography"]
    colors = style_dna["colors"]
    margin_x = max(5.0, float(style_dna["layout_grammar"].get("margin_x_pct", 5)))
    margin_y = max(6.0, float(style_dna["layout_grammar"].get("margin_y_pct", 6)))
    chrome = composition.get("deck_chrome", {})
    chrome_enabled = chrome.get("enabled", True) if chrome else False
    chrome_excluded = set(chrome.get("exclude_roles", ["cover", "section_divider", "closing"]))

    for slide in composition["slides"]:
        sid = slide["slide_id"]
        errors = []
        elements = slide.get("elements", [])
        text = " ".join(visible_text(el) for el in elements)
        if chrome_enabled and slide.get("slide_role", "content") not in chrome_excluded:
            chrome_text = " ".join(filter(None, (
                slide.get("section_name") or chrome.get("header_text", ""),
                chrome.get("footer_text", ""),
                "01 / 01" if chrome.get("show_slide_number", True) else "",
            )))
            text += " " + chrome_text
            chrome_size = float(chrome.get("font_size_pt", 12))
            if chrome_size < 12:
                errors.append(f"{sid}/deck_chrome: {chrome_size:g}pt < 12pt.")
            chrome_color = colors.get("text_muted", colors["text_primary"])
            bg = slide.get("background_hex", colors["background"])
            contrast = wcag_contrast_ratio(hex_to_rgb(chrome_color), hex_to_rgb(bg))
            if contrast < 4.5:
                errors.append(f"{sid}/deck_chrome: contrast {contrast:.2f}:1 < 4.5:1.")
        word_count = len(re.findall(r"\S+", text))
        if word_count > WORD_LIMIT:
            errors.append(f"{sid}: {word_count} visible words exceed {WORD_LIMIT}.")

        for el in elements:
            eid = el["id"]
            kind = el["type"]
            st = el.get("style", {})
            x, y, w, h = (float(el[key]) for key in ("x_pct", "y_pct", "w_pct", "h_pct"))
            if w <= 0 or h <= 0 or x + w > 100 or y + h > 100:
                errors.append(f"{sid}/{eid}: element exceeds canvas or has zero size.")
            if kind in ("text", "kpi_card", "table", "chart"):
                if x < margin_x or y < margin_y or x + w > 100 - margin_x or y + h > 100 - margin_y:
                    errors.append(f"{sid}/{eid}: content enters the {margin_x:g}% x {margin_y:g}% safe margin.")

            if kind == "text":
                role = st.get("text_role")
                if role not in ROLE_MIN_PT:
                    errors.append(f"{sid}/{eid}: text_role is required for conference slides.")
                    continue
                size = st.get("font_size_pt")
                if size is None:
                    errors.append(f"{sid}/{eid}: explicit font_size_pt is required.")
                    continue
                size = float(size)
                if size < ROLE_MIN_PT[role]:
                    errors.append(f"{sid}/{eid}: {role} {size:g}pt < {ROLE_MIN_PT[role]}pt.")
                foreground = st.get("color_hex", colors["text_primary"])
                background = st.get("background_hex", slide.get("background_hex", colors["background"]))
                contrast = wcag_contrast_ratio(hex_to_rgb(foreground), hex_to_rgb(background))
                required = 3.0 if role in LARGE_ROLES else 4.5
                if contrast < required:
                    errors.append(f"{sid}/{eid}: contrast {contrast:.2f}:1 < {required:.1f}:1.")
            elif kind == "kpi_card":
                value_size = float(st.get("value_pt", typography.get("kpi_number_pt", 0)))
                if value_size < ROLE_MIN_PT["kpi_value"]:
                    errors.append(f"{sid}/{eid}: KPI value {value_size:g}pt < 28pt.")
                if float(typography["body_pt"]) < 18:
                    errors.append(f"{sid}/{eid}: KPI label uses body font < 18pt.")
            elif kind == "table" and float(typography["body_pt"]) < 18:
                errors.append(f"{sid}/{eid}: table uses body font < 18pt.")

        result["slides"].append({"slide_id": sid, "word_count": word_count, "critical_violations": errors})
        result["critical_violations"].extend(errors)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--style-dna", required=True)
    parser.add_argument("--composition", required=True)
    parser.add_argument("--out")
    args = parser.parse_args()
    style = json.loads(Path(args.style_dna).read_text(encoding="utf-8"))
    composition = json.loads(Path(args.composition).read_text(encoding="utf-8"))
    result = audit(style, composition)
    output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        target = Path(args.out)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(output, encoding="utf-8")
    print(output, end="")
    raise SystemExit(1 if result["critical_violations"] else 0)


if __name__ == "__main__":
    main()
