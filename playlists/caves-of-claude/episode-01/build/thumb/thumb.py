import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
H_ = __file__.rsplit('/', 1)[0]; W, H = 2560, 1440
MONO, MONOB, SERIF = sys.argv[1], sys.argv[2], '/usr/share/fonts/gsfonts/C059-Roman.otf'
F = lambda p, s: ImageFont.truetype(p, s)

def pixel(path, box, cell, up, thr=60):
    """Resample a captured tile to its true pixel grid, drop the background, upscale crisply."""
    im = Image.open(path).convert('RGB'); a = np.asarray(im.crop(box)).astype(int); bg = np.median(np.asarray(im.crop((box[0] - 40, box[1], box[0] - 10, box[3]))).reshape(-1, 3), 0)
    nx, ny = round(a.shape[1] / cell), round(a.shape[0] / cell); out = np.zeros((ny, nx, 4), np.uint8)
    for j in range(ny):
        for i in range(nx):
            y, x = int((j + .5) * cell), int((i + .5) * cell); c = np.median(a[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0)
            if np.abs(c - bg).sum() > thr: out[j, i] = (*c.astype(np.uint8), 255)
    return Image.fromarray(out).resize((nx * up, ny * up), Image.NEAREST)

# --- background: official key art, graded
bg = Image.open(H_ + '/hero.jpg').convert('RGB'); bg = bg.crop((250, 0, 250 + 1102, 620)).resize((W, H), Image.LANCZOS)
bg = ImageEnhance.Brightness(bg).enhance(1.35); bg = ImageEnhance.Contrast(bg).enhance(1.15); bg = ImageEnhance.Color(bg).enhance(1.25)
g = np.linspace(0, 1, W)[None, :]; shade = (1 - 0.72 * np.clip((g - 0.30) / 0.22, 0, 1)); vig = 1 - 0.28 * (np.abs(np.linspace(-1, 1, H))[:, None] ** 2.2)
bg = Image.fromarray((np.asarray(bg).astype(np.float32) * (shade * vig)[:, :, None]).clip(0, 255).astype(np.uint8)).convert('RGBA')

# --- panel in the game's own UI style
PX, PY, PW, PH = 1110, 90, 1340, 1260
pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pan)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((PX + 16, PY + 28, PX + PW + 16, PY + PH + 28), fill=(0, 0, 0, 200)); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
d.rectangle((PX, PY, PX + PW, PY + PH), fill=(9, 34, 34, 244))
TEAL = (86, 142, 140, 255); d.rectangle((PX, PY, PX + PW, PY + PH), outline=TEAL, width=6); d.rectangle((PX + 18, PY + 18, PX + PW - 18, PY + PH - 18), outline=(48, 92, 92, 255), width=3)
YEL = (207, 192, 65, 255); WHT = (236, 240, 236, 255); DIMW = (150, 176, 172, 255); CY = (119, 191, 207, 255); RED = (216, 76, 44, 255)
x0 = PX + 110
d.text((x0, PY + 80), 'character creation', font=F(MONO, 46), fill=YEL); d.text((x0 + 545, PY + 80), ':build summary:', font=F(MONO, 46), fill=(74, 150, 160, 255))
d.text((x0 - 6, PY + 220), 'Claude', font=F(SERIF, 260), fill=WHT)
sp = Image.open(H_ + '/spark.png').convert('RGBA'); a = np.asarray(sp).astype(int); al = np.clip((765 - a[:, :, :3].sum(2)) * 3, 0, 255) * (a[:, :, 3] / 255)
sp = Image.fromarray(np.dstack([np.full(al.shape, 217), np.full(al.shape, 119), np.full(al.shape, 87), al]).astype(np.uint8)).resize((640, 640), Image.LANCZOS)
ss = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ss.paste((0, 0, 0, 230), (235 + 10, 215 + 18), sp.split()[3]); bg.alpha_composite(ss.filter(ImageFilter.GaussianBlur(26))); bg.alpha_composite(sp, (235, 215))
spr = pixel(H_ + '/src_110.png', (1675, 1076, 1739, 1172), 4.0, 9); pan.alpha_composite(spr, (PX + PW - 120 - spr.size[0], PY + 232))
d.text((x0, PY + 490), 'Mutated Human Scholar', font=F(MONO, 60), fill=CY)
# header rule: ├──── Mutations ────┤
y = PY + 622; lab = 'Mutations'; f = F(MONO, 54); tw = d.textlength(lab, font=f); xr = PX + PW - 110
d.line((x0, y + 34, x0 + 250, y + 34), fill=TEAL, width=4); d.line((x0 + 250 + tw + 60, y + 34, xr, y + 34), fill=TEAL, width=4)
d.line((x0, y + 10, x0, y + 58), fill=TEAL, width=4); d.line((xr, y + 10, xr, y + 58), fill=TEAL, width=4); d.text((x0 + 280, y), lab, font=f, fill=YEL)
rows = [('src_63.5.png', (1550, 596, 1676, 782), 'Telepathy', WHT, None), ('src_60.png', (1551, 596, 1676, 774), 'Temporal Fugue', WHT, None), ('src_69.5.png', (1551, 596, 1676, 782), 'Amnesia', WHT, '(D)')]
for i, (p, box, name, col, tag) in enumerate(rows):
    yy = PY + 722 + i * 162; ic = pixel(H_ + '/' + p, box, 125 / 16, 6)
    if tag: d.rectangle((x0 - 40, yy - 14, PX + PW - 70, yy + 142), fill=(26, 78, 78, 255)); d.text((x0 - 18, yy + 14), '>', font=F(MONOB, 80), fill=YEL)
    pan.alpha_composite(ic, (x0 + 64, yy + (128 - ic.size[1]) // 2))
    f = F(MONOB if tag else MONO, 90); d.text((x0 + 204, yy + 8), name, font=f, fill=col)
    if tag:
        tx = x0 + 204 + d.textlength(name + ' ', font=f); d.text((tx, yy + 8), '(', font=f, fill=col); d.text((tx + d.textlength('(', font=f), yy + 8), 'D', font=f, fill=RED); d.text((tx + d.textlength('(D', font=f), yy + 8), ')', font=f, fill=col)
bg.alpha_composite(pan)

# --- game logo, bottom-left on the art
lg = Image.open(H_ + '/logo.png').convert('RGBA'); bb = lg.getbbox(); lg = lg.crop(bb); lw = 760; lg = lg.resize((lw, round(lg.size[1] * lw / lg.size[0])), Image.LANCZOS)
ls = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ls.paste((0, 0, 0, 255), (150 + 6, H - 150 - lg.size[1] + 10), lg.split()[3]); bg.alpha_composite(ls.filter(ImageFilter.GaussianBlur(18)))
bg.alpha_composite(lg, (150, H - 150 - lg.size[1]))
bg.convert('RGB').save(sys.argv[3] + '_2x.png'); bg.convert('RGB').resize((1280, 720), Image.LANCZOS).save(sys.argv[3] + '.png')
bg.convert('RGB').resize((320, 180), Image.LANCZOS).save(sys.argv[3] + '_small.png')
