#!/usr/bin/env python3
"""Render taste-aligned charts (bar, horizontal_bar, line, stacked_bar, donut) directly from style_dna.json."""

import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def render_chart(style_dna: dict, spec: dict, out_path: str):
    colors = style_dna["colors"]
    typo = style_dna["typography"]
    data_taste = style_dna.get("data_taste", {})

    accent = colors["accent"]
    muted = colors.get("text_muted", "#94A3B8")
    text_primary = colors["text_primary"]
    divider = colors.get("divider", "#E2E8F0")
    show_grid = data_taste.get("show_gridlines", False)

    plt.rcParams["font.sans-serif"] = [typo.get("body_font", "DejaVu Sans"), "DejaVu Sans", "Arial"]
    plt.rcParams["axes.edgecolor"] = divider
    plt.rcParams["axes.linewidth"] = 0.8

    width_in = spec.get("width_in", 7.2)
    height_in = spec.get("height_in", 4.2)
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=300)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)

    chart_type = spec["chart_type"]
    labels = spec.get("labels", [])
    highlight_label = spec.get("highlight_label")
    unit = spec.get("unit", "")

    def fmt_val(v):
        if abs(v) >= 1_000_000:
            return f"{v/1_000_000:.1f}M{unit}"
        if abs(v) >= 1_000:
            return f"{v/1_000:.1f}K{unit}"
        if float(v).is_integer():
            return f"{int(v)}{unit}"
        return f"{v:.1f}{unit}"

    if chart_type in ("bar", "horizontal_bar"):
        values = spec["values"]
        bar_colors = [accent if lbl == highlight_label else muted for lbl in labels]
        if chart_type == "bar":
            bars = ax.bar(labels, values, color=bar_colors, width=0.56, zorder=3)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_visible(False)
            ax.yaxis.set_visible(False)
            if show_grid:
                ax.yaxis.grid(True, color=divider, linestyle="--", linewidth=0.6, zorder=0)
            for bar, lbl, val in zip(bars, labels, values):
                is_hi = lbl == highlight_label
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    bar.get_height() + max(values) * 0.025,
                    fmt_val(val),
                    ha="center",
                    va="bottom",
                    fontsize=11 if is_hi else 9.5,
                    fontweight="bold" if is_hi else "normal",
                    color=accent if is_hi else text_primary,
                )
        else:
            y_pos = np.arange(len(labels))
            bars = ax.barh(y_pos, values, color=bar_colors, height=0.58, zorder=3)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(labels, color=text_primary, fontsize=10.5)
            ax.invert_yaxis()
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["bottom"].set_visible(False)
            ax.xaxis.set_visible(False)
            for bar, lbl, val in zip(bars, labels, values):
                is_hi = lbl == highlight_label
                ax.text(
                    bar.get_width() + max(values) * 0.02,
                    bar.get_y() + bar.get_height() / 2.0,
                    fmt_val(val),
                    ha="left",
                    va="center",
                    fontsize=11 if is_hi else 9.5,
                    fontweight="bold" if is_hi else "normal",
                    color=accent if is_hi else text_primary,
                )

    elif chart_type == "line":
        series_list = spec["series"]
        highlight_series = spec.get("highlight_series")
        for s in series_list:
            is_hi = s["name"] == highlight_series
            col = accent if is_hi else muted
            lw = 3.0 if is_hi else 1.6
            alpha = 1.0 if is_hi else 0.75
            ax.plot(labels, s["values"], color=col, linewidth=lw, alpha=alpha, marker="o" if is_hi else None, markersize=5, label=s["name"], zorder=4 if is_hi else 2)
            # Direct end-of-line label
            ax.text(
                len(labels) - 1 + 0.08,
                s["values"][-1],
                f"{s['name']} ({fmt_val(s['values'][-1])})",
                va="center",
                ha="left",
                fontsize=10 if is_hi else 9,
                fontweight="bold" if is_hi else "normal",
                color=col if is_hi else text_primary,
            )
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(colors=text_primary, labelsize=9.5)
        if show_grid:
            ax.yaxis.grid(True, color=divider, linestyle="--", linewidth=0.6)
        ax.set_xlim(-0.2, len(labels) - 0.1 + 1.2)

    elif chart_type == "stacked_bar":
        series_list = spec["series"]
        highlight_series = spec.get("highlight_series")
        bottom = np.zeros(len(labels))
        neutral_shades = [muted, divider, "#CBD5E1", "#64748B"]
        n_idx = 0
        for s in series_list:
            vals = np.array(s["values"], dtype=float)
            is_hi = s["name"] == highlight_series
            col = accent if is_hi else neutral_shades[n_idx % len(neutral_shades)]
            if not is_hi:
                n_idx += 1
            ax.bar(labels, vals, bottom=bottom, label=s["name"], color=col, width=0.52)
            bottom += vals
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(colors=text_primary, labelsize=9.5)
        ax.legend(frameon=False, loc="upper right", fontsize=9, labelcolor=text_primary)

    elif chart_type == "donut":
        values = spec["values"]
        slice_colors = [accent if lbl == highlight_label else muted for lbl in labels]
        wedges, texts, autotexts = ax.pie(
            values,
            labels=labels,
            colors=slice_colors,
            startangle=90,
            counterclock=False,
            autopct="%1.0f%%",
            pctdistance=0.78,
            wedgeprops={"width": 0.36, "edgecolor": colors["background"], "linewidth": 2},
            textprops={"color": text_primary, "fontsize": 10},
        )
        for t in autotexts:
            t.set_fontsize(9.5)
            t.set_fontweight("bold")
        ax.axis("equal")

    else:
        raise ValueError(f"Unsupported chart_type: {chart_type}")

    ax.tick_params(axis="x", colors=text_primary, labelsize=10)
    if spec.get("chart_title"):
        ax.set_title(spec["chart_title"], loc="left", fontsize=12.5, fontweight="bold", color=text_primary, pad=14)

    plt.tight_layout()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, transparent=True, bbox_inches="tight")
    plt.close(fig)
    print(json.dumps({"status": "ok", "output": str(out_path)}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="Render taste-aligned chart PNG.")
    parser.add_argument("--style-dna", required=True)
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    style_dna = json.loads(Path(args.style_dna).read_text(encoding="utf-8"))
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    render_chart(style_dna, spec, args.out)


if __name__ == "__main__":
    main()
