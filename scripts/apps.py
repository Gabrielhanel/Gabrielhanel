"""Gera assets/apps.svg: a vitrine dos apps em celulares e notebooks.

As telas vêm das imagens do portfólio (novo-portfolio/public/img) e entram no
SVG em base64, porque o GitHub não carrega imagens externas dentro de um SVG.
Roda só quando as telas mudam:  python scripts/apps.py <pasta public/img>
Precisa do Pillow.
"""
import base64
import io
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = Path(sys.argv[1])

PHONES = [  # arquivo, título, legenda
    ("app-gi.webp", "Global Imports", "React Native · Expo"),
    ("app-rodo.webp", "Rodômetro", "React Native · TypeScript"),
    ("app-holo.webp", "Holocron Archives", "React Native · SWAPI"),
]
LAPTOPS = [
    ("scriptorium-1280.webp", "Scriptorium", "JavaScript · Full Stack"),
    ("jarvis-1100.webp", "Jarvis", "Python · assistente de voz"),
]
PHONE_SCREEN = (428, 67, 771, 832)  # a tela dentro da moldura das imagens app-*.webp


def data_uri(im: Image.Image, width: int) -> str:
    im = im.convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=82, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def label(x, y, title, caption):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" class="t">{title}</text>'
            f'<text x="{x}" y="{y + 20}" text-anchor="middle" class="c">{caption}</text>')


def main():
    W = 900
    out = []
    # celulares
    sw, sh = 168, 375  # tela
    pad = 9
    gap = (W - 3 * (sw + 2 * pad)) // 4
    for i, (f, title, cap) in enumerate(PHONES):
        x = gap + i * (sw + 2 * pad + gap)
        y = 10
        uri = data_uri(Image.open(IMG / f).crop(PHONE_SCREEN), sw * 2)
        out.append(f'<rect x="{x}" y="{y}" width="{sw + 2 * pad}" height="{sh + 2 * pad}" rx="30" class="frame"/>')
        out.append(f'<clipPath id="p{i}"><rect x="{x + pad}" y="{y + pad}" width="{sw}" height="{sh}" rx="22"/></clipPath>')
        out.append(f'<image x="{x + pad}" y="{y + pad}" width="{sw}" height="{sh}" preserveAspectRatio="xMidYMid slice" '
                   f'clip-path="url(#p{i})" href="{uri}"/>')
        out.append(label(x + pad + sw // 2, y + sh + 2 * pad + 30, title, cap))
    # notebooks
    lw, lh = 340, 191
    lgap = (W - 2 * (lw + 24)) // 3
    top = 10 + sh + 2 * pad + 80
    for i, (f, title, cap) in enumerate(LAPTOPS):
        x = lgap + i * (lw + 24 + lgap)
        uri = data_uri(Image.open(IMG / f), lw * 2)
        out.append(f'<rect x="{x}" y="{top}" width="{lw + 24}" height="{lh + 24}" rx="10" class="frame"/>')
        out.append(f'<image x="{x + 12}" y="{top + 12}" width="{lw}" height="{lh}" preserveAspectRatio="xMidYMid slice" href="{uri}"/>')
        out.append(f'<path d="M{x - 18} {top + lh + 24}h{lw + 60}l-10 12h{-(lw + 40)}z" class="frame"/>')
        out.append(label(x + 12 + lw // 2, top + lh + 24 + 44, title, cap))
    H = top + lh + 24 + 80
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           'font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',Helvetica,Arial,sans-serif">'
           '<style>.frame{fill:#18181b;stroke:#3f3f46;stroke-width:2}'
           '.t{fill:#8b949e;font-size:16px;font-weight:600}.c{fill:#8b949e;font-size:13px}</style>'
           + "".join(out) + "</svg>")
    (ROOT / "assets" / "apps.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
