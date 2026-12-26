"""Writes logo.svg (mark, name, tagline). Run it again when the name changes:
    pip install fonttools
    python tools/make_logo.py "NewName" "A time saver built on memories"

The name is drawn in the lettering of the AkoDito logo. A, k, o, D, i and t are
its own outlines. R, e, r and a are drawn as pen strokes of the same thickness.
A name with another letter needs that letter added to LETTERS first.
"""
import re
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

TOOLS = Path(__file__).parent
SITE = TOOLS.parent
WIDTH = 1000
NAVY = "#1B365D"
PEN = 19.5  # thickness of the AkoDito lettering
GAP = 9

# letter: (width, "fill" or "stroke", path). "o2" is the o that ends the name.
LETTERS = {
    "A": (155.7, "fill", "M93.3,450.3 97.0,450.0 100.8,451.1 104.3,454.1 106.6,457.9 130.6,526.2 145.7,526.7 149.5,528.5 151.7,531.9 151.9,536.5 149.6,540.3 145.7,542.5 138.2,544.5 137.3,545.9 155.1,591.0 155.7,596.5 154.3,601.1 151.3,604.4 147.6,605.9 142.9,605.2 138.9,602.1 134.2,593.6 116.7,550.6 115.8,548.9 113.9,548.4 68.0,555.8 48.5,559.9 44.3,565.6 21.4,604.9 16.4,611.5 11.8,614.5 6.2,614.7 1.5,611.2 0.0,605.8 2.1,599.3 20.1,567.4 19.3,566.3 13.7,565.7 9.9,563.1 8.2,559.0 9.3,554.3 11.8,551.5 15.6,549.4 31.5,544.5 33.6,543.1 86.3,456.0 89.5,452.3 93.3,450.3ZM93.3,484.3 61.4,537.7 65.2,537.8 108.5,530.0 108.9,528.1 107.6,523.4 96.5,489.7 94.8,485.0 93.3,484.3Z"),
    "k": (81.1, "fill", "M12.3,467.9 16.1,467.9 19.8,469.9 22.0,472.9 23.5,478.5 21.0,530.0 21.7,539.3 24.5,537.8 38.6,526.1 65.7,501.9 69.4,500.4 73.2,500.4 76.0,501.9 78.1,504.7 78.7,510.3 74.7,517.8 60.1,532.1 36.4,552.5 38.6,555.3 73.2,581.7 78.8,587.1 81.0,590.8 81.1,595.5 79.7,598.3 76.0,601.1 69.4,601.6 62.9,598.7 21.7,567.7 20.5,569.3 20.0,590.8 17.2,598.3 13.3,601.5 8.6,601.9 4.8,600.0 1.8,595.5 0.0,584.3 0.1,563.7 1.8,516.9 3.7,489.7 6.6,472.9 8.6,470.0 12.3,467.9Z"),
    "o": (77.5, "fill", "M37.1,513.9 46.4,513.7 53.9,515.6 62.4,520.6 68.0,525.9 72.2,531.9 75.7,540.3 77.5,549.6 77.4,558.1 75.8,566.5 71.8,576.8 67.1,584.0 60.5,591.0 52.6,596.5 45.5,599.6 36.1,601.7 27.7,601.6 22.1,600.4 15.5,597.5 10.4,593.6 6.6,589.0 1.1,576.8 0.0,569.3 0.2,560.9 2.2,551.5 4.9,544.0 8.8,536.5 13.7,529.5 24.9,519.1 30.5,515.9 37.1,513.9ZM39.0,533.7 33.3,537.4 27.3,544.0 22.6,552.5 19.8,560.9 19.5,570.2 21.8,576.8 25.8,581.2 31.5,583.3 39.9,581.9 48.6,575.9 54.9,567.3 57.9,557.1 58.0,551.5 56.9,546.8 52.7,538.4 46.4,533.5 42.7,532.9 39.0,533.7Z"),
    "D": (124.6, "fill", "M17.2,455.0 35.9,454.6 54.7,456.7 76.2,462.4 92.1,469.9 105.0,479.4 110.9,485.2 115.7,491.6 122.2,504.7 124.6,518.7 123.1,530.9 118.5,543.1 107.5,559.0 96.8,569.5 78.1,583.4 54.7,596.6 33.1,606.0 23.8,609.0 17.2,610.0 13.5,609.5 9.7,607.3 7.5,604.0 6.5,599.3 7.7,593.6 11.0,588.0 11.4,544.0 13.5,476.6 12.5,475.0 6.9,474.1 3.2,472.2 1.2,470.0 0.0,466.3 1.1,461.6 4.1,458.4 7.9,456.7 17.2,455.0ZM35.0,474.5 33.7,477.5 32.0,526.2 30.8,578.7 31.0,581.5 32.2,582.6 46.2,577.1 61.2,569.5 71.5,562.9 83.7,553.4 91.2,545.9 97.8,536.5 101.8,527.2 102.7,520.6 101.7,512.2 99.0,505.6 93.1,497.2 84.6,489.5 73.4,482.8 61.2,478.1 48.1,475.2 35.0,474.5Z"),
    "i": (28.0, "fill", "M13.6,487.5 18.2,487.0 22.9,488.5 26.3,491.6 28.0,495.3 28.0,500.0 26.2,503.8 22.0,507.8 17.3,509.5 13.6,509.5 9.4,507.5 6.9,504.7 5.1,500.0 5.3,496.3 7.0,492.5 9.8,489.5 13.6,487.5ZM10.8,520.3 15.4,520.2 19.3,522.5 21.9,527.2 22.6,533.7 21.0,567.4 21.7,595.5 18.2,602.5 15.0,604.9 11.7,605.5 6.9,604.0 3.0,598.3 1.0,590.8 0.0,576.8 1.1,548.7 3.0,531.9 5.7,524.4 10.8,520.3Z"),
    "t": (65.2, "fill", "M28.2,475.6 31.9,474.9 35.6,475.9 38.7,478.5 40.8,482.2 42.1,489.7 41.2,513.1 59.1,514.2 63.3,516.9 65.2,521.5 63.8,526.2 60.0,529.4 54.4,531.2 40.3,533.1 38.3,534.7 35.5,567.4 35.5,584.3 36.6,586.8 38.5,587.8 45.0,585.6 48.8,585.8 52.0,589.0 52.4,592.7 49.8,598.3 44.1,603.3 38.5,606.1 31.9,607.2 26.3,606.3 21.3,603.0 17.7,597.4 15.9,590.8 15.4,574.0 17.4,534.7 9.4,533.9 4.7,532.4 1.2,529.0 0.0,524.4 1.0,520.6 3.8,517.5 8.5,515.7 17.9,514.4 19.5,513.1 22.4,484.1 24.4,478.7 28.2,475.6Z"),
    "o2": (80.2, "fill", "M36.7,518.7 45.2,518.1 52.6,519.5 60.1,523.1 67.6,529.0 73.8,536.5 77.3,543.1 79.8,552.5 80.2,560.9 79.1,568.4 76.1,576.8 71.4,585.0 65.6,591.8 58.3,597.6 50.8,601.6 42.3,604.4 32.0,605.5 26.4,605.1 19.2,603.0 13.3,599.6 8.8,595.5 4.7,589.9 1.9,583.4 0.3,575.9 0.0,569.3 1.1,560.9 3.8,552.5 7.2,545.0 12.4,536.8 18.1,530.0 23.6,525.2 31.2,520.6 36.7,518.7ZM40.5,538.2 33.9,542.3 27.4,550.0 23.2,557.1 20.4,565.6 19.8,573.0 21.6,579.6 25.1,584.3 30.2,586.7 38.6,586.4 48.0,581.8 55.9,573.0 59.7,564.6 60.1,554.3 58.6,549.6 55.5,544.2 51.6,540.3 48.0,538.1 44.2,537.5 40.5,538.2Z"),
    "R": (104, "stroke", "M22 466C20 512 19 560 16 599M11 466C56 457 91 473 90 499C89 525 56 541 20 548M42 544L93 594"),
    "e": (78, "stroke", "M13 561L66 550C65 532 53 524 42 524C22 524 10 546 10 565C11 594 43 599 67 581"),
    "r": (62, "stroke", "M12 528C11 552 11 574 10 594M11 560C17 538 32 524 51 529"),
    "a": (83, "stroke", "M63 532C40 516 10 541 10 568C10 598 45 594 61 556M65 527C62 551 62 577 72 593"),
}


def lettering(name, max_width, top, bottom):
    keys = [c for c in name]
    missing = sorted({c for c in keys if c not in LETTERS})
    if missing:
        sys.exit(f"Add these letters to LETTERS first: {' '.join(missing)}")
    if keys[-1] == "o":
        keys[-1] = "o2"
    x, parts = 0, []
    for k in keys:
        width, kind, d = LETTERS[k]
        style = (f'fill="{NAVY}" fill-rule="evenodd"' if kind == "fill" else
                 f'fill="none" stroke="{NAVY}" stroke-width="{PEN}" stroke-linecap="round" stroke-linejoin="round"')
        parts.append(f'<path transform="translate({x:.1f})" {style} d="{d}"/>')
        x += width + GAP
    x -= GAP
    scale = min(max_width / x, (bottom - top) / 165)  # the letters are 165 tall, from 450 to 615
    left = (WIDTH - x * scale) / 2
    return f'<g transform="translate({left:.1f} {bottom - 615 * scale:.1f}) scale({scale:.4f})">' + "".join(parts) + "</g>"


def outline(font, text, max_width, max_size, baseline, color):
    """Text as one centered SVG path, so it looks the same without the font."""
    glyphs, names = font.getGlyphSet(), font.getBestCmap()
    letters = [names[ord(c)] for c in text]
    size = min(max_size, max_width * font["head"].unitsPerEm / sum(glyphs[g].width for g in letters))
    scale = size / font["head"].unitsPerEm
    x = (WIDTH - scale * sum(glyphs[g].width for g in letters)) / 2
    pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    for g in letters:
        glyphs[g].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
        x += scale * glyphs[g].width
    return f'<path fill="{color}" d="{pen.getCommands()}"/>'


name = sys.argv[1] if len(sys.argv) > 1 else "AkoRetrato"
tagline = sys.argv[2] if len(sys.argv) > 2 else "A time saver built on memories"
mark = (SITE / "mark.svg").read_text()
view = re.search(r'viewBox="([^"]+)"', mark).group(1)
inner = re.search(r"<svg[^>]*>(.*)</svg>", mark, re.S).group(1)
nunito = instantiateVariableFont(TTFont(TOOLS / "Nunito.ttf"), {"wght": 500})

(SITE / "logo.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} 768" width="{WIDTH}" height="768">\n'
    f'<svg x="300" y="24" width="400" height="400" viewBox="{view}">{inner}</svg>\n'
    + lettering(name, 900, 450, 625) + "\n"
    + outline(nunito, tagline, 860, 62, 715, "#4A6FA5") + "\n</svg>\n"
)
