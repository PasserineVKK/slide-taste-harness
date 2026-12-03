#!/usr/bin/env python3
"""Build a precision 16:9 PPTX from slide_composition.json + style_dna.json for Mode A (PPTX -> Canva MCP)."""

import argparse
import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from audit_conference_composition import audit


ALIGN_MAP = {
    "left": PP_ALIGN.LEFT,
    "center": PP_ALIGN.CENTER,
    "right": PP_ALIGN.RIGHT,
}


def hex_rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def pct_to_in(pct: float, total_in: float):
    return Inches((pct / 100.0) * total_in)


def _add_chrome_textbox(
    slide,
    text: str,
    x_pct: float,
    y_pct: float,
    w_pct: float,
    h_pct: float,
    w_in: float,
    h_in: float,
    font_name: str,
    font_size_pt: float,
    color_hex: str,
    align=PP_ALIGN.LEFT,
):
    tb = slide.shapes.add_textbox(
        pct_to_in(x_pct, w_in),
        pct_to_in(y_pct, h_in),
        pct_to_in(w_pct, w_in),
        pct_to_in(h_pct, h_in),
    )
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.name = font_name
    p.font.size = Pt(font_size_pt)
    p.font.color.rgb = hex_rgb(color_hex)


def apply_deck_chrome(
    slide,
    slide_spec: dict,
    chrome: dict | None,
    idx: int,
    total: int,
    style_dna: dict,
    w_in: float,
    h_in: float,
):
    """Stamp consistent master Header, Footer, and Slide Number across slides according to deck_chrome."""
    if not chrome or not chrome.get("enabled", True):
        return

    slide_role = slide_spec.get("slide_role", "content")
    exclude_roles = set(chrome.get("exclude_roles", ["cover", "section_divider", "closing"]))
    if slide_role in exclude_roles:
        return

    colors = style_dna["colors"]
    typo = style_dna["typography"]
    margin_x_pct = float(style_dna.get("layout_grammar", {}).get("margin_x_pct", 5.0))
    y_header_pct = float(chrome.get("y_header_pct", 3.0))
    y_footer_pct = float(chrome.get("y_footer_pct", 94.0))
    font_size_pt = float(chrome.get("font_size_pt", 12 if style_dna.get("ux_mode") == "conference_pitch" else 9.5))
    font_name = typo.get("body_font", "Arial")
    color_hex = colors.get("text_muted", colors["text_primary"])

    header_text = slide_spec.get("section_name") or chrome.get("header_text") or ""
    if header_text:
        _add_chrome_textbox(
            slide,
            str(header_text),
            x_pct=margin_x_pct,
            y_pct=y_header_pct,
            w_pct=max(20.0, 100.0 - 2.0 * margin_x_pct),
            h_pct=3.0,
            w_in=w_in,
            h_in=h_in,
            font_name=font_name,
            font_size_pt=font_size_pt,
            color_hex=color_hex,
            align=PP_ALIGN.LEFT,
        )

    footer_text = chrome.get("footer_text") or ""
    if footer_text:
        _add_chrome_textbox(
            slide,
            str(footer_text),
            x_pct=margin_x_pct,
            y_pct=y_footer_pct,
            w_pct=max(20.0, 100.0 - 2.0 * margin_x_pct - 12.0),
            h_pct=3.0,
            w_in=w_in,
            h_in=h_in,
            font_name=font_name,
            font_size_pt=font_size_pt,
            color_hex=color_hex,
            align=PP_ALIGN.LEFT,
        )

    if chrome.get("show_slide_number", True):
        fmt = str(chrome.get("slide_number_format", "{current:02d} / {total:02d}"))
        try:
            page_str = fmt.format(current=idx, total=total)
        except Exception:
            page_str = f"{idx:02d} / {total:02d}"
        _add_chrome_textbox(
            slide,
            page_str,
            x_pct=max(0.0, 100.0 - margin_x_pct - 10.0),
            y_pct=y_footer_pct,
            w_pct=10.0,
            h_pct=3.0,
            w_in=w_in,
            h_in=h_in,
            font_name=font_name,
            font_size_pt=font_size_pt,
            color_hex=color_hex,
            align=PP_ALIGN.RIGHT,
        )


def build_pptx(style_dna: dict, composition: dict, out_path: str):
    conference_audit = audit(style_dna, composition)
    if conference_audit["critical_violations"]:
        raise ValueError("Conference slide audit failed:\n" + "\n".join(conference_audit["critical_violations"]))
    prs = Presentation()
    canvas = composition.get("canvas", {"width_in": 13.333, "height_in": 7.5})
    w_in = float(canvas.get("width_in", 13.333))
    h_in = float(canvas.get("height_in", 7.5))
    prs.slide_width = Inches(w_in)
    prs.slide_height = Inches(h_in)

    blank_layout = prs.slide_layouts[6]
    colors = style_dna["colors"]
    typo = style_dna["typography"]
    chrome = composition.get("deck_chrome")
    slides_list = composition["slides"]
    total_slides = len(slides_list)

    for slide_idx, slide_spec in enumerate(slides_list, start=1):
        slide = prs.slides.add_slide(blank_layout)
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = hex_rgb(slide_spec.get("background_hex", colors["background"]))

        elements = sorted(slide_spec.get("elements", []), key=lambda e: e.get("z_index", 1))
        for el in elements:
            x = pct_to_in(el["x_pct"], w_in)
            y = pct_to_in(el["y_pct"], h_in)
            w = pct_to_in(el["w_pct"], w_in)
            h = pct_to_in(el["h_pct"], h_in)
            st = el.get("style", {})
            etype = el["type"]

            if etype == "shape":
                shape_kind = MSO_SHAPE.ROUNDED_RECTANGLE if st.get("border_radius_px", 0) > 0 else MSO_SHAPE.RECTANGLE
                shp = slide.shapes.add_shape(shape_kind, x, y, w, h)
                shp.fill.solid()
                shp.fill.fore_color.rgb = hex_rgb(st.get("fill_hex", colors["surface"]))
                if st.get("stroke_hex"):
                    shp.line.color.rgb = hex_rgb(st["stroke_hex"])
                    shp.line.width = Pt(st.get("stroke_pt", 1.0))
                else:
                    shp.line.fill.background()

            elif etype == "line":
                shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, max(Inches(0.015), h))
                shp.fill.solid()
                shp.fill.fore_color.rgb = hex_rgb(st.get("color_hex", colors.get("divider", "#CBD5E1")))
                shp.line.fill.background()

            elif etype == "text":
                tb = slide.shapes.add_textbox(x, y, w, h)
                tf = tb.text_frame
                tf.word_wrap = True
                tf.margin_left = Inches(0.04)
                tf.margin_right = Inches(0.04)
                tf.margin_top = Inches(0.02)
                tf.margin_bottom = Inches(0.02)

                content = el.get("content", "")
                paragraphs = content if isinstance(content, list) else str(content).split("\n")
                for idx, p_text in enumerate(paragraphs):
                    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                    p.text = str(p_text)
                    p.alignment = ALIGN_MAP.get(st.get("align", typo.get("alignment_bias", "left")), PP_ALIGN.LEFT)
                    p.font.name = st.get("font", typo["body_font"])
                    p.font.size = Pt(float(st.get("font_size_pt", typo["body_pt"])))
                    p.font.bold = bool(st.get("bold", False))
                    p.font.color.rgb = hex_rgb(st.get("color_hex", colors["text_primary"]))
                    if st.get("space_after_pt"):
                        p.space_after = Pt(float(st["space_after_pt"]))

            elif etype == "kpi_card":
                data = el.get("content", {})
                if st.get("fill_hex"):
                    bg_shp = slide.shapes.add_shape(
                        MSO_SHAPE.ROUNDED_RECTANGLE if st.get("border_radius_px", 0) > 0 else MSO_SHAPE.RECTANGLE,
                        x, y, w, h
                    )
                    bg_shp.fill.solid()
                    bg_shp.fill.fore_color.rgb = hex_rgb(st["fill_hex"])
                    bg_shp.line.fill.background()

                tb = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.12), w - Inches(0.3), h - Inches(0.24))
                tf = tb.text_frame
                tf.word_wrap = True
                p1 = tf.paragraphs[0]
                p1.text = str(data.get("value", ""))
                p1.font.name = typo["heading_font"]
                p1.font.size = Pt(float(st.get("value_pt", typo.get("kpi_number_pt", 36))))
                p1.font.bold = True
                p1.font.color.rgb = hex_rgb(st.get("value_color_hex", colors["accent"]))

                p2 = tf.add_paragraph()
                p2.text = str(data.get("label", ""))
                p2.font.name = typo["body_font"]
                p2.font.size = Pt(float(typo.get("body_pt", 13)))
                p2.font.color.rgb = hex_rgb(colors["text_primary"])

                if data.get("delta"):
                    p3 = tf.add_paragraph()
                    p3.text = str(data["delta"])
                    p3.font.name = typo["body_font"]
                    p3.font.size = Pt(float(typo.get("caption_pt", 11)))
                    p3.font.color.rgb = hex_rgb(colors["text_muted"])

            elif etype in ("image", "chart"):
                img_path = el.get("content", {}).get("path") if isinstance(el.get("content"), dict) else str(el.get("content", ""))
                if img_path and Path(img_path).exists():
                    slide.shapes.add_picture(img_path, x, y, width=w, height=h)

            elif etype == "table":
                tdata = el.get("content", {})
                headers = tdata.get("headers", [])
                rows = tdata.get("rows", [])
                hi_row = tdata.get("highlight_row")
                hi_col = tdata.get("highlight_col")
                n_rows = 1 + len(rows)
                n_cols = len(headers)
                if n_cols > 0 and n_rows > 0:
                    tbl_shape = slide.shapes.add_table(n_rows, n_cols, x, y, w, h)
                    tbl = tbl_shape.table
                    for c_idx, h_text in enumerate(headers):
                        cell = tbl.cell(0, c_idx)
                        cell.text = str(h_text)
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = hex_rgb(colors["surface"])
                        p = cell.text_frame.paragraphs[0]
                        p.font.name = typo["heading_font"]
                        p.font.size = Pt(float(typo["body_pt"]))
                        p.font.bold = True
                        p.font.color.rgb = hex_rgb(colors["accent"] if c_idx == hi_col else colors["text_primary"])

                    for r_idx, r_vals in enumerate(rows):
                        for c_idx, val in enumerate(r_vals):
                            cell = tbl.cell(r_idx + 1, c_idx)
                            cell.text = str(val)
                            is_hi = (r_idx == hi_row) or (c_idx == hi_col)
                            cell.fill.solid()
                            cell.fill.fore_color.rgb = hex_rgb(colors["surface"] if is_hi else colors["background"])
                            p = cell.text_frame.paragraphs[0]
                            p.font.name = typo["body_font"]
                            p.font.size = Pt(float(typo["body_pt"]))
                            p.font.bold = is_hi
                            p.font.color.rgb = hex_rgb(colors["accent"] if is_hi else colors["text_primary"])

        apply_deck_chrome(slide, slide_spec, chrome, slide_idx, total_slides, style_dna, w_in, h_in)

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    prs.save(out_path)
    print(json.dumps({"status": "ok", "pptx": str(out_path), "slide_count": len(composition["slides"])}))


def main():
    parser = argparse.ArgumentParser(description="Build PPTX from slide_composition.json and style_dna.json.")
    parser.add_argument("--style-dna", required=True)
    parser.add_argument("--composition", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    style_dna = json.loads(Path(args.style_dna).read_text(encoding="utf-8"))
    composition = json.loads(Path(args.composition).read_text(encoding="utf-8"))
    build_pptx(style_dna, composition, args.out)


if __name__ == "__main__":
    main()
