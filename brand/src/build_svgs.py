import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
NAVY, AMBER, WHITE = "#16233F", "#FFB547", "#FFFFFF"

STEM = (0, 0, 14, 50)
CHEVRON = [(14, 32.5), (27, 19.5), (44, 19.5), (28.75, 34.75), (44, 50), (27, 50), (14, 37)]
MARK_W, MARK_H = 44, 50


def mark(stem_fill, chevron_fill, x, y, s):
    sx, sy, sw, sh = STEM
    pts = " ".join(f"{x + px * s:.3f},{y + py * s:.3f}" for px, py in CHEVRON)
    return (
        f'<rect x="{x + sx * s:.3f}" y="{y + sy * s:.3f}" width="{sw * s:.3f}" height="{sh * s:.3f}" fill="{stem_fill}"/>'
        f'<polygon points="{pts}" fill="{chevron_fill}"/>'
    )


def centered_mark(stem_fill, chevron_fill, scale):
    return mark(stem_fill, chevron_fill, 50 - MARK_W / 2 * scale, 50 - MARK_H / 2 * scale, scale)


def svg(w, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.3f} {h:.3f}" width="{w:.3f}" height="{h:.3f}" role="img">'
        f"<title>{title}</title>{body}</svg>\n"
    )


def instance(wght):
    font = instancer.instantiateVariableFont(TTFont(FONT), {"wght": wght})
    blob = hb.Blob(font_bytes(font))
    return font, hb.Font(hb.Face(blob))


def font_bytes(font):
    from io import BytesIO

    buf = BytesIO()
    font.save(buf)
    return buf.getvalue()


def shape(text, wght, size, tracking_em):
    """1 つの書体・太さで組んだ文字列。([(グリフ名, x 位置 px, フォント)], 送り幅 px, 1 フォント単位あたりの px) を返す"""
    font, hbfont = instance(wght)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    upm = font["head"].unitsPerEm
    k = size / upm
    order = font.getGlyphOrder()
    glyphs, x = [], 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs.append((order[info.codepoint], x + pos.x_offset * k, font))
        x += pos.x_advance * k + tracking_em * size
    return glyphs, x - tracking_em * size, k


def outline(runs, ox, baseline):
    """文字列の並び runs を ox・baseline の位置に置いたときの、SVG のパスと外接矩形 (xmin, ymin, xmax, ymax)"""
    d, xmin, ymin, xmax, ymax = [], 1e9, 1e9, -1e9, -1e9
    for glyphs, k, start in runs:
        for name, gx, font in glyphs:
            gs = font.getGlyphSet()
            t = (k, 0, 0, -k, ox + start + gx, baseline)
            pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}")
            gs[name].draw(TransformPen(pen, t))
            d.append(pen.getCommands())
            bp = BoundsPen(gs)
            gs[name].draw(TransformPen(bp, t))
            if bp.bounds:
                a, b, c, e = bp.bounds
                xmin, ymin, xmax, ymax = min(xmin, a), min(ymin, b), max(xmax, c), max(ymax, e)
    return "".join(d), (xmin, ymin, xmax, ymax)


def wordmark(size):
    """ロゴの文字「kkt」(800) と「-labs」(500) の並び"""
    tracking = -0.02
    g1, adv1, k1 = shape("kkt", 800, size, tracking)
    g2, adv2, k2 = shape("-labs", 500, size, tracking)
    runs = [(g1, k1, 0.0), (g2, k2, adv1 + tracking * size)]
    return runs


def lockup(tile_mode):
    size = 58
    runs = wordmark(size)
    _, (x0, y0, x1, y1) = outline(runs, 0, 0)
    ink_h = y1 - y0
    pad = 8
    if tile_mode:
        tile = 100
        gap = 25
        top = pad
        icon = (
            f'<rect x="{pad}" y="{top}" width="{tile}" height="{tile}" rx="22" fill="{NAVY}"/>'
            + mark(WHITE, AMBER, pad + 50 - MARK_W / 2, top + 50 - MARK_H / 2, 1.0)
        )
        text_left = pad + tile + gap
        baseline = top + tile / 2 - (y0 + y1) / 2
        height = tile + pad * 2
        text_fill = NAVY
    else:
        s = ink_h / MARK_H
        gap = ink_h * 0.42
        top = pad
        icon = mark(WHITE, AMBER, pad, top, s)
        text_left = pad + MARK_W * s + gap
        baseline = top - y0
        height = ink_h + pad * 2
        text_fill = WHITE
    d, (bx0, _, bx1, _) = outline(runs, text_left - x0, baseline)
    width = text_left + (bx1 - bx0) + pad
    body = icon + f'<path fill="{text_fill}" d="{d}"/>'
    return svg(width, height, body, "kkt-labs")


OUT.mkdir(parents=True, exist_ok=True)
files = {
    "symbol.svg": svg(100, 100, f'<rect width="100" height="100" fill="{NAVY}"/>' + centered_mark(WHITE, AMBER, 1.1), "kkt-labs"),
    "symbol-rounded.svg": svg(100, 100, f'<rect width="100" height="100" rx="22" fill="{NAVY}"/>' + centered_mark(WHITE, AMBER, 1.0), "kkt-labs"),
    "mark-on-dark.svg": svg(MARK_W, MARK_H, mark(WHITE, AMBER, 0, 0, 1.0), "kkt-labs"),
    "logo-on-light.svg": lockup(tile_mode=True),
    "logo-on-dark.svg": lockup(tile_mode=False),
}
for name, content in files.items():
    (OUT / name).write_text(content)
    print(name, len(content))
