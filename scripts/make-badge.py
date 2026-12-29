#!/usr/bin/env python3
"""Write assets/badges/install-on-orbylis-{dark,light}.svg.

The lettering is turned into paths, so the badge looks the same everywhere. Needs PyGObject, cairo and the Inter font;
run it only to change the badge, and commit what it writes.
"""
import re
from pathlib import Path

import cairo
import gi

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo  # noqa: E402

from wordmark import DESKTOP_PATH, DESKTOP_X, NAME_PATH, NAME_X  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WIDTH, HEIGHT = 250, 68
MARK, GAP = 44, 12
BORDER = "#6D5BF0"
# background, lettering, and the wordmark's "DESKTOP"
STYLES = {"dark": ("#0F172A", "#FFFFFF", "#9AA0AA"), "light": ("#FFFFFF", "#0F172A", "#64748B")}


def outline(runs):
    """Path data for `runs` of (text, font) set one after another on a baseline at 0, and their width."""
    cr = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 1, 1))
    options = cairo.FontOptions()
    options.set_hint_style(cairo.HINT_STYLE_NONE)
    options.set_hint_metrics(cairo.HINT_METRICS_OFF)
    cr.set_font_options(options)
    x = 0.0
    for text, font in runs:
        layout = PangoCairo.create_layout(cr)
        description = Pango.FontDescription(font)
        description.set_absolute_size(description.get_size())
        if description.get_family() != "Inter":
            raise SystemExit("set the fonts in Inter")
        layout.set_font_description(description)
        layout.set_text(text, -1)
        cr.move_to(x, -layout.get_baseline() / Pango.SCALE)
        PangoCairo.layout_path(cr, layout)
        x += layout.get_extents()[1].width / Pango.SCALE
    data = []
    for kind, points in cr.copy_path():
        letter = {cairo.PATH_MOVE_TO: "M", cairo.PATH_LINE_TO: "L", cairo.PATH_CURVE_TO: "C",
                  cairo.PATH_CLOSE_PATH: "Z"}[kind]
        data.append(letter + " ".join(f"{v:.2f}".rstrip("0").rstrip(".") for v in points))
    return "".join(data), x


def mark(x, y):
    """The ring of assets/logo.svg, with IDs of its own."""
    logo = (ROOT / "assets" / "logo.svg").read_text()
    body = logo.split(">", 1)[1].rsplit("</svg>", 1)[0]
    body = re.sub(r'\bid="([^"]+)"', r'id="od-\1"', body)
    body = re.sub(r'(url\(#|href="#)', r"\1od-", body)
    return f'<svg x="{x:.2f}" y="{y}" width="{MARK}" height="{MARK}" viewBox="0 0 128 128">{body}</svg>'


def badge(background, ink, muted):
    top, top_width = outline([("Install now on", "Inter Medium 13")])
    # The wordmark on one line: "Orbylis" (baseline 86 in its outlines) and "DESKTOP" (baseline 127), at its colours
    name_scale, desktop_scale, gap = 0.36, 0.55, 6
    orbylis_width = (NAME_X[1] - NAME_X[0]) * name_scale
    name_width = orbylis_width + gap + (DESKTOP_X[1] - DESKTOP_X[0]) * desktop_scale
    text_width = max(top_width, name_width)
    left = (WIDTH - MARK - GAP - text_width) / 2
    centre = left + MARK + GAP + text_width / 2
    return "".join([
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
        'aria-label="Install now on Orbylis Desktop">',
        '<title>Install now on Orbylis Desktop</title>',
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" fill="{background}" '
        f'stroke="{BORDER}"/>',
        mark(left, (HEIGHT - MARK) // 2),
        f'<path fill="{ink}" transform="translate({centre - top_width / 2:.2f} 27)" d="{top}"/>',
        f'<path fill="{ink}" transform="translate({centre - name_width / 2 - NAME_X[0] * name_scale:.2f} '
        f'{52 - 86 * name_scale:.2f}) scale({name_scale})" d="{NAME_PATH}"/>',
        f'<path fill="{muted}" transform="translate('
        f'{centre - name_width / 2 + orbylis_width + gap - DESKTOP_X[0] * desktop_scale:.2f} '
        f'{52 - 127 * desktop_scale:.2f}) scale({desktop_scale})" d="{DESKTOP_PATH}"/>',
        "</svg>\n",
    ])


for style, colours in STYLES.items():
    (ROOT / "assets" / "badges" / f"install-on-orbylis-{style}.svg").write_text(badge(*colours))
