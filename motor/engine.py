"""Motor de posts da Casa em Fio.
Uso: python3 motor/engine.py motor/planos/AAAA-MM-DD.json
Gera em posts/AAAA-MM-DD/ os vídeos (1080x1920), carrosséis (IG 1080x1350 e TikTok 1080x1920) e stories.
Fotos em motor/assets (nome sem .jpg). Todas as fotos de pessoas/peças são ilustrativas (IA): o motor põe a etiqueta.

Tipos de item no plano ("itens"):
 ranking  : {"tipo":"ranking","nome":"P1_x","titulo":"Qual ... ","destaque":"você usaria?","itens":[["21_modelo","Bandeau com argola"],...],"cta":"Comenta o número","nota":"(eu sou do 3)","capa":"23_modelo"}
 ab       : {"tipo":"ab","nome":"P3_x","titulo":"Monta seu look","sub":"de praia de crochê","capa":"26_modelo","rodadas":[["Rodada 1: biquíni","21_modelo","25_modelo"],...],"cta":"Me conta sua combinação","ex":"ex.: A B A"}
 nota     : {"tipo":"nota","nome":"P_x","titulo":"Que nota você dá?","itens":[["10_modelo","Saída com franjas"],...],"cta":"Comenta a nota de 0 a 10"}
 carrossel: {"tipo":"carrossel","nome":"T_x","capa":"21_modelo","titulo":"5 tendências de crochê","destaque":"pra praia nesse verão","chip":"salva pra fazer depois","itens":[["21_modelo","Argolas","texto curto"],...],"fim":"Qual você vai fazer primeiro?","fim_destaque":"Comenta de 1 a 5","fim_sub":"Segue a Casa em Fio"}
 story    : {"tipo":"story","nome":"S1_x","foto":"23_modelo" ou null,"titulo":"...","destaque":"...","texto":"...","chips":["manda 1 = ...","manda 2 = ..."],"rodape":"..."}
Foco ("fo") opcional em qualquer foto: escreva "21_modelo@0.3" (0 = topo, 1 = base).
"""
import os, sys, json, subprocess
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
A = os.path.join(BASE, "assets")
def _font(*names):
    for n in names:
        if os.path.exists(n): return n
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FB = _font("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
FS = _font("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
VOZ = os.path.join(BASE, "voz")
YEL, NAVY, CREAM = (255, 212, 59), (20, 43, 61), (247, 241, 230)
W, H = 1080, 1920
F = lambda p, s: ImageFont.truetype(p, s)

def photo(key, w, h):
    name, fo = (key.split("@") + ["0.22"])[:2]
    im = Image.open(os.path.join(A, name + ".jpg")).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * float(fo))
    return im.crop((x, y, x + w, y + h))

def shade(im, top=0.45, bot=0.6):
    w, h = im.size; g = Image.new("L", (1, h))
    for y in range(h):
        t = y / h; a = top * max(0, 1 - t / 0.35) + bot * max(0, (t - 0.55) / 0.45)
        g.putpixel((0, y), int(255 * min(a, 0.85)))
    return Image.composite(Image.new("RGB", (w, h)), im, g.resize((w, h)))

def wrap(d, s, f, maxw):
    out, cur = [], ""
    for wd in s.split():
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = wd
    out.append(cur); return out

def text(im, s, y, size=92, color=(255, 255, 255), hl=False, maxw=None, font=None, stroke=6, align="c", x=60):
    if not s: return y
    d = ImageDraw.Draw(im); font = font or FB; f = F(font, size); maxw = maxw or im.width - 140
    lines = wrap(d, s, f, maxw); lh = int(size * 1.12)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f); xx = (im.width - tw) / 2 if align == "c" else x; yy = y + i * lh
        if hl:
            d.rounded_rectangle((xx - 24, yy - 6, xx + tw + 24, yy + size * 1.08), radius=18, fill=YEL)
            d.text((xx, yy), ln, font=f, fill=(17, 17, 17))
        else:
            d.text((xx, yy), ln, font=f, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return y + len(lines) * lh

def chip(im, s, y, size=54, bg=(255, 255, 255), fg=(17, 17, 17), x=None):
    d = ImageDraw.Draw(im); f = F(FB, size); tw = d.textlength(s, font=f)
    x = (im.width - tw) / 2 if x is None else x
    d.rounded_rectangle((x - 30, y - 12, x + tw + 30, y + size * 1.25), radius=size, fill=bg)
    d.text((x, y), s, font=f, fill=fg); return y + size * 1.25 + 24

def ia(im, y=250):
    return  # selo visual removido; usar o rótulo de IA da própria plataforma
    d = ImageDraw.Draw(im); f = F(FS, 24); s = "imagem ilustrativa (IA)"; tw = d.textlength(s, font=f)
    d.rounded_rectangle((36, y, 36 + tw + 24, y + 38), radius=8, fill=(0, 0, 0)); d.text((48, y + 5), s, font=f, fill=(255, 255, 255))

def badge(im, n, x, y, r=80):
    d = ImageDraw.Draw(im); d.ellipse((x - r, y - r, x + r, y + r), fill=YEL, outline=(17, 17, 17), width=6)
    f = F(FB, int(r * 1.2)); s = str(n); tw = d.textlength(s, font=f); d.text((x - tw / 2, y - r * 0.78), s, font=f, fill=(17, 17, 17))

def rounded(im, w, h, r=24):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), r, fill=255); return m

# ---------- vídeos ----------
def v_ranking(p):
    sc = []; im = shade(photo(p.get("capa", p["itens"][0][0]), W, H)); ia(im)
    y = text(im, p["titulo"], 330, 96); y = text(im, p.get("destaque", ""), y + 10, 110, hl=True)
    chip(im, p.get("cta", "comenta o número").lower(), 1520, 56); sc.append((im, 2.4))
    for i, (k, nome) in enumerate(p["itens"], 1):
        im = shade(photo(k, W, H), .35, .55); ia(im); badge(im, i, 140, 1612)
        text(im, nome, 1566, 80, align="l", x=250, maxw=800); sc.append((im, 1.7))
    n = len(p["itens"]); im = Image.new("RGB", (W, H), NAVY)
    cols = 3 if n > 4 else 2; tw = 318 if cols == 3 else 420; th = int(tw * 1.48); gap = 24
    rows = [p["itens"][i:i + cols] for i in range(0, n, cols)]; y0 = 520; idx = 1
    for r, row in enumerate(rows):
        x0 = (W - len(row) * tw - (len(row) - 1) * gap) // 2
        for c, (k, _) in enumerate(row):
            px, py = x0 + c * (tw + gap), y0 + r * (th + gap); im.paste(photo(k, tw, th), (px, py), rounded(im, tw, th))
            badge(im, idx, px + 52, py + 52, 40); idx += 1
    text(im, p.get("fim", p["titulo"]), 300, 90)
    text(im, p.get("cta", "Comenta o número"), 1560, 84, hl=True)
    text(im, p.get("nota", ""), 1700, 54, font=FS, stroke=0); sc.append((im, 2.6))
    v = [p.get("voz_intro", "intro")] + ["n%d" % i for i in range(1, n + 1)] + [p.get("voz_fim", "cta_numero")]
    return voiced(sc, v)

def _split(a, b, titulo):
    im = Image.new("RGB", (W, H), CREAM); im.paste(photo(a, W, 860), (0, 200)); im.paste(photo(b, W, 860), (0, 1080))
    d = ImageDraw.Draw(im); d.rectangle((0, 1056, W, 1084), fill=CREAM)
    chip(im, "A", 230, 70, bg=YEL, x=60); chip(im, "B", 1110, 70, bg=YEL, x=60); ia(im, 1820)
    d.rectangle((0, 0, W, 200), fill=NAVY); f = F(FB, 70); tw = d.textlength(titulo, font=f); d.text(((W - tw) / 2, 62), titulo, font=f, fill=(255, 255, 255))
    oc = F(FB, 64); s = "A ou B?"; tw = d.textlength(s, font=oc)
    d.rounded_rectangle(((W - tw) / 2 - 40, 1010, (W + tw) / 2 + 40, 1130), radius=60, fill=(17, 17, 17)); d.text(((W - tw) / 2, 1030), s, font=oc, fill=YEL)
    return im

def v_ab(p):
    sc = []; im = shade(photo(p["capa"], W, H)); ia(im)
    y = text(im, p["titulo"], 560, 116, hl=True); text(im, p.get("sub", ""), y + 10, 100)
    chip(im, "escolhe A ou B em cada rodada", 1500, 50); sc.append((im, 2.4))
    for t, a, b in p["rodadas"]: sc.append((_split(a, b, t), 2.6))
    im = Image.new("RGB", (W, H), NAVY); y = text(im, p.get("cta", "Me conta sua combinação"), 640, 96)
    y = text(im, p.get("ex", "ex.: A B A"), y + 30, 110, hl=True); text(im, "Comenta aqui embaixo", y + 120, 70)
    text(im, p.get("rodape", "Segue pra ver mais modelos"), 1560, 50, font=FS, stroke=0); sc.append((im, 2.6))
    return voiced(sc, ["ab_intro"] + ["r%d" % i for i in range(1, len(p["rodadas"]) + 1)] + ["ab_cta"])

def v_nota(p):
    sc = []; k0 = p.get("capa", p["itens"][0][0]); im = shade(photo(k0, W, H)); ia(im)
    y = text(im, p["titulo"], 420, 104); text(im, p.get("destaque", "de 0 a 10"), y + 10, 110, hl=True); sc.append((im, 2.2))
    for k, nome in p["itens"]:
        im = shade(photo(k, W, H), .35, .55); ia(im); text(im, nome, 1480, 80); chip(im, "nota de 0 a 10?", 1640, 56, bg=YEL); sc.append((im, 2.2))
    im = Image.new("RGB", (W, H), NAVY); y = text(im, p.get("cta", "Comenta a nota de cada uma"), 700, 96)
    text(im, p.get("ex", "ex.: 10, 8, 9"), y + 30, 110, hl=True); text(im, p.get("rodape", "Segue a Casa em Fio pra ver mais"), 1560, 50, font=FS, stroke=0)
    sc.append((im, 2.6))
    return voiced(sc, ["nota_intro"] + ["nota_item"] * len(p["itens"]) + ["nota_cta"])

def dur(p):
    try: return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
    except Exception: return 0.0

def voiced(sc, voices):
    """voices: lista com o nome do clipe (motor/voz/<nome>.mp3) para cada cena, ou None."""
    out = []
    for (im, d), v in zip(sc, voices):
        f = os.path.join(VOZ, v + ".mp3") if v else None
        if f and os.path.exists(f): d = max(d, dur(f) + 0.45)
        else: f = None
        out.append((im, d, f))
    return out

def encode(sc, out):
    sc = [x if len(x) == 3 else (x[0], x[1], None) for x in sc]
    tmp = out + "_tmp"; os.makedirs(tmp, exist_ok=True); lst = []
    for i, (im, dd, _) in enumerate(sc):
        pth = f"{tmp}/s{i}.png"; im.save(pth); c = f"{tmp}/c{i}.mp4"
        vf = "format=yuv420p,loop=-1:1,trim=duration=%.2f,setpts=PTS-STARTPTS" % dd
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", pth, "-vf", vf, "-r", "30", "-c:v", "libx264", "-crf", "20",
                        "-preset", "veryfast", "-pix_fmt", "yuv420p", c + ".t.mp4"], check=True); os.rename(c + ".t.mp4", c); lst.append(c)
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{c}'\n" for c in lst)); tot = sum(x[1] for x in sc)
    ins = ["-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-stream_loop", "-1", "-i", os.path.join(BASE, "music.mp3")]
    vs, t, k = [], 0.0, 2
    for im, dd, f in sc:
        if f: ins += ["-i", f]; vs.append((k, int((t + 0.12) * 1000))); k += 1
        t += dd
    mv = 0.12 if vs else 0.35
    fc = f"[1:a]volume={mv},atrim=0:{tot:.2f},afade=t=out:st={tot-1:.2f}:d=1[m]"
    for j, (idx, ms) in enumerate(vs): fc += f";[{idx}:a]adelay={ms}|{ms},volume=1.6[v{j}]"
    fc += ";[m]" + "".join(f"[v{j}]" for j in range(len(vs))) + f"amix=inputs={len(vs)+1}:duration=first:normalize=0[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-t", f"{tot:.2f}", "-movflags", "+faststart", out + ".mp4"], check=True)
    subprocess.run(["rm", "-rf", tmp])

# ---------- carrossel ----------
def carrossel(p, w, h, out):
    big = h > 1500; pages = []
    im = shade(photo(p["capa"], w, h), .5, .5); ia(im, 40)
    y = text(im, p["titulo"], int(h * .3), 96 if big else 86); y = text(im, p.get("destaque", ""), y + 6, 96 if big else 86, hl=True)
    if p.get("chip"): chip(im, p["chip"], int(h * .8), 50)
    pages.append(im)
    for i, (k, t, sub) in enumerate(p["itens"], 1):
        im = shade(photo(k, w, h), .25, .72); ia(im, 40); by = h - (430 if big else 390)
        badge(im, i, 120, by + 45, 64); y = text(im, t, by, 84, align="l", x=210, maxw=w - 250)
        text(im, sub, y + 12, 46, font=FS, stroke=3, align="l", x=80, maxw=w - 160); pages.append(im)
    im = Image.new("RGB", (w, h), NAVY); y = text(im, p.get("fim", ""), int(h * .3), 92)
    y = text(im, p.get("fim_destaque", ""), y + 30, 96, hl=True); text(im, p.get("fim_sub", "Segue a Casa em Fio"), y + 120, 48, font=FS, stroke=0)
    pages.append(im)
    for i, pg in enumerate(pages, 1): pg.save(f"{out}_{i:02d}.jpg", quality=90)
    return len(pages)

# ---------- story ----------
def story(p, out):
    if p.get("foto") == "vo_fiinha":
        im = Image.new("RGB", (W, H), CREAM); v = photo("vo_fiinha@0.3", 820, 820)
        m = Image.new("L", (820, 820), 0); ImageDraw.Draw(m).ellipse((0, 0, 820, 820), fill=255); im.paste(v, (130, 300), m)
        y = text(im, p.get("titulo", ""), 1180, 110, color=NAVY, stroke=0); text(im, p.get("texto", ""), y + 10, 60, color=NAVY, stroke=0, font=FS)
        text(im, "Vó Fiinha · personagem virtual (imagem de IA)", 1780, 32, color=(90, 90, 90), stroke=0, font=FS)
    elif p.get("foto"):
        im = shade(photo(p["foto"], W, H), .5, .6); ia(im)
        y = text(im, p.get("destaque", ""), 600, 100, hl=True); y = text(im, p.get("titulo", ""), y + 20, 90); text(im, p.get("texto", ""), y + 20, 70)
    else:
        im = Image.new("RGB", (W, H), NAVY); y = text(im, p.get("destaque", ""), 520, 80, color=YEL, stroke=0)
        y = text(im, p.get("titulo", ""), y + 20, 100); y += 100
        for i, c in enumerate(p.get("chips", [])): y = chip(im, c, y + 20, 58, bg=YEL if i % 2 else (255, 255, 255))
        text(im, p.get("rodape", "responde aqui embaixo, eu leio todas"), 1600, 46, font=FS, stroke=0)
    im.save(out + ".jpg", quality=90)

def run(plan_path):
    P = json.load(open(plan_path)); day = P["data"]; out = os.path.join(ROOT, "posts", day); os.makedirs(out, exist_ok=True)
    for it in P["itens"]:
        o = os.path.join(out, it["nome"]); t = it["tipo"]
        if t == "ranking": encode(v_ranking(it), o)
        elif t == "ab": encode(v_ab(it), o)
        elif t == "nota": encode(v_nota(it), o)
        elif t == "carrossel": carrossel(it, 1080, 1350, o + "_ig"); carrossel(it, 1080, 1920, o + "_tt")
        elif t == "story": story(it, o)
        print("ok", it["nome"])

if __name__ == "__main__":
    run(sys.argv[1])
