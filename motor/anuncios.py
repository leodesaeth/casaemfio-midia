"""Gerador de criativos de anúncio da Casa em Fio (Meta Ads).
Uso: python3 motor/anuncios.py <pasta_paginas_pdf> <pasta_saida>
Gera os criativos 1 (Mostra por dentro), 3 (Coleção completa) e 4 (Objeções)
em 9:16 (1080x1920) e 4:5 (1080x1350), sem som obrigatório (texto na tela) e com música de fundo.
As fotos das peças em motor/assets são de IA: ao subir no Meta, ligar o rótulo de IA.
"""
import os, sys, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "assets")
MUSIC = os.path.join(BASE, "music.mp3")
PAG = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "pdf")
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "out")

def _font(*names):
    for n in names:
        if os.path.exists(n): return n
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FB = _font("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FS = _font("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
NAVY, NAVY2, SUN, CREAM, CORAL = (14, 42, 71), (20, 60, 92), (246, 185, 59), (247, 240, 228), (231, 111, 81)
F = lambda p, s: ImageFont.truetype(p, s)

def cover(im, w, h, fo=0.3):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * fo)
    return im.crop((x, y, x + w, y + h))

def wrap(d, s, f, maxw):
    out, cur = [], ""
    for wd in s.split():
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = wd
    out.append(cur); return out

def caption(im, s, y, size, fg=(255, 255, 255), bg=None, maxw=None, font=FB, pad=26):
    d = ImageDraw.Draw(im); f = F(font, size); maxw = maxw or im.width - 150
    lines = wrap(d, s, f, maxw); lh = int(size * 1.16)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f); x = (im.width - tw) / 2; yy = y + i * lh
        if bg:
            d.rounded_rectangle((x - pad, yy - 8, x + tw + pad, yy + size * 1.12), radius=20, fill=bg)
            d.text((x, yy), ln, font=f, fill=fg)
        else:
            d.text((x, yy), ln, font=f, fill=fg, stroke_width=5, stroke_fill=(0, 0, 0))
    return y + len(lines) * lh

def bg_grad(w, h):
    im = Image.new("RGB", (w, h), NAVY); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h; c = tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)); d.line((0, y, w, y), fill=c)
    return im

def page_slide(w, h, page, top, sub=None, crop=None):
    """Página do PDF num 'celular' sobre fundo azul, com legenda em cima."""
    im = bg_grad(w, h)
    pg = Image.open(os.path.join(PAG, page)).convert("RGB")
    if crop: pg = pg.crop(crop)
    tall = h > 1500
    ph = int(h * (0.62 if tall else 0.6)); pw = int(ph * pg.width / pg.height)
    if pw > w - 160: pw = w - 160; ph = int(pw * pg.height / pg.width)
    pg = pg.resize((pw, ph), Image.LANCZOS)
    x = (w - pw) // 2; y = int(h * (0.30 if tall else 0.33))
    sh = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 40, pw + 40, ph + 40), 30, fill=(0, 0, 0, 150))
    im.paste(sh.filter(ImageFilter.GaussianBlur(24)), (x - 40, y - 10), sh.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x - 16, y - 16, x + pw + 16, y + ph + 16), 34, fill=(10, 10, 10))
    im.paste(pg, (x, y))
    yy = caption(im, top, int(h * (0.07 if tall else 0.05)), 78 if tall else 66, fg=(17, 17, 17), bg=SUN)
    if sub: caption(im, sub, yy + 16, 46 if tall else 40, fg=(255, 255, 255), font=FS)
    return im

def photo_slide(w, h, key, top, sub=None, fo=0.3):
    im = cover(Image.open(os.path.join(A, key + ".jpg")).convert("RGB"), w, h, fo)
    g = Image.new("L", (1, h))
    for y in range(h):
        t = y / h; a = 0.55 * max(0, 1 - t / 0.32) + 0.7 * max(0, (t - 0.62) / 0.38); g.putpixel((0, y), int(255 * min(a, 0.85)))
    im = Image.composite(Image.new("RGB", (w, h)), im, g.resize((w, h)))
    yy = caption(im, top, int(h * 0.07), 84 if h > 1500 else 70, fg=(17, 17, 17), bg=SUN)
    if sub: caption(im, sub, int(h * 0.80), 54 if h > 1500 else 46)
    return im

def end_slide(w, h, lines, cta="Toque em Saiba mais"):
    im = bg_grad(w, h); tall = h > 1500
    c = Image.open(os.path.join(PAG, "p1.png")).convert("RGB")
    cw = int(w * (0.46 if tall else 0.36)); ch = int(cw * c.height / c.width); c = c.resize((cw, ch), Image.LANCZOS)
    im.paste(c, ((w - cw) // 2, int(h * 0.08)))
    y = int(h * 0.08) + ch + 50
    for i, ln in enumerate(lines):
        y = caption(im, ln, y, (92 if i == 0 else 54) if tall else (76 if i == 0 else 46), fg=SUN if i == 0 else (255, 255, 255), font=FB if i == 0 else FS) + 14
    caption(im, cta, y + 30, 60 if tall else 50, fg=(17, 17, 17), bg=SUN)
    return im

def grid_slide(w, h, keys, top):
    im = bg_grad(w, h); cols = 4; rows = (len(keys) + cols - 1) // cols
    top_h = int(h * 0.17); cell_w = (w - 60) // cols; cell_h = (h - top_h - 60) // rows
    for i, k in enumerate(keys):
        p = cover(Image.open(os.path.join(A, k + ".jpg")).convert("RGB"), cell_w - 10, cell_h - 10, 0.25)
        im.paste(p, (30 + (i % cols) * cell_w + 5, top_h + (i // cols) * cell_h + 5))
    caption(im, top, int(h * 0.04), 70 if h > 1500 else 58, fg=(17, 17, 17), bg=SUN)
    return im

def render(name, slides, w, h, folder):
    tmp = os.path.join(folder, "_" + name); os.makedirs(tmp, exist_ok=True); parts = []
    for i, (im, dur) in enumerate(slides):
        p = os.path.join(tmp, f"{i:02d}.png"); im.save(p)
        v = os.path.join(tmp, f"{i:02d}.mp4"); fr = int(dur * 30)
        zp = f"zoompan=z='min(1+0.0009*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s={w}x{h}:fps=30"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", p, "-vf", f"scale={w*2}:{h*2},{zp},format=yuv420p", "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", v], check=True)
        parts.append(v)
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    total = sum(d for _, d in slides); out = os.path.join(folder, name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", MUSIC,
                    "-filter_complex", f"[1:a]volume=0.35,afade=t=in:d=0.5,afade=t=out:st={total-1:.2f}:d=1[a]",
                    "-map", "0:v", "-map", "[a]", "-t", f"{total:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    slides[0][0].save(os.path.join(folder, name + "_capa.jpg"), quality=90)
    shutil.rmtree(tmp); return out

def build(w, h, tag):
    os.makedirs(OUT, exist_ok=True)
    fin = ["20 moldes por R$ 19,90", "Do PP ao XGG · Pix ou cartão", "Acesso na hora no seu e-mail"]
    # 1. Mostra por dentro
    s1 = [(page_slide(w, h, "p1.png", "Olha o que vem dentro desse PDF", "136 páginas de moda praia em crochê"), 2.2),
          (page_slide(w, h, "p3.png", "20 peças em 5 módulos", "biquínis, saias, vestidos, tops e acessórios"), 2.0),
          (page_slide(w, h, "p11.png", "Cada peça com a sua ficha", "nível, fio, agulha e consumo"), 2.0),
          (page_slide(w, h, "p12.png", "A conta pronta do PP ao XGG", "o número de pontos do seu tamanho"), 2.2),
          (page_slide(w, h, "p13.png", "Carreira por carreira", "você só segue"), 2.0),
          (page_slide(w, h, "p17.png", "Gráfico de cada ponto", "para quem prefere ver"), 1.8),
          (end_slide(w, h, fin), 3.0)]
    render(f"C1_Mostra_por_dentro_{tag}", s1, w, h, OUT)
    # 3. Coleção completa
    looks = [("01_modelo", "Biquíni cortininha"), ("05_modelo", "Top e hot pants"), ("06_modelo", "Saia pareô"),
             ("10_modelo", "Saída com franjas"), ("11_modelo", "Vestido de tela"), ("12_modelo", "Vestido longo"),
             ("16_modelo", "Cropped frente única"), ("18_modelo", "Kimono"), ("19_modelo", "Bolsa de praia"), ("20_modelo", "Chapéu bucket")]
    s3 = [(photo_slide(w, h, "01_modelo", "Sua mala de praia inteira em crochê", "biquíni, saída, vestido, bolsa e chapéu"), 2.0)]
    s3 += [(photo_slide(w, h, k, t, None), 0.75) for k, t in looks[1:]]
    s3 += [(grid_slide(w, h, [k for k, _ in looks] + ["03_modelo", "13_modelo"], "As 20 peças combinam entre si"), 2.2), (end_slide(w, h, fin), 3.0)]
    render(f"C3_Colecao_completa_{tag}", s3, w, h, OUT)
    # 4. Objeções
    s4 = [(page_slide(w, h, "p1.png", "Você deve estar pensando 3 coisas"), 2.0),
          (photo_slide(w, h, "01_produto", "1. É mensalidade?", "Não. R$ 19,90 uma vez só."), 2.6),
          (page_slide(w, h, "p11.png", "2. Serve pra iniciante?", "Se você sabe correntinha, ponto baixo e ponto alto, sim."), 2.8),
          (page_slide(w, h, "p12.png", "3. Serve no meu tamanho?", "Os moldes vão do PP ao XGG."), 2.6),
          (end_slide(w, h, ["R$ 19,90, uma vez só", "Acesso na hora no seu e-mail", "Garantia de 7 dias"]), 3.0)]
    render(f"C4_Objecoes_{tag}", s4, w, h, OUT)

if __name__ == "__main__":
    build(1080, 1920, "9x16")
    build(1080, 1350, "4x5")
    print("ok", sorted(os.listdir(OUT)))
