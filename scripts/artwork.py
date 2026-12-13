"""Shared typography and geometry for the self-contained README images."""

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE_FONT = "Segoe UI,Arial,DejaVu Sans,sans-serif"
MONO = "Consolas,DejaVu Sans Mono,monospace"
WHITE = "#f2f6fc"
MUTED = "#acb8c8"
VIOLET = "#bf92ff"
AMBER = "#ffc578"
SKY = "#77b6ff"
CYAN = "#35e5ef"
PANEL = "#151b23"
BORDER = "#34404c"


def label(x, y, value, size, color=WHITE, weight=400, *, mono=False, anchor="start"):
    face = MONO if mono else BASE_FONT
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{face}" '
        f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
    )


def svg(width, height, title, description, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>'
        f"{body}</svg>\n"
    )


def tile(width, height, fill=PANEL, stroke=BORDER, radius=10):
    return (
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" '
        f'rx="{radius}" stroke="{stroke}" stroke-width="1.7" fill="{fill}"/>'
    )


def group(x, y, art):
    return f'<g transform="translate({x} {y})">{art}</g>'


SPECTRUM = """<linearGradient id="spectrum" x1="0" y1=".3" x2="1" y2=".7">
    <stop stop-color="#19dce7"/><stop offset=".54" stop-color="#6284ce"/>
    <stop offset="1" stop-color="#b75df5"/></linearGradient>"""
