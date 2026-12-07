# Gerador do post estático diário "Notícia do setor" · @engtafarelsa
# Uso: python3 post_noticia.py spec.json saida.jpg
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1080, 1350
X0 = 80; MW = W - 160
CREME = (243, 235, 221); LAR = (235, 90, 36); GRA = (46, 46, 44); QUIET = (200, 192, 180)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Montserrat.ttf')

def font(sz, w='Black'):
    f = ImageFont.truetype(FONT, sz); f.set_variation_by_name(w); return f

def wrap(d, text, f, maxw):
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def para(d, xy, text, f, fill, maxw, lh=1.18):
    x, y = xy
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * lh)
    return y

def fit(d, text, maxfs, maxw, w='Black'):
    fs = maxfs
    while fs > 30 and d.textlength(text, font=font(fs, w)) > maxw: fs -= 2
    return fs

def tag(d, x, y, t, bg=LAR, fg=CREME, sz=28):
    f = font(sz, 'Black'); tw = d.textlength(t, font=f)
    d.rounded_rectangle([x, y, x + tw + 44, y + sz + 30], radius=12, fill=bg)
    d.text((x + 22, y + (sz + 30) / 2), t, font=f, fill=fg, anchor='lm')

def rounded(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=r, fill=255)
    im = im.convert('RGBA'); im.putalpha(m); return im

def shadow(img, box, r=24):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 8, y0 + 16, x1 + 8, y1 + 16], radius=r, fill=(0, 0, 0, 160))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))

def photo_top(img, path, h=760, dark=0.55):
    ph = Image.open(path).convert('RGB')
    s = max(W / ph.width, h / ph.height)
    ph = ph.resize((int(ph.width * s) + 1, int(ph.height * s) + 1), Image.LANCZOS)
    x = (ph.width - W) // 2; y = (ph.height - h) // 2
    ph = ph.crop((x, y, x + W, y + h))
    ph = Image.blend(ph, Image.new('RGB', ph.size, GRA), 1 - dark) if dark < 1 else ph
    ph = ph.convert('RGBA')
    a = np.ones((h, W), float); a[h - 320:, :] = np.linspace(1, 0, 320)[:, None]
    ph.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    img.alpha_composite(ph, (0, 0))

def news_card(d, img, y, s):
    cx0, cx1 = X0, W - X0
    hf = font(48, 'Bold')
    lines = wrap(d, s['manchete_original'], hf, cx1 - cx0 - 80)
    h = 60 + 40 + len(lines) * int(48 * 1.2) + 70
    shadow(img, (cx0, y, cx1, y + h))
    d.rounded_rectangle([cx0, y, cx1, y + h], radius=24, fill=(255, 255, 255))
    d.text((cx0 + 40, y + 50), (s['veiculo'] + ' · ' + s['data']).upper(), font=font(26, 'Bold'), fill=(110, 106, 100), anchor='lm')
    d.rectangle([cx0 + 40, y + 78, cx0 + 120, y + 84], fill=LAR)
    yy = y + 105
    for ln in lines:
        d.text((cx0 + 40, yy), ln, font=hf, fill=(28, 28, 26)); yy += int(48 * 1.2)
    return y + h

def render(s, out):
    img = Image.new('RGBA', (W, H), GRA + (255,))
    if s.get('foto'): photo_top(img, s['foto'])
    d = ImageDraw.Draw(img)
    tag(d, X0, 70, s.get('etiqueta', 'NOTÍCIA DO SETOR'))
    y = 190
    if s.get('print'):
        pr = Image.open(s['print']).convert('RGB')
        if s.get('print_crop'): pr = pr.crop(tuple(s['print_crop']))
        cw = s.get('print_w', 600); ph = int(pr.height * cw / pr.width)
        maxh = s.get('print_maxh', 600)
        if ph > maxh: cw = int(cw * maxh / ph); ph = maxh
        pr = pr.resize((cw, ph), Image.LANCZOS)
        shadow(img, (X0, y, X0 + cw, y + ph))
        img.alpha_composite(rounded(pr, 24), (X0, y))
        d = ImageDraw.Draw(img)
        y = y + ph + 45
    else:
        y = news_card(d, img, 230 if not s.get('foto') else 330, s) + 50
    fs = fit(d, s['titulo'], 76, MW)
    for ln in wrap(d, s['titulo'], font(fs), MW):
        d.text((X0, y), ln, font=font(fs), fill=LAR); y += int(fs * 1.1)
    fs2 = fit(d, s['pergunta'], 54, MW)
    for ln in wrap(d, s['pergunta'], font(fs2), MW):
        d.text((X0, y), ln, font=font(fs2), fill=CREME); y += int(fs2 * 1.12)
    if s.get('apoio'):
        y = para(d, (X0, y + 12), s['apoio'], font(32, 'SemiBold'), QUIET, MW)
    y += 22
    d.rounded_rectangle([X0, y, W - X0, y + 120], radius=26, fill=LAR)
    fs3 = fit(d, s['licao'], 42, MW - 60)
    d.text((W / 2, y + 42), s['licao'], font=font(fs3), fill=CREME, anchor='mm')
    d.text((W / 2, y + 90), s.get('cta', 'Comenta ÁGUA'), font=font(34, 'Bold'), fill=GRA, anchor='mm')
    fim = y + 120
    d.text((X0, H - 115), 'Não é mágica, é manejo. Água boa dá lucro.', font=font(32), fill=CREME)
    d.text((X0, H - 65), '@engtafarelsa', font=font(30, 'Bold'), fill=QUIET)
    d.text((W - X0, H - 63), 'Fonte: ' + s['veiculo'] + ', ' + s['data'], font=font(24, 'SemiBold'), fill=QUIET, anchor='ra')
    img.convert('RGB').save(out, quality=94)
    print('fim do conteúdo em y =', fim, '(limite 1215)', 'OK' if fim <= 1215 else 'SOBREPÕE O RODAPÉ: encurte o texto')

if __name__ == '__main__':
    render(json.load(open(sys.argv[1])), sys.argv[2])
