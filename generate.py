#!/usr/bin/env python3
"""Gera as artes do Ricardo Rodrigues em PNG 1080x1440, sem custo.

Renderização: Pillow (Python), direto na máquina. Não usa internet, não usa
IA, não usa Canva.

Por que não Chromium headless? Nesta máquina o Chromium do sistema está
bloqueado pela política da VM ("Hatch WebGL domain policy is required for
browser startup") e não abre nem com --disable-webgl. Os templates HTML em
templates/ continuam sendo a referência visual do sistema (cores, textos e
layout); o generate.py reproduz o mesmo layout com Pillow. Se um dia o
Chromium headless voltar a abrir, basta trocar a função render() por uma
chamada a ele — os templates já estão prontos.

Uso:
    python3 generate.py --arte-padrao
    python3 generate.py --post dia1-08h
    python3 generate.py --all
"""
import argparse
import json
import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
WIDTH, HEIGHT = 1080, 1440

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(size, stops):
    """Gradiente diagonal entre as cores de `stops` (lista de RGB)."""
    import numpy as np

    w, h = size
    xs, ys = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
    t = np.clip((xs + ys) / 2, 0, 1)
    n = len(stops) - 1
    img = np.zeros((h, w, 3), dtype=np.uint8)
    for i in range(n):
        lo, hi = i / n, (i + 1) / n
        mask = (t >= lo) & (t <= hi)
        tt = np.clip((t - lo) / (hi - lo), 0, 1)
        for c in range(3):
            img[:, :, c] = np.where(
                mask,
                (stops[i][c] + (stops[i + 1][c] - stops[i][c]) * tt).astype(np.uint8),
                img[:, :, c],
            )
    return Image.fromarray(img, "RGB")


def wrap(draw, text, fnt, max_width):
    """Quebra o texto em linhas que caibam em max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, spacing=1.18):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * spacing)
    return y


def rounded_box(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def post_card(post, template):
    """Renderiza um post do Lote 1 no layout do seu pilar."""
    palettes = {
        "empreendedorismo": {
            "stops": [(17, 17, 17), (92, 10, 10), (196, 13, 13), (227, 6, 19)],
            "accent": (255, 212, 0),
            "badge_bg": (255, 212, 0),
            "badge_fg": (17, 17, 17),
            "meta": (255, 212, 0),
            "sub": (255, 243, 214),
            "cta_bg": (255, 212, 0),
            "cta_fg": (17, 17, 17),
            "badge_text": "Empreendedorismo",
            "upper": True,
        },
        "psicanalise": {
            "stops": [(22, 10, 38), (61, 20, 112), (123, 47, 190)],
            "accent": (255, 246, 229),
            "badge_bg": (255, 246, 229),
            "badge_fg": (61, 20, 112),
            "meta": (227, 200, 255),
            "sub": (255, 246, 229),
            "cta_bg": (255, 246, 229),
            "cta_fg": (61, 20, 112),
            "badge_text": "Psicanálise do Cotidiano",
            "upper": False,
        },
        "cultura": {
            "stops": [(43, 10, 77), (123, 47, 190), (255, 122, 0), (0, 87, 255)],
            "accent": (255, 212, 0),
            "badge_bg": (255, 212, 0),
            "badge_fg": (17, 17, 17),
            "meta": (255, 233, 168),
            "sub": (255, 255, 255),
            "cta_bg": (255, 212, 0),
            "cta_fg": (17, 17, 17),
            "badge_text": "Cultura e Território",
            "upper": False,
        },
    }
    p = palettes[template]
    img = gradient((WIDTH, HEIGHT), p["stops"])
    draw = ImageDraw.Draw(img, "RGBA")
    x0, x1 = 80, WIDTH - 80
    max_w = x1 - x0
    y = 90

    # Selo do pilar
    bf = font(34, bold=True)
    label = p["badge_text"].upper()
    tw = draw.textlength(label, font=bf)
    draw.rounded_rectangle([x0, y, x0 + tw + 56, y + 68], radius=34, fill=p["badge_bg"])
    draw.text((x0 + 28, y + 14), label, font=bf, fill=p["badge_fg"])
    y += 68 + 28

    # Dia / horário / pilar
    mf = font(30, bold=True)
    draw.text((x0, y), f"DIA {post['dia']}  ·  {post['horario']}  ·  {post['pilar'].upper()}",
              font=mf, fill=p["meta"])
    y += 30 + 60

    # Título
    title = post["titulo"].upper() if p["upper"] else post["titulo"]
    tf = font(84, bold=True)
    lines = wrap(draw, title, tf, max_w)
    y = draw_lines(draw, lines, x0, y, tf, (255, 255, 255), spacing=1.1)

    # Subtítulo / gancho
    y += 44
    sf = font(42)
    y = draw_lines(draw, wrap(draw, post["subtitulo"], sf, max_w), x0, y, sf, p["sub"], spacing=1.35)

    # CTA
    cf = font(40, bold=True)
    clines = wrap(draw, post["cta"], cf, max_w - 80)
    box_h = len(clines) * int(40 * 1.35) + 72
    box_y = HEIGHT - 70 - 44 - 28 - 40 - 28 - box_h
    draw.rounded_rectangle([x0, box_y, x1, box_y + box_h], radius=24, fill=p["cta_bg"])
    cy = box_y + 36
    for line in clines:
        draw.text((x0 + 40, cy), line, font=cf, fill=p["cta_fg"])
        cy += int(40 * 1.35)

    # Rodapé
    fy = HEIGHT - 70 - 44 - 28
    draw.line([(x0, fy), (x1, fy)], fill=(255, 255, 255), width=4)
    draw.text((x0, fy + 28), "RICARDO RODRIGUES", font=font(38, bold=True), fill=p["accent"])
    draw.text((x0, fy + 28 + 52), "Pessoas. Cultura. Desenvolvimento.",
              font=font(28), fill=(255, 255, 255))
    return img


def arte_padrao():
    """Arte padrão com o nome — mesmo conteúdo da arte do Canva."""
    img = gradient((WIDTH, HEIGHT), [(13, 13, 13), (26, 11, 46), (75, 26, 138), (43, 10, 77)])
    draw = ImageDraw.Draw(img, "RGBA")
    draw.rectangle([0, 0, 18, HEIGHT], fill=(255, 212, 0))
    draw.rounded_rectangle([80, 110, WIDTH - 80, HEIGHT - 80], radius=8,
                           outline=(255, 212, 0), width=6)
    x = 140
    y = 180
    y = draw_lines(draw, ["RICARDO", "RODRIGUES"], x, y, font(118, bold=True),
                   (255, 212, 0), spacing=1.02)
    y += 56
    y = draw_lines(draw, wrap(draw, "Arquiteto de Ecossistemas Territoriais",
                               font(60, bold=True), WIDTH - 280),
                   x, y, font(60, bold=True), (255, 255, 255), spacing=1.15)
    draw.rectangle([x, y + 48, x + 220, y + 56], fill=(255, 212, 0))
    y += 48 + 56 + 40
    y = draw_lines(draw, ["Pessoas. Cultura. Desenvolvimento."], x, y,
                   font(44), (255, 255, 255), spacing=1.4)
    y = draw_lines(draw, ["Compreender para transformar.", "Criar para desenvolver."],
                   x, y, font(44), (227, 200, 255), spacing=1.4)
    draw.text((x, HEIGHT - 80 - 110), "RICARDO RODRIGUES  ·  CURITIBA",
              font=font(28, bold=True), fill=(255, 212, 0))
    return img


def main():
    parser = argparse.ArgumentParser(description="Gera artes 1080x1440 do Ricardo Rodrigues")
    parser.add_argument("--arte-padrao", action="store_true", help="Gera a arte padrão com o nome")
    parser.add_argument("--post", help="Gera um post pelo id (ex.: dia1-08h)")
    parser.add_argument("--all", action="store_true", help="Gera os 21 posts do Lote 1")
    args = parser.parse_args()

    outdir = os.path.join(BASE, "output")
    os.makedirs(outdir, exist_ok=True)
    made = []

    if args.arte_padrao:
        out = os.path.join(outdir, "arte-padrao.png")
        arte_padrao().save(out, "PNG")
        print(f"OK: {out} ({os.path.getsize(out)} bytes)")
        made.append(out)

    posts = json.load(open(os.path.join(BASE, "posts.json"), encoding="utf-8"))["posts"]
    wanted = []
    if args.all:
        wanted = posts
    elif args.post:
        wanted = [p for p in posts if p["id"] == args.post]
        if not wanted:
            print(f"Post não encontrado: {args.post}", file=sys.stderr)
            print("Ids disponíveis:", ", ".join(p["id"] for p in posts), file=sys.stderr)
            return 1

    for post in wanted:
        out = os.path.join(outdir, post["id"] + ".png")
        post_card(post, post["template"]).save(out, "PNG")
        print(f"OK: {out} ({os.path.getsize(out)} bytes) — {post['titulo']}")
        made.append(out)

    if not made:
        parser.print_help()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
