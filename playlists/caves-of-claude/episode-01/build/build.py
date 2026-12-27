import glob
#!/usr/bin/env python3
"""Build the Opensky-plays-Qud video from the recording + voiceover.
Usage: build.py stills | clips | audio | final | all   (stages are cached; delete build/work to redo)"""
import os, re, sys, csv, json, subprocess, hashlib, math, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser('~/Movies/2026-12-26 12-59-36.mp4')
VO = os.path.expanduser('~/Downloads/CoQ.aac')
WORK = os.path.join(HERE, 'work'); os.makedirs(WORK, exist_ok=True)
for d in ('frames', 'stills', 'segs', 'ov', 'aud'): os.makedirs(os.path.join(WORK, d), exist_ok=True)
OUT = os.path.join(os.path.dirname(HERE), 'claude-plays-qud-roughcut.mp4')
W, H, FPS = 2560, 1440, 30
WIN = (18, 92, 3376, 2026)           # game window inside the 3412x2134 recording
BG = (8, 28, 27)
LOGR = (2532, 130, 880, 1815)        # message log region (native)
FB = '/usr/share/fonts/noto/NotoSans-Bold.ttf'; FR = '/usr/share/fonts/noto/NotoSans-Regular.ttf'
FX = '/usr/share/fonts/noto/NotoSans-ExtraBold.ttf'
YEL = (255, 205, 70); BLU = (120, 190, 255)
WARN = []

def run(cmd, **kw): return subprocess.run(cmd, check=True, **kw)
def font(p, s): return ImageFont.truetype(p, s)

# ---------- frames / OCR ----------
def frame(t):
    p = f'{WORK}/frames/{t:09.2f}.png'
    if not os.path.exists(p):
        run(['ffmpeg', '-v', 'error', '-ss', f'{t}', '-i', SRC, '-frames:v', '1', '-update', '1', '-y', p])
    return Image.open(p).convert('RGB')

def ocr_lines(img, scale=1.0, negate=True):
    g = img.convert('L')
    if negate: g = Image.eval(g, lambda v: 255 - v)
    if scale != 1.0: g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    tmp = f'{WORK}/ocr_tmp.png'; g.save(tmp)
    out = subprocess.run(['tesseract', tmp, '-', '--psm', '6', 'tsv'], capture_output=True, text=True).stdout
    lines = {}
    for row in out.split('\n')[1:]:
        c = row.split('\t')
        if len(c) < 12 or not c[11].strip(): continue
        k = (c[2], c[3], c[4]); x, y, w, h = [int(v) / scale for v in c[6:10]]
        L = lines.setdefault(k, {'t': [], 'x0': x, 'y0': y, 'x1': x + w, 'y1': y + h})
        L['t'].append(c[11]); L['x0'] = min(L['x0'], x); L['y0'] = min(L['y0'], y)
        L['x1'] = max(L['x1'], x + w); L['y1'] = max(L['y1'], y + h)
    res = [dict(text=' '.join(L['t']).replace('|', 'I'), box=(L['x0'], L['y0'], L['x1'], L['y1'])) for L in lines.values()]
    res.sort(key=lambda l: l['box'][1]); return res

def panel_box(fr):
    """Find the Opensky panel (navy box) in a native frame."""
    x0, y0, x1, y1 = 1200, 40, 2250, 1500
    a = np.asarray(fr.crop((x0, y0, x1, y1))).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r < 75) & (g < 95) & (b > 60) & (b < 150) & (b > r + 28) & (b > g + 14)
    rows = m.mean(1) > 0.16
    runs = []; s = None
    for i, v in enumerate(list(rows) + [False]):
        if v and s is None: s = i
        if not v and s is not None: runs.append([s, i]); s = None
    merged = []
    for r_ in runs:
        if merged and r_[0] - merged[-1][1] <= 40: merged[-1][1] = r_[1]
        else: merged.append(r_)
    best = max(merged, key=lambda r_: r_[1] - r_[0]) if merged else (0, 0)
    if best[1] - best[0] < 60: return None
    cols = m[best[0]:best[1]].mean(0) > 0.45
    xs = np.where(cols)[0]
    if len(xs) < 100: return None
    p = 14
    return (x0 + xs[0] - p, y0 + best[0] - p, x0 + xs[-1] + p, y0 + best[1] + p)

# ---------- still composition ----------
def base_img(fr, view=None):
    if view:
        x, y, w, h = view
        return fr.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS)
    im = Image.new('RGB', (W, H), BG)
    x, y, w, h = WIN
    im.paste(fr.crop((x, y, x + w, y + h)).resize((2400, H), Image.LANCZOS), (80, 0))
    return im

def tag(draw, xy, text, color, size=30):
    f = font(FX, size); tw = draw.textlength(text, font=f)
    x, y = xy; draw.rounded_rectangle((x, y, x + tw + 28, y + size + 18), 8, fill=color)
    draw.text((x + 14, y + 5), text, font=f, fill=(10, 14, 20))

def paste_inset(im, crop, scale, pos, color, label, hl=()):
    cw, ch = int(crop.width * scale), int(crop.height * scale)
    c = crop.resize((cw, ch), Image.LANCZOS).convert('RGBA')
    if hl:
        ov = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for (a, b, e, f_) in hl:
            d.rounded_rectangle((a * scale - 8, b * scale - 5, e * scale + 8, f_ * scale + 5), 8, fill=YEL + (72,))
        c = Image.alpha_composite(c, ov)
    x, y = pos
    if x is None: x = (W - cw) // 2
    if y is None: y = (H - ch) // 2
    sh = Image.new('RGBA', (cw + 80, ch + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 20, cw + 60, ch + 60), 18, fill=(0, 0, 0, 200))
    im.paste(sh.filter(ImageFilter.GaussianBlur(18)), (x - 40, y - 30), sh.filter(ImageFilter.GaussianBlur(18)))
    im.paste(c.convert('RGB'), (x, y))
    d = ImageDraw.Draw(im); d.rectangle((x - 4, y - 4, x + cw + 3, y + ch + 3), outline=color, width=4)
    if label: tag(d, (x - 4, y - 56), label, color)
    return im

def still(t, view=None, log=None, panel=None, rect=None, dim=0.5, label=None, rpos=(None, None), rscale=None, key=None):
    spec = json.dumps([t, view, log, panel, rect, dim, label, rpos, rscale], sort_keys=True)
    p = f'{WORK}/stills/{hashlib.md5(spec.encode()).hexdigest()[:12]}.png'
    if os.path.exists(p): return p
    fr = frame(t); im = base_img(fr, view)
    def dimmed(im):
        return Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), dim)
    if log is not None:
        x, y, w, h = LOGR; crop = fr.crop((x, y, x + w, y + h)); lines = ocr_lines(crop)
        idx = []
        for pat in log:
            hit = [i for i, l in enumerate(lines) if re.search(pat, l['text'], re.I)]
            if hit: idx.append(hit[-1])
            else: WARN.append(f'log pattern not found t={t}: {pat}')
        if idx:
            a, b = min(idx), max(idx)
            ST = r'\s*[:;.]{1,2}[:;]'
            while a > 0 and not re.match(ST, lines[a]['text']) and lines[a]['box'][1] - lines[a - 1]['box'][3] < 30: a -= 1
            while b + 1 < len(lines) and not re.match(r'\s*[:;.]{1,2}[:;]', lines[b + 1]['text']) and lines[b + 1]['box'][1] - lines[b]['box'][3] < 30: b += 1
            y0 = max(0, int(lines[a]['box'][1]) - 12); y1 = min(h, int(lines[b]['box'][3]) + 12)
            c = crop.crop((0, y0, w, y1)); sc = min(2.6, 2300 / w, 950 / (y1 - y0))
            im = dimmed(im)
            im = paste_inset(im, c, sc, (None, H - int((y1 - y0) * sc) - 90), YEL, label or 'GAME LOG')
    if panel is not None:
        bx = panel_box(fr)
        if not bx: WARN.append(f'panel not found t={t}')
        else:
            crop = fr.crop(bx); hl = []
            if panel:
                lines = ocr_lines(crop, scale=1.5)
                for pat in panel:
                    hit = [l for l in lines if re.search(pat, l['text'], re.I)]
                    if hit: hl.append(hit[0]['box'])
                    else: WARN.append(f'panel pattern not found t={t}: {pat}')
            sc = min(2.0, 1240 / crop.height, 1500 / crop.width)
            im = dimmed(im)
            im = paste_inset(im, crop, sc, (None, max(100, (H - int(crop.height * sc)) // 2 + 20)), BLU, label or 'OPENSKY  ·  Claude Opus 5.6', hl)
    if rect is not None:
        x, y, w, h = rect; c = fr.crop((x, y, x + w, y + h)); sc = rscale or min(2.2, 2300 / w, 1000 / h)
        im = paste_inset(im, c, sc, rpos, YEL, label)
    im.save(p); return p

def card(lines, bg_t=None, dim=0.72):
    spec = json.dumps([lines, bg_t, dim]); p = f'{WORK}/stills/card_{hashlib.md5(spec.encode()).hexdigest()[:10]}.png'
    if os.path.exists(p): return p
    im = base_img(frame(bg_t)) if bg_t is not None else Image.new('RGB', (W, H), BG)
    im = Image.blend(im.filter(ImageFilter.GaussianBlur(6)), Image.new('RGB', im.size, (0, 0, 0)), dim)
    d = ImageDraw.Draw(im); total = sum(s + int(s * 0.45) for _, s, _, _ in lines); y = (H - total) // 2
    for text, size, fnt, col in lines:
        f = font(fnt, size); tw = d.textlength(text, font=f)
        d.text(((W - tw) // 2, y), text, font=f, fill=col); y += size + int(size * 0.45)
    im.save(p); return p

def overlay_png(speed=None, caption=None):
    """Transparent full-canvas overlay with a speed pill and/or a ME caption."""
    if not speed and not caption: return None
    spec = json.dumps([speed, caption]); p = f'{WORK}/ov/{hashlib.md5(spec.encode()).hexdigest()[:12]}.png'
    if os.path.exists(p): return p
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if speed:
        f = font(FX, 30); txt = f'{speed}× SPEED'; tw = d.textlength(txt, font=f)
        x = W - 80 - tw - 60; y = 150
        d.rounded_rectangle((x, y, x + tw + 36, y + 52), 10, fill=(0, 0, 0, 190)); d.text((x + 18, y + 6), txt, font=f, fill=(255, 255, 255, 255))
    if caption:
        f = font(FB, 46); words = caption.split(); rows = ['']
        for w_ in words:
            if d.textlength(rows[-1] + ' ' + w_, font=f) > 1900: rows.append(w_)
            else: rows[-1] = (rows[-1] + ' ' + w_).strip()
        bw = max(d.textlength(r, font=f) for r in rows) + 80; bh = len(rows) * 64 + 44
        x = (W - bw) // 2; y = H - bh - 130
        d.rounded_rectangle((x, y, x + bw, y + bh), 16, fill=(0, 0, 0, 215), outline=YEL + (255,), width=3)
        tf = font(FX, 28); d.rounded_rectangle((x + 24, y - 24, x + 104, y + 20), 8, fill=YEL + (255,)); d.text((x + 40, y - 22), 'ME', font=tf, fill=(10, 14, 20, 255))
        for i, r in enumerate(rows): d.text((x + 40, y + 24 + i * 64), r, font=f, fill=(255, 255, 255, 255))
    im.save(p); return p

# ---------- shots ----------
def C(a, b, view=None, cap=None, fx=None): return dict(k='c', a=a, b=b, view=view, cap=cap, fx=fx)
SCV = (60, 200, 2400, 1350)
TRAILER = glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/../Caves of Qud 1.0 - Official Announcement Trailer*')[0]
def SC(a, d=1.7): return dict(C(a, a + d, view=(0, 0, 1920, 1080), fx='trailer'), src=TRAILER)
def Hs(t, **kw): return dict(k='h', t=t, kw=kw)
def K(path): return dict(k='img', path=path)
MUT_VIEW = (480, 480, 2520, 1418)
def MUT(t, h=330): return Hs(t, view=MUT_VIEW, rect=(1490, 505, 1130, h), rpos=(1010, 600), rscale=1.3)

ENC = ['-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '20', '-b:v', '0', '-g', '60', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-video_track_timescale', '30000', '-an']

FADE = 0.45
def render(shot, frames, name):
    out = f'{WORK}/segs/{name}.mp4'
    spec = json.dumps([shot, frames], sort_keys=True, default=str); sp = out + '.json'
    if os.path.exists(out) and os.path.exists(sp) and open(sp).read() == spec: return out
    dur = frames / FPS; fl = min(FADE, dur / 2); fd = ''
    if shot.get('fi'): fd += f',fade=t=in:st=0:d={fl:.3f}'
    if shot.get('fo'): fd += f',fade=t=out:st={dur - fl:.3f}:d={fl:.3f}'
    layers = []
    if shot['k'] in ('h', 'img'):
        png = shot['path'] if shot['k'] == 'img' else still(shot['t'], **shot['kw'])
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', png]; vf = 'null'
    else:
        a, b = shot['a'], shot['b']; sp_ = (b - a) / dur
        vf = (f"crop={shot['view'][2]}:{shot['view'][3]}:{shot['view'][0]}:{shot['view'][1]},scale={W}:{H}:flags=lanczos" if shot['view']
              else f"crop={WIN[2]}:{WIN[3]}:{WIN[0]}:{WIN[1]},scale=2400:{H}:flags=bicubic,pad={W}:{H}:80:0:color=0x{BG[0]:02x}{BG[1]:02x}{BG[2]:02x}")
        vf = f"setpts=(PTS-STARTPTS)/{sp_:.6f},fps={FPS}," + vf
        if shot.get('fx'): vf += ',gblur=sigma=3,lutrgb=r=val*0.7:g=val*0.7:b=val*0.7'
        ov = overlay_png(speed=(round(sp_) if sp_ >= 1.75 and not shot.get('fx') else None), caption=shot.get('cap'))
        cmd = ['ffmpeg', '-v', 'error', '-y'] + ([] if shot.get('src') else ['-hwaccel', 'cuda']) + ['-ss', f'{a}', '-t', f'{b - a}', '-i', shot.get('src', SRC)]
        if ov: layers.append((ov, None, None))
    layers += [tuple(g) for g in shot.get('gfx', [])]
    fc = f'[0:v]{vf}[b0]'
    for i, (png, ls, le) in enumerate(layers):
        cmd += ['-loop', '1', '-framerate', str(FPS), '-i', png]
        if ls is None: fc += f';[b{i}][{i + 1}:v]overlay=0:0[b{i + 1}]'
        else:
            pre = f'[{i + 1}:v]format=rgba' + (f',fade=t=in:st={ls:.3f}:d=0.16:alpha=1' if ls > 0.01 else '') + f'[g{i}]'
            fc += f";{pre};[b{i}][g{i}]overlay=0:0:enable='between(t,{ls:.3f},{le:.3f})'[b{i + 1}]"
    fc += f';[b{len(layers)}]' + ('null' + fd if fd else 'null') + '[o]'
    run(cmd + ['-filter_complex', fc.replace('null,', ''), '-map', '[o]', '-frames:v', str(frames)] + ENC + [out])
    open(sp, 'w').write(spec); return out

# ---------- on-screen graphics ----------
GFXV = 'v1'; ASSETS = os.path.dirname(os.path.abspath(__file__)) + '/assets'
def _card(im, img, xy, border=0, bcol=(255, 255, 255, 255), radius=0):
    from PIL import ImageFilter
    x, y = xy; w, h = img.size; b = border
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x - b + 10, y - b + 18, x + w + b + 10, y + h + b + 18), radius + b, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    if b: ImageDraw.Draw(im).rounded_rectangle((x - b, y - b, x + w + b, y + h + b), radius + b, fill=bcol)
    im.paste(img.convert('RGB'), (x, y))
def _tr(t, box, size):
    p = f'{WORK}/frames/tr_{t}.png'
    if not os.path.exists(p): run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', TRAILER, '-frames:v', '1', '-update', '1', p])
    return Image.open(p).convert('RGB').crop((box[0], box[1], box[0] + box[2], box[1] + box[3])).resize(size, Image.LANCZOS)
def _art(im, n, t, box, label):
    x = 130 + n * 780; y = 300; _card(im, _tr(t, box, (740, 740)), (x, y), border=6, bcol=YEL + (255,))
    d = ImageDraw.Draw(im); f = font(FX, 44); rows = label.split('|')
    for i, r in enumerate(rows): d.text((x + 370 - d.textlength(r, font=f) / 2, y + 772 + i * 56), r, font=f, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
def gfx_png(key):
    p = f'{WORK}/ov/gfx_{key}_{GFXV}.png'
    if os.path.exists(p): return p
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); A = lambda n: Image.open(f'{ASSETS}/{n}.png').convert('RGB')
    if key.startswith('dim'): im = Image.new('RGBA', (W, H), (0, 0, 0, int(key[3:] or 150)))
    elif key in ('steam', 'steam_hl'):
        sc = 1150 / 857; a = A(9).resize((round(589 * sc), 1150), Image.LANCZOS); x, y = 1640, 145
        if key == 'steam': _card(im, a, (x, y), border=3, bcol=(90, 120, 150, 255))
        else:
            r = (x + 205 * sc, y + 505 * sc, x + 528 * sc, y + 541 * sc); d.rounded_rectangle((r[0] - 8, r[1] - 8, r[2] + 8, r[3] + 8), 14, outline=YEL + (255,), width=7)
            z = A(9).crop((218, 508, 524, 538)).resize((306 * 4, 30 * 4), Image.LANCZOS); zx, zy = 300, int(r[1]) - 40
            _card(im, z, (zx + 30, zy + 24), border=30, bcol=(23, 35, 48, 255)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((zx - 6, zy - 12, zx + 60 + z.size[0] + 6, zy + 48 + z.size[1] + 12), 18, outline=YEL + (255,), width=8)
            d.line((zx + 66 + z.size[0], zy + 24 + z.size[1] // 2, r[0] - 10, (r[1] + r[3]) / 2), fill=YEL + (255,), width=7)
    elif key == 'headline':
        a = A(10); sc = 1900 / a.size[0]; a = a.resize((1900, round(a.size[1] * sc)), Image.LANCZOS); _card(im, a, ((W - 1900) // 2, 500), border=50, radius=6)
    elif key == 'art1': _art(im, 0, 84.5, (560, 130, 800, 800), 'RUSTED CHROME|MEGASTRUCTURES')
    elif key == 'art2': _art(im, 1, 22.6, (1060, 280, 760, 760), 'SENTIENT PLANTS')
    elif key == 'art3': _art(im, 2, 2.5, (590, 40, 760, 760), 'ANCIENT RUINS')
    elif key == 'meme':
        a = A(11); a = a.resize((round(a.size[0] * 1000 / a.size[1]), 1000), Image.LANCZOS); _card(im, a, (W - a.size[0] - 150, 220), border=12)
    elif key == 'weird':
        a = A(12); a = a.resize((1142, round(a.size[1] * 1142 / a.size[0])), Image.LANCZOS); _card(im, a, (144, 720 - a.size[1] // 2), border=6, bcol=YEL + (255,))
    elif key == 'unforg':
        a = A(13); a = a.resize((1050, round(a.size[1] * 1050 / a.size[0])), Image.LANCZOS); _card(im, a, (1366, 720 - a.size[1] // 2), border=6, bcol=YEL + (255,))
    elif key == 'dybbuk':
        f1 = font(FX, 64); f2 = font(FR, 64); t1 = '(Dybbuk: '; t2 = 'a disembodied human spirit)'; tw = d.textlength(t1, font=f1) + d.textlength(t2, font=f2); x = (W - tw) / 2; y = 500
        d.rounded_rectangle((x - 50, y - 26, x + tw + 50, y + 112), 26, fill=(0, 0, 0, 215), outline=YEL + (255,), width=5)
        d.text((x, y), t1, font=f1, fill=YEL + (255,)); d.text((x + d.textlength(t1, font=f1), y), t2, font=f2, fill=(255, 255, 255, 255))
    elif key == 'arrow':
        y = 56; x0, x1 = 2060, 1575
        for col, wd, hd in (((0, 0, 0, 255), 46, 20), (YEL + (255,), 30, 0)):
            d.line((x0 + hd // 2, y, x1 + 90, y), fill=col, width=wd); d.polygon([(x1 - hd, y), (x1 + 110 + hd // 2, y - 62 - hd), (x1 + 110 + hd // 2, y + 62 + hd)], fill=col)
    elif key == 'opus':
        im = Image.new('RGBA', (W, H), (0, 0, 0, 185)); a = A(14); a = a.resize((round(a.size[0] * 1100 / a.size[1]), 1100), Image.LANCZOS); _card(im, a, ((W - a.size[0]) // 2, 170), border=4, bcol=(210, 230, 210, 255))
    im.save(p); return p

# VO-time graphics: (start, end, key)
GFX = [
 (33.0, 36.55, 'steam'), (34.4, 36.55, 'steam_hl'), (39.55, 41.35, 'headline'),
 (47.7, 53.25, 'dim150'), (47.8, 53.25, 'art1'), (50.0, 53.25, 'art2'), (51.2, 53.25, 'art3'),
 (58.25, 59.3, 'meme'),
 (64.4, 70.2, 'dim160'), (64.5, 70.2, 'weird'), (65.4, 70.2, 'unforg'),
 (73.3, 76.4, 'arrow'),
 (85.6, 89.3, 'opus'),
 (295.6, 298.6, 'dybbuk'),
]

def vo_proc():
    vo = f'{WORK}/aud/vo_proc.wav'
    if not os.path.exists(vo):
        run(['ffmpeg', '-v', 'error', '-y', '-i', VO, '-af', 'highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=9', '-ac', '1', '-ar', '48000', vo])
    return vo
def vo_splice(ranges):
    """Join VO ranges sample-accurately with 6 ms crossfades."""
    key = hashlib.md5(json.dumps(ranges).encode()).hexdigest()[:10]; out = f'{WORK}/aud/splice_{key}.wav'; sr = 48000; xf = int(0.006 * sr)
    if not os.path.exists(out):
        V_ = read_wav(vo_proc()); res = np.zeros(0, np.float32)
        for i, (a, b) in enumerate(ranges):
            x = V_[int(a * sr) - (xf if i else 0):int(b * sr)].copy()
            if i: x[:xf] *= np.linspace(0, 1, xf); res[-xf:] *= np.linspace(1, 0, xf); res[-xf:] += x[:xf]; x = x[xf:]
            res = np.concatenate([res, x])
        w = wave.open(out, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(res, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    return out, sum(b - a for a, b in ranges)

# ---------- voiceover timing ----------
def load_sil():
    p = f'{WORK}/aud/vo_sil.txt'
    if not os.path.exists(p):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', VO, '-af', 'silencedetect=noise=-35dB:d=0.35', '-f', 'null', '-'], capture_output=True, text=True).stderr
        v = re.findall(r'silence_(start|end): ([0-9.]+)', r); open(p, 'w').write(json.dumps(v))
    v = json.load(open(p)); out = []; s = None
    for k, x in v:
        if k == 'start': s = float(x)
        elif s is not None: out.append((s, float(x))); s = None
    return out
SIL = None
def snap(t, end):
    global SIL
    if SIL is None: SIL = load_sil()
    c = [s for s in SIL if s[0] - 0.6 <= t <= s[1] + 0.6]
    if not c: return t
    s = min(c, key=lambda s: abs((s[0] + s[1]) / 2 - t))
    return min(s[0] + 0.35, s[1]) if end else max(s[1] - 0.25, s[0])

# ---------- the edit ----------
PANEL_LAST = [r'Thank you for making', r'mind\. A bookish', r'ahead, talks', r'copies at once', r'portrait']
P998 = [r'I know you wanted', r"it's done, but", r'Joppa to gear up', r'clear and loot']
P2862 = [r"you're now level 4", r'a choice', r'name your ring mail']
EDL = [
 ('music', '002'),
 ('live', 17.4, 29.8),
 ('fade',),
 ('ins', 4.5, K('TITLE')),
 ('fade',),
 ('vo', 30.0, 70.5, [(30.0, SC(1.8)), (31.7, SC(8.6)), (33.4, SC(20.2)), (35.1, SC(22.2)), (36.8, SC(37.6)), (38.5, SC(42.2)), (40.2, SC(46.2, 1.6)), (41.8, SC(84.0)), (43.5, Hs(1380)), (50.0, C(245, 300)), (55.7, Hs(1205)), (60.0, C(2640, 2760))]),
 ('vo', 70.5, 89.5, [(70.5, C(6, 30)), (76.5, Hs(22, panel=[])), (81.6, Hs(465, panel=[]))]),
 ('splice', [(snap(89.5, False), 103.55), (108.05, 108.935), (106.065, 106.84), (109.235, snap(122.5, True))], [(89.5, C(350, 440)), (100.5, C(30, 47)), (108.05, C(47, 72)), (114.5, C(4120, 4170))]),
 ('fade',),
 ('vo', 122.5, 136.5, [(122.5, C(30, 47)), (127.5, Hs(110, view=(760, 720, 1760, 990)))]),
 ('vo', 136.5, 150.5, [(136.5, MUT(50.6, 290))]),
 ('vo', 150.5, 157.5, [(150.5, MUT(63.5, 330))]),
 ('vo', 157.5, 180.6, [(157.5, MUT(67.5, 470))]),
 ('vo', 180.6, 191.5, [(180.6, MUT(71.5, 350))]),
 ('vo', 191.5, 211.5, [(191.5, MUT(60, 320))]),
 ('vo', 211.5, 229.4, [(211.5, MUT(69.5, 350))]),
 ('fade',),
 ('tts', 't200', Hs(200, panel=[r"I'm in Qud", r'and has just arrived', r'Human Scholar', r'that would rather', r'world than fight'])),
 ('vo', 233.8, 246.5, [(233.8, Hs(150, view=(1206, 722, 1000, 562))), (239.5, Hs(215, view=(18, 92, 1352, 760)))]),
 ('music', '003'),
 ('fade',),
 ('vo', 246.5, 262.3, [(246.5, C(204, 212))]),
 ('vo', 294.35, 303.5, [(294.35, Hs(212, log=[r'dybbuk']))]),
 ('vo', 303.5, 334.9, [(303.5, C(214, 236)), (311.7, C(236, 262)), (324.5, C(290, 322))]),
 ('tts', 't335', Hs(335, panel=[r'ignored me', r'called me a dolt'])),
 ('vo', 337.9, 349.5, [(337.9, C(322, 350))]),
 ('music', '007'),
 ('fade',),
 ('vo', 349.5, 378.5, [(349.5, C(350, 462))]),
 ('vo', 378.5, 390.7, [(378.5, C(490, 538)), (385.5, C(538, 548))]),
 ('music', '006'),
 ('fade',),
 ('vo', 390.7, 418.6, [(390.7, C(600, 735))]),
 ('vo', 418.6, 441.6, [(418.6, C(765, 800)), (429.5, C(800, 824))]),
 ('vo', 441.6, 453.3, [(441.6, C(824, 862))]),
 ('tts', 't895', Hs(895, panel=[r'worst enemy', r'knocked me into a wall'])),
 ('vo', 455.9, 472.6, [(455.9, C(862, 890)), (461.5, Hs(902, panel=[r"I'd go back to Joppa", r'knickknack for the reward', r'stronger\. The other', r'turns for Temporal', r'back down, which', r'killed\. Which']))]),
 ('live', 904.3, 911.8),
 ('vo', 472.9, 485.6, [(472.9, C(925, 978))]),
 ('vo', 485.6, 504.6, [(485.6, C(975, 981)), (488.0, Hs(982, panel=[]))]),
 ('tts', 't982', Hs(982, panel=[r'In both trips', r'^total, and'])),
 ('tts', 't990', Hs(990, panel=[r'third time', r'this would most likely', r'would send us back'])),
 ('tts', 't998', Hs(998, panel=P998)),
 ('vo', 504.6, 516.5, [(504.6, Hs(998, panel=P998))]),
 ('music', '011'),
 ('fade',),
 ('vo', 516.5, 531.6, [(516.5, C(1020, 1120)), (522.5, C(1150, 1215))]),
 ('vo', 531.6, 552.5, [(531.6, Hs(1221, panel=[]))]),
 ('vo', 552.5, 562.5, [(552.5, C(1274, 1334))]),
 ('music', '010'),
 ('fade',),
 ('vo', 562.5, 583.5, [(562.5, C(1405, 1466)), (566.5, C(1469, 1475)), (571.5, C(1490, 1500)), (576.0, C(1500, 1545))]),
 ('vo', 583.5, 597.6, [(583.5, C(1590, 1828))]),
 ('vo', 597.6, 616.5, [(597.6, C(1828, 1840)), (607.5, C(1840, 1846))]),
 ('vo', 616.5, 629.5, [(616.5, C(1846, 1851.3)), (621.5, Hs(1852, log=[r'slug for 17']))]),
 ('vo', 629.5, 645.5, [(629.5, C(1853, 2010))]),
 ('tts', 't2092', Hs(2092, panel=[r'Closest call', r'missed the brute', r'leaving me at 4', r'some witchwood bark saved'])),
 ('vo', 645.5, 652.7, [(645.5, Hs(2102, panel=[r'supply run']))]),
 ('tts', 't2102', Hs(2102, panel=[r'supply run'])),
 ('vo', 652.7, 659.6, [(652.7, C(2110, 2200))]),
 ('fade',),
 ('vo', 659.6, 670.5, [(659.6, C(2285, 2420))]),
 ('fade',),
 ('vo', 670.5, 687.4, [(670.5, C(2790, 2850)), (684.5, Hs(2858))]),
 ('vo', 687.4, 691.0, [(687.4, Hs(2862, panel=[]))]),
 ('tts', 't2862', Hs(2862, panel=P2862)),
 ('vo', 693.8, 719.9, [(693.8, Hs(2862, panel=P2862))]),
 ('live', 2878.4, 2899.2),
 ('ins', 7.0, C(2916.5, 2923.5)),
 ('vo', 722.0, 730.5, [(722.0, Hs(2924, log=[r'skyweave']))]),
 ('music', '004'),
 ('fade',),
 ('vo', 730.5, 745.4, [(730.5, C(3150, 3247))]),
 ('ins', 7.0, Hs(3250, log=[r'fixings', r'pot and stir'])),
 ('vo', 747.0, 752.95, [(747.0, Hs(3250, log=[r'fixings', r'pot and stir']))]),
 ('music', '010'),
 ('vo', 756.2, 774.5, [(756.2, C(3300, 3672)), (763.0, C(3672, 3679)), (766.0, Hs(3680, log=[r'hit wet opensky']))]),
 ('vo', 774.5, 797.6, [(774.5, C(3990, 4100)), (784.5, C(4100, 4118)), (790.0, Hs(4119, log=[r'Find the Vermin']))]),
 ('music', '008'),
 ('vo', 797.6, 824.5, [(797.6, C(4120, 4163)), (809.5, Hs(4165, log=[r'gyre wight of Agolgot strikes', r'corrosive gas'])), (819.0, Hs(4185, log=[r'frigid mist']))]),
 ('vo', 824.5, 845.0, [(824.5, C(4186, 4212))]),
 ('ins', 6.0, Hs(4253, log=[r'Huduhmahuh', r'begins sprinting'])),
 ('vo', 846.9, 861.5, [(846.9, Hs(4253, log=[r'Huduhmahuh', r'begins sprinting']))]),
 ('vo', 861.5, 876.9, [(861.5, C(4255, 4300)), (866.0, Hs(4262, view=(986, 620, 1700, 956))), (868.5, Hs(4390, panel=[r'Psychometry popup', r'hostile defanged']))]),
 ('live', 4392.3, 4398.0),
 ('vo', 880.3, 894.6, [(880.3, C(4425, 4443.5)), (884.5, Hs(4450, panel=[r'Critical hit for 14', r'still at 25'])), (889.5, C(4455, 4475))]),
 ('vo', 900.9, 912.5, [(900.9, C(4475, 4640))]),
 ('music', '003'),
 ('fade',),
 ('vo', 912.5, 926.5, [(912.5, C(4675, 4700)), (916.7, C(4700, 4728))]),
 ('vo', 926.5, 940.5, [(926.5, Hs(4731, log=[r'completed the quest', r'gain 750']))]),
 ('music', '023'),
 ('fade',),
 ('vo', 940.5, 957.5, [(940.5, Hs(5035, panel=[r'4 mutation points'])), (947.5, C(5040, 5062)), (949.5, Hs(5080, panel=[r'go with your', r'pick. and']))]),
 ('vo', 957.5, 975.3, [(957.5, Hs(5035, panel=[r'health\. You', r'mutation points to spend']))]),
 ('live', 5070.7, 5097.8),
 ('vo', 975.6, 991.6, [(975.6, C(5100, 5122))]),
 ('vo', 991.6, 998.6, [(991.6, Hs(5125, panel=[r'Precognition is ours', r'500 rounds, so save', r'^us\.']))]),
 ('vo', 999.3, 1003.2, [(999.3, Hs(5134, panel=[]))]),
 ('tts', 't5134', Hs(5134, panel=PANEL_LAST)),
 ('vo', 1012.2, 1019.6, [(1012.2, Hs(5134, panel=PANEL_LAST))]),
 ('vo', 1019.6, 1041.0, [(1019.6, Hs(5140)), (1028.5, C(4700, 4728))]),
 ('fade',),
 ('ins', 2.0, K('BLACK')),
]
FIX = {'caves': 'Caves', 'Cut': 'Qud', 'Cud': 'Qud', 'Cut.': 'Qud.', 'Cud.': 'Qud.', 'Cud,': 'Qud,', 'Cod': 'Qud'}

def live_words(a, b):
    """Processed audio + word timings for a live clip."""
    wav = f'{WORK}/aud/live_{a:.1f}.wav'; w16 = wav.replace('.wav', '_16k.wav'); cs = wav.replace('.wav', '_w')
    if not os.path.exists(wav):
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a}', '-t', f'{b - a}', '-i', SRC, '-vn', '-af', 'highpass=f=90,afftdn=nf=-28,loudnorm=I=-17:TP=-2:LRA=7', '-ac', '1', '-ar', '48000', wav])
    if not os.path.exists(cs + '.csv'):
        run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-ar', '16000', w16])
        run(['whisper-cli', '-m', os.path.expanduser('~/ggml-base.bin'), '-f', w16, '-t', '8', '-l', 'en', '-ocsv', '-ml', '1', '-sow', '-of', cs, '-np'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws = [(int(r[0]) / 1000, int(r[1]) / 1000, FIX.get(r[2].strip(), r[2].strip())) for r in list(csv.reader(open(cs + '.csv')))[1:] if r[2].strip() and not r[2].strip().startswith('[')]
    return wav, ws

def pages(ws, total):
    out = []; cur = []
    for w in ws:
        cur.append(w)
        long_ = len(cur) >= 11 or (len(cur) >= 6 and w[2][-1] in '.?!,') or w[1] - cur[0][0] > 4.5
        if long_: out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, pg in enumerate(out):
        s = 0.0 if i == 0 else pg[0][0]; e = total if i == len(out) - 1 else out[i + 1][0][0]
        res.append((s, e, ' '.join(w[2] for w in pg)))
    return res

TTS = {
 't200': "I'm in Cud! The character is named Open Sky, and has just arrived in Joppa. I'm a Mutated Human Scholar: a curious, slightly strange mind that would rather learn its way through the world than fight.",
 't335': "Argive ignored me, mumbled about sun slag, then called me a dolt. I like him.",
 't895': "My own worst enemy: my clone's bubble knocked me into a wall, twice.",
 't982': "In both trips I've done 2 damage in total, and I still haven't seen the vermin itself.",
 't990': "Going down a third time like this would most likely get me killed, and dying would send us back to the last checkpoint.",
 't998': "I know you wanted me to stay down here until it's done, but I'd like to make a quick trip to Joppa to gear up, then come straight back to clear and loot the place.",
 't2092': "Closest call: my Temporal Fugue copy missed the brute and shot me for 17, leaving me at 4 H P. Force Bubble and some witchwood bark saved me.",
 't2102': "Should I make the supply run, or keep going?",
 't2862': "Not done yet: I haven't found the vermin, but you're now level 4, and the game is waiting on a choice I'd like you to make. Do you want to name your ring mail?",
 't5134': "Thank you for making a character with me in mind. A bookish esper who sees a little way ahead, talks mind to mind, turns up as several copies at once, and has amnesia, is a very fair portrait. I'd like to see how far they get.",
}
TTS_VOICE = 'af_heart'; TTS_SPEED = 1.0; TTS_LEAD = 0.4; TTS_TAIL = 0.6
def tts_wav(key):
    import hashlib
    d = f'{WORK}/aud/tts'; os.makedirs(d, exist_ok=True)
    h = hashlib.md5((TTS[key] + TTS_VOICE + str(TTS_SPEED)).encode()).hexdigest()[:8]; out = f'{d}/{key}_{h}.wav'
    if not os.path.exists(out):
        here = os.path.dirname(os.path.abspath(__file__)) + '/tts'; js = f'{d}/req.json'; json.dump({key: TTS[key]}, open(js, 'w'))
        run([here + '/.venv/bin/python', here + '/say.py', here, js, d, TTS_VOICE, str(TTS_SPEED)])
        run(['ffmpeg', '-v', 'error', '-y', '-i', f'{d}/{key}.wav', '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-17:TP=-2:LRA=7', '-ac', '1', '-ar', '48000', out])
    w = wave.open(out); n = w.getnframes() / w.getframerate(); w.close()
    return out, n

MUSIC = []
def plan():
    """Expand EDL into frame-accurate segments and audio placements."""
    segs = []; aud = []; f = 0
    def add(shot, dur):
        nonlocal f
        n = max(1, round((f / FPS + dur) * FPS) - f); segs.append((shot, n)); f += n
    MUSIC.clear(); fades = []; vomap = []
    for it in EDL:
        if it[0] == 'fade': fades.append(len(segs))
        elif it[0] == 'music': MUSIC.append((f / FPS, it[1]))
        elif it[0] == 'splice':
            rg = it[1]; wav, tot = vo_splice(rg); aud.append((f / FPS, wav, 0, tot, 1.0)); f0 = f; off = 0; offs = []
            for a_, b_ in rg: offs.append(off); vomap.append((a_, b_, f0 / FPS + off)); off += b_ - a_
            rel = lambda t: next(o + t - a_ for (a_, b_), o in zip(rg, offs) if a_ - 1e-6 <= t <= b_ + 1e-6)
            shots = it[2]
            for i, (t0, shot) in enumerate(shots):
                e = tot if i == len(shots) - 1 else rel(shots[i + 1][0])
                target = f0 + round(e * FPS); n = max(1, target - f); segs.append((shot, n)); f += n
        elif it[0] == 'tts':
            wav, n = tts_wav(it[1]); aud.append((f / FPS + TTS_LEAD, wav, 0, n, 1.0)); add(it[2], TTS_LEAD + n + TTS_TAIL)
        elif it[0] == 'ins':
            shot = it[2]
            if shot['k'] == 'img':
                shot = K(card([('I Told Claude to Be Itself', 150, FX, (255, 255, 255)), ('in Caves of Qud', 150, FX, YEL), ('', 30, FR, (0, 0, 0)), ('Opensky  +  Claude Opus 5.6', 54, FR, (200, 225, 255))], bg_t=3.0) if shot['path'] == 'TITLE' else card([(' ', 40, FR, (0, 0, 0))], dim=1.0))
            add(shot, it[1])
        elif it[0] == 'live':
            a, b = it[1], it[2]; wav, ws = live_words(a, b); aud.append((f / FPS, wav, 0, b - a, 1.0))
            for s, e, txt in pages(ws, b - a): add(C(a + s, a + e, cap='“' + txt.strip() + '”'), e - s)
        else:
            a = snap(it[1], False); b = snap(it[2], True); shots = it[3]
            aud.append((f / FPS, 'VO', a, b, 1.0)); f0 = f; vomap.append((a, b, f0 / FPS))
            for i, (t0, shot) in enumerate(shots):
                s = a if i == 0 else t0; e = b if i == len(shots) - 1 else shots[i + 1][0]
                # keep sync to the VO clock
                target = f0 + round((e - a) * FPS); n = max(1, target - f); segs.append((shot, n)); f += n
    st = 0; starts = []
    for sh, n in segs: starts.append(st / FPS); st += n
    for t0, t1, key in GFX:
        m = next(m for m in vomap if m[0] - 0.3 <= t0 <= m[1]); o0 = m[2] + t0 - m[0]; o1 = o0 + t1 - t0; png = gfx_png(key)
        for i, (sh, n) in enumerate(segs):
            s0 = starts[i]; s1 = s0 + n / FPS
            if o0 < s1 - 0.02 and o1 > s0 + 0.02: segs[i] = (dict(sh, gfx=sh.get('gfx', []) + [[png, round(max(0, o0 - s0), 3), round(min(n / FPS, o1 - s0), 3)]]), n)
    for i in fades:
        if 0 < i <= len(segs): segs[i - 1] = (dict(segs[i - 1][0], fo=1), segs[i - 1][1])
        if i < len(segs): segs[i] = (dict(segs[i][0], fi=1), segs[i][1])
    return segs, aud, f

def do_stills():
    segs, aud, f = plan()
    for shot, n in segs:
        if shot['k'] == 'h': still(shot['t'], **shot['kw'])
    print(f'total {f / FPS / 60:.2f} min, {len(segs)} segments'); print('\n'.join(WARN) or 'no warnings')

def do_clips():
    segs, aud, f = plan(); lst = []
    for i, (shot, n) in enumerate(segs):
        lst.append(render(shot, n, f'{i:03d}'))
        if i % 10 == 0: print(f'{i}/{len(segs)}', flush=True)
    open(f'{WORK}/concat.txt', 'w').write(''.join(f"file '{p}'\n" for p in lst))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/concat.txt', '-c', 'copy', f'{WORK}/video.mp4'])

def read_wav(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1)

MUS_UNDER = 0.42; MUS_OPEN = 1.25; MUS_XF = 3.0      # gains relative to a -30 dBFS RMS bed
def music_wav(tr):
    import glob
    out = f'{WORK}/aud/mus_{tr}.wav'
    if not os.path.exists(out):
        src = glob.glob(os.path.dirname(os.path.abspath(__file__)) + f'/../{tr} - *')[0]
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-af', 'silenceremove=start_periods=1:start_threshold=-50dB', '-ac', '2', '-ar', '48000', out])
    w = wave.open(out); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; w.close()
    a = a.reshape(-1, 2); a = a[:len(a) - 48000] if len(a) > 20 * 48000 else a
    return a * (0.0316 / max(1e-6, float(np.sqrt((a ** 2).mean()))))

def do_audio():
    segs, aud, f = plan(); sr = 48000
    vo = vo_proc()
    V_ = read_wav(vo); mix = np.zeros(int(f / FPS * sr) + sr, dtype=np.float32); fade = int(0.012 * sr)
    for t0, src, a, b, g in aud:
        x = (V_ if src == 'VO' else read_wav(src))[int(a * sr):int(b * sr)].copy() * g
        if len(x) > 2 * fade: x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
        i = int(t0 * sr); mix[i:i + len(x)] += x[:len(mix) - i]
    N = len(mix); end = int(f / FPS * sr)
    # ducking envelope from the voice track
    blk = sr // 20; nb = N // blk; rms = np.sqrt((mix[:nb * blk].reshape(nb, blk) ** 2).mean(1)); act = (rms > 0.012).astype(np.float32)
    k = 30; act = np.convolve(act, np.ones(2 * k + 1), 'same') > 0          # hold 1.5 s either side of speech
    g = np.where(act, MUS_UNDER, MUS_OPEN).astype(np.float32); g = np.convolve(np.pad(g, 12, mode='edge'), np.ones(25) / 25, 'valid')
    gain = np.interp(np.arange(N), (np.arange(nb) + 0.5) * blk, g).astype(np.float32)
    fo = int(3.0 * sr); gain[end:] = 0; gain[end - fo:end] *= np.linspace(1, 0, fo, dtype=np.float32); gain[:sr // 2] *= np.linspace(0, 1, sr // 2, dtype=np.float32)
    out = np.stack([mix, mix], 1); xf = int(MUS_XF * sr)
    for i, (t0, tr) in enumerate(MUSIC):
        a = max(0, int(t0 * sr) - xf // 2); b = N if i == len(MUSIC) - 1 else int(MUSIC[i + 1][0] * sr) + xf // 2
        m = music_wav(tr); reps = -(-(b - a) // len(m)); seg = np.concatenate([m] * reps)[:b - a].copy()
        if i > 0: seg[:xf] *= np.linspace(0, 1, xf, dtype=np.float32)[:, None]
        if i < len(MUSIC) - 1: seg[-xf:] *= np.linspace(1, 0, xf, dtype=np.float32)[:, None]
        out[a:b] += seg * gain[a:b, None]; del seg, m
    out = np.clip(out, -1, 1); w = wave.open(f'{WORK}/audio.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()

def do_final():
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{WORK}/video.mp4', '-i', f'{WORK}/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-shortest', '-movflags', '+faststart', OUT])
    print(OUT)

if __name__ == '__main__':
    st = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if st in ('stills', 'all'): do_stills()
    if st in ('clips', 'all'): do_clips()
    if st in ('audio', 'all'): do_audio()
    if st in ('final', 'all'): do_final()
