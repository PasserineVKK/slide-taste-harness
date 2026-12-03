#!/usr/bin/env python3
"""Stdio MCP server wrapping Slide Taste Harness local Python tools (fallback for dsh-mcp-client)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:  # pragma: no cover
    try:
        from fastmcp import FastMCP  # type: ignore[import-not-found]
    except ImportError:
        raise SystemExit(
            "Missing MCP dependency. Install with: pip install 'mcp>=1.0.0'"
        ) from exc

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "tools" / "scripts"

mcp = FastMCP("slide-taste-harness")


def _run_script(script_name: str, args: list[str]) -> dict[str, Any]:
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        raise FileNotFoundError(f"Script not found: {script_path}")

    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    env.setdefault("PYTHONUTF8", "1")

    proc = subprocess.run(
        [sys.executable, str(script_path), *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip() or f"exit code {proc.returncode}"
        raise RuntimeError(f"{script_name} failed: {detail}")

    raw = proc.stdout.strip()
    if not raw:
        return {"status": "ok"}
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
        return {"result": parsed}
    except json.JSONDecodeError:
        return {"status": "ok", "raw_stdout": raw}


@mcp.tool()
def extract_color_dna(image: str, clusters: int = 6, out: str | None = None) -> dict[str, Any]:
    """Extract quantitative Color DNA (HEX palette, coverage %, semantic roles) from a reference slide image."""
    args = ["--image", image, "--clusters", str(clusters)]
    if out:
        args.extend(["--out", out])
    return _run_script("extract_color_dna.py", args)


@mcp.tool()
def measure_text_fit(
    text: str,
    font_size: float,
    box_width_pct: float,
    box_height_pct: float,
    line_height: float = 1.25,
    font_path: str | None = None,
) -> dict[str, Any]:
    """Measure whether text fits cleanly inside a normalized 16:9 slide bounding box."""
    args = [
        "--text",
        text,
        "--font-size",
        str(font_size),
        "--box-width-pct",
        str(box_width_pct),
        "--box-height-pct",
        str(box_height_pct),
        "--line-height",
        str(line_height),
    ]
    if font_path:
        args.extend(["--font-path", font_path])
    return _run_script("measure_text_fit.py", args)


@mcp.tool()
def render_styled_chart(style_dna: str, spec: str, out: str) -> dict[str, Any]:
    """Render a taste-aligned chart PNG (bar, horizontal_bar, line, stacked_bar, donut) from style_dna.json and chart_spec.json."""
    return _run_script(
        "render_styled_chart.py",
        ["--style-dna", style_dna, "--spec", spec, "--out", out],
    )


@mcp.tool()
def style_image_asset(
    image: str,
    style_dna: str,
    out: str,
    width: int = 960,
    height: int = 640,
) -> dict[str, Any]:
    """Crop, round corners, and apply color/scrim treatment to an image asset according to style_dna.json."""
    return _run_script(
        "style_image_asset.py",
        [
            "--image",
            image,
            "--style-dna",
            style_dna,
            "--width",
            str(width),
            "--height",
            str(height),
            "--out",
            out,
        ],
    )


@mcp.tool()
def build_styled_pptx(style_dna: str, composition: str, out: str) -> dict[str, Any]:
    """Build a precision 16:9 PPTX from slide_composition.json and style_dna.json (Mode A)."""
    return _run_script(
        "build_styled_pptx.py",
        ["--style-dna", style_dna, "--composition", composition, "--out", out],
    )


@mcp.tool()
def deck_cohesion_metrics(
    preview: str,
    style_dna: str,
    out: str | None = None,
) -> dict[str, Any]:
    """Measure quantitative whitespace ratio, accent color coverage, and safe margin compliance on a preview PNG."""
    args = ["--preview", preview, "--style-dna", style_dna]
    if out:
        args.extend(["--out", out])
    return _run_script("deck_cohesion_metrics.py", args)


@mcp.tool()
def audit_conference_composition(
    style_dna: str,
    composition: str,
    out: str | None = None,
) -> dict[str, Any]:
    """Check conference slides for readable type, safe margins, contrast, and concise copy."""
    args = ["--style-dna", style_dna, "--composition", composition]
    if out:
        args.extend(["--out", out])
    return _run_script("audit_conference_composition.py", args)


if __name__ == "__main__":
    mcp.run(transport="stdio")
