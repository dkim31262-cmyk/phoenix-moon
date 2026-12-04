"""60s vertical MV renderer: AI keyframes -> 2.5D depth-parallax motion,
beat-synced light, particles, grade, lyrics (Thai + English), end card.
Usage: python render.py plan.json out.mp4 [--preview N]"""
import os, json, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get('MV_DIR', '/tmp/mv')
W, H, FPS = 1080, 1920, 30
plan = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
PREVIEW = int(sys.argv[sys.argv.index('--preview') + 1]) if '--preview' in sys.argv else None
T0, DUR = plan['start'], plan['duration']
NF = int(round(DUR * FPS))
beats = np.load(S + '/src/beats.npy') - T0
beats = beats[(beats > -0.5) & (beats < DUR + 0.5)]
rng = np.random.default_rng(7)

THAI = '' + os.environ.get('MV_DIR', '/tmp/mv') + '/fonts/Prompt-Regular.ttf'
THAI_B = '' + os.environ.get('MV_DIR', '/tmp/mv') + '/fonts/Prompt-SemiBold.ttf'
LAT = '' + os.environ.get('MV_DIR', '/tmp/mv') + '/fonts/Prompt-Regular.ttf'


def font(path, size):
    try:
        return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    except OSError:
        return ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', size)


# ---------- source images (stills or LivePortrait-animated clips) ----------
import os
from collections import OrderedDict
ANIM = '' + os.environ.get('LP_DIR', '/tmp/lp/LivePortrait') + '/anim'
AFPS = 15
cache = {}
vcache = OrderedDict()


def prep(im):
    sc = 1.30 * W / im.shape[1]  # overscan for camera moves
    big = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 1.2)
    return cv2.addWeighted(big, 1.35, blur, -0.35, 0).astype(np.float32)


def anim_path(key, soft=False):
    d = ANIM + '_soft' if soft and os.path.isdir(ANIM + '_soft') else ANIM
    if not os.path.isdir(d):
        return None
    for f in sorted(os.listdir(d)):
        if f.startswith(key + '--') and f.endswith('.mp4') and 'concat' not in f:
            return os.path.join(d, f)
    return None


def frames_of(key, soft=False):
    ck = (key, soft)
    if ck in vcache:
        vcache.move_to_end(ck); return vcache[ck]
    p = anim_path(key, soft)
    fr = []
    if p:
        cap = cv2.VideoCapture(p)
        while True:
            ok, im = cap.read()
            if not ok: break
            fr.append(im)
    vcache[ck] = fr
    if len(vcache) > 3: vcache.popitem(last=False)
    return fr


def load(key, ts=None, soft=False):
    """ts = seconds since shot start (None -> still). returns (float img, depth)"""
    if key not in cache:
        im = cv2.imread(f'{S}/kf/{key}.png')
        d = np.load(f'{S}/depth/{key}.npy')
        big = prep(im)
        dd = cv2.resize(d, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR)
        cache[key] = (big, dd, im.shape[:2])
    big, dd, hw = cache[key]
    fr = frames_of(key, soft) if ts is not None else []
    if len(fr) < 2:
        return big, dd
    n = len(fr); x = ts * AFPS
    period = 2 * (n - 1)
    def idx(k):
        k = int(k) % period
        return k if k < n else period - k
    a, w = math.floor(x), x - math.floor(x)
    f0, f1 = fr[idx(a)], fr[idx(a + 1)]
    im = cv2.addWeighted(f0, 1 - w, f1, w, 0)
    if im.shape[:2] != hw:
        im = cv2.resize(im, (hw[1], hw[0]), interpolation=cv2.INTER_CUBIC)
    return prep(im), dd


gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def camera(shot, u):
    """u in [0,1] -> zoom, pan (px in source), parallax vector"""
    m = shot.get('move', {})
    e = ease(u) if m.get('ease', True) else u
    z = m.get('z0', 1.0) + (m.get('z1', 1.08) - m.get('z0', 1.0)) * e
    px = m.get('x0', 0) + (m.get('x1', 0) - m.get('x0', 0)) * e
    py = m.get('y0', 0) + (m.get('y1', 0) - m.get('y0', 0)) * e
    a = m.get('par', 30) * (e - 0.5)
    ang = math.radians(m.get('par_dir', 0))
    return z, px, py, a * math.cos(ang), a * math.sin(ang)


def frame_from(shot, u, bump, ts=None):
    # punchline shots ('strong') keep the full LivePortrait motion; the rest use the softer clips
    src, dep = load(shot['img'], None if ts is None else ts + shot.get('aoff', 0.0), soft=not shot.get('strong'))
    sh, sw = src.shape[:2]
    z, px, py, vx, vy = camera(shot, u)
    z *= 1 + bump
    cx, cy = sw / 2 + px * sw, sh / 2 + py * sh
    fx = shot.get('focus_y', 0.0) * sh
    base_scale = (sw / 1.30) / W  # 1.0 output px == this many source px at z=1
    sx = cx + (gx - W / 2) * base_scale / z
    sy = cy + fx + (gy - H / 2) * base_scale / z
    d = cv2.remap(dep, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # near pixels (d~1) move opposite to camera more than far ones
    sx2 = sx - vx * (d - 0.5) * 1.6
    sy2 = sy - vy * (d - 0.5) * 1.6
    return cv2.remap(src, sx2, sy2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ---------- grade / fx ----------
vig = ((gx - W / 2) / (W * 0.62)) ** 2 + ((gy - H / 2) / (H * 0.62)) ** 2
vig = np.clip(1 - 0.55 * vig, 0.35, 1)[..., None].astype(np.float32)
grain_bank = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]


def grade(img):
    x = img / 255.0
    lum = x.mean(axis=2, keepdims=True)
    shadow = np.clip(1 - lum * 2.2, 0, 1)
    high = np.clip(lum * 1.8 - 0.8, 0, 1)
    x = x + shadow * np.array([0.035, 0.0, -0.005], np.float32)   # BGR: navy shadows
    x = x + high * np.array([-0.03, 0.01, 0.045], np.float32)     # gold highlights
    x = (x - 0.5) * 1.06 + 0.5
    return np.clip(x, 0, 1) * 255.0


class Sparkles:
    def __init__(self, n=70):
        self.p = np.c_[rng.uniform(0, W, n), rng.uniform(0, H, n)]
        self.v = rng.uniform(-55, -18, n)
        self.size = rng.uniform(2, 7, n)
        self.ph = rng.uniform(0, 6.28, n)
        self.sp = rng.uniform(2, 6, n)

    def draw(self, layer, t, amount):
        if amount <= 0:
            return
        for i in range(len(self.size)):
            x = self.p[i, 0] + 12 * math.sin(t * 0.7 + self.ph[i])
            y = (self.p[i, 1] + self.v[i] * t) % (H + 40) - 20
            tw = (0.5 + 0.5 * math.sin(t * self.sp[i] + self.ph[i])) ** 3 * amount
            if tw < 0.05:
                continue
            s = self.size[i] * (0.6 + tw)
            col = (90 * tw, 200 * tw, 255 * tw)  # BGR gold
            cv2.circle(layer, (int(x), int(y)), max(1, int(s * 0.45)), col, -1, cv2.LINE_AA)
            L = int(s * 3.2)
            cv2.line(layer, (int(x) - L, int(y)), (int(x) + L, int(y)), col, 1, cv2.LINE_AA)
            cv2.line(layer, (int(x), int(y) - L), (int(x), int(y) + L), col, 1, cv2.LINE_AA)


class Confetti:
    def __init__(self, n=160):
        self.x = rng.uniform(-50, W + 50, n); self.y0 = rng.uniform(-H, 0, n)
        self.vy = rng.uniform(260, 520, n); self.ph = rng.uniform(0, 6.28, n)
        self.c = rng.choice([0, 1, 2], n); self.s = rng.uniform(8, 18, n)
    COLS = [(70, 200, 255), (200, 60, 230), (255, 230, 240)]

    def draw(self, layer, t):
        for i in range(len(self.x)):
            y = self.y0[i] + self.vy[i] * t
            if y < -30 or y > H + 30:
                continue
            x = self.x[i] + 40 * math.sin(t * 2 + self.ph[i])
            w = abs(math.cos(t * 5 + self.ph[i])) * self.s[i] + 2
            box = cv2.boxPoints(((x, y), (w, self.s[i] * 0.5), (t * 200 + self.ph[i] * 57) % 360))
            cv2.fillConvexPoly(layer, box.astype(np.int32), self.COLS[self.c[i]], cv2.LINE_AA)


spark = Sparkles()
conf = Confetti()

# ---------- text overlays (pre-rendered RGBA) ----------


def text_layer(lines):
    """lines: list of (text, fontpath, size, rgba, y_center). returns RGBA np"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for text, fp, size, col, yc in lines:
        f = font(fp, size)
        while d.textlength(text, font=f) > W * 0.88 and size > 20:
            size -= 2; f = font(fp, size)
        tw = d.textlength(text, font=f)
        x, y = (W - tw) / 2, yc - size * 0.7
        ds.text((x, y + 3), text, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), text, font=f, fill=col)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    return np.array(Image.alpha_composite(sh, im)).astype(np.float32)


band = np.zeros((H, W), np.float32)
yy = np.arange(H, dtype=np.float32)[:, None]
band[:] = np.clip((yy - H * 0.74) / (H * 0.12), 0, 1) * 0.55
band = band[..., None]

lyr = []
for L in plan['lyrics']:
    lyr.append((L['t0'], L['t1'], text_layer([
        (L.get('en', ''), LAT, 30, (255, 255, 255, 150), H * 0.855),
        (L['th'], THAI, 50, (255, 255, 255, 255), H * 0.892)])))
floats = []
for F in plan.get('floats', []):
    floats.append((F['t0'], F['t1'], F.get('style', 'soft'), text_layer([
        (F['text'], THAI_B if F.get('style') == 'pop' else THAI,
         F.get('size', 60), tuple(F.get('rgba', (255, 255, 255, 235))), H * F.get('y', 0.6))])))


def over(img, rgba, a):
    al = rgba[..., 3:4] / 255.0 * a
    return img * (1 - al) + rgba[..., [2, 1, 0]] * al


# ---------- end card ----------
EC = plan['endcard']


def build_endcard():
    bg = Image.new('RGB', (W, H))
    g = np.zeros((H, W, 3), np.float32)
    g[:] = np.array([90, 22, 22], np.float32)  # BGR deep navy-purple
    g *= (0.55 + 0.6 * (1 - np.abs(yy / H - 0.45)))[..., None] if False else 1
    top = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    g = g * (0.65 + 0.55 * np.sin(top * math.pi))
    stars = np.zeros((H, W, 3), np.float32)
    for _ in range(140):
        x, y, r = rng.integers(0, W), rng.integers(0, H), rng.uniform(0.6, 2.2)
        cv2.circle(stars, (int(x), int(y)), int(max(1, r)), (230, 230, 255), -1, cv2.LINE_AA)
    g = g + cv2.GaussianBlur(stars, (0, 0), 0.8) * 0.8
    card = cv2.imread(EC['card'])
    cw = int(W * 0.72); ch = int(card.shape[0] * cw / card.shape[1])
    card = cv2.resize(card, (cw, ch), interpolation=cv2.INTER_AREA).astype(np.float32)
    x0, y0 = (W - cw) // 2, int(H * 0.40 - ch / 2)
    glow = np.zeros((H, W, 3), np.float32)
    cv2.rectangle(glow, (x0 - 6, y0 - 6), (x0 + cw + 6, y0 + ch + 6), (120, 215, 255), -1)
    g = g + cv2.GaussianBlur(glow, (0, 0), 28) * 0.55
    mask = np.zeros((ch, cw), np.uint8)
    cv2.rectangle(mask, (0, 0), (cw, ch), 255, -1)
    g[y0:y0 + ch, x0:x0 + cw] = card
    cv2.rectangle(g, (x0, y0), (x0 + cw, y0 + ch), (150, 225, 255), 3, cv2.LINE_AA)
    txt = text_layer([
        (EC['title'], THAI, 58, (255, 255, 255, 255), H * 0.735),
        (EC['meta'], THAI, 32, (225, 225, 240, 230), H * 0.775),
        ('Moonlight Kingdom', LAT, 30, (235, 235, 245, 220), H * 0.955)])
    out = np.clip(over(g, txt, 1.0), 0, 255)
    # gold crescent moon before the footer text
    f = font(LAT, 30); tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength('Moonlight Kingdom', font=f)
    mx, my = int((W - tw) / 2 - 34), int(H * 0.955 - 4)
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (mx, my), 15, 1.0, -1, cv2.LINE_AA)
    cv2.circle(m, (mx + 7, my - 5), 13, 0.0, -1, cv2.LINE_AA)
    m = m[..., None]
    return out * (1 - m) + m * np.array([70, 200, 255], np.float32)


endcard = build_endcard()
moon = None

# ---------- main loop ----------
shots = plan['shots']
cuts = [s['t0'] for s in shots]
flash_at = [s['t0'] for s in shots if s.get('flash')]
beat_strength = {round(b, 3): (1.0 if i % 4 == 0 else 0.45) for i, b in enumerate(beats)}

ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                       '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                       '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT + '.video.mp4'], stdin=subprocess.PIPE)
frames = range(NF) if PREVIEW is None else range(0, NF, PREVIEW)
for fi in frames:
    t = fi / FPS
    si = max(i for i, s in enumerate(shots) if s['t0'] <= t + 1e-6)
    shot = shots[si]
    t1 = shots[si + 1]['t0'] if si + 1 < len(shots) else DUR
    u = (t - shot['t0']) / max(t1 - shot['t0'], 1e-3)
    # beat pulse
    pulse = 0.0
    for b, st in beat_strength.items():
        dt = t - b
        if 0 <= dt < 0.25:
            pulse = max(pulse, st * math.exp(-dt * 14))
    energy = shot.get('energy', 0.5)
    if shot.get('endcard'):
        img = endcard.copy()
        k = ease((t - shot['t0']) / 0.6)
        prev = frame_from(shots[si - 1], 1.0, 0)
        img = prev * (1 - k) + img * k
    else:
        img = frame_from(shot, u, 0.012 * pulse * energy, ts=t - shot['t0'])
        img = grade(img)
    layer = np.zeros((H, W, 3), np.float32)
    spark.draw(layer, t, shot.get('sparkle', 0.7))
    if shot.get('confetti'):
        conf.draw(layer, t - shot['t0'])
    img = img + cv2.GaussianBlur(layer, (0, 0), 1.5) * 1.3 + layer * 0.6
    if not shot.get('endcard'):
        img = img * (vig if True else 1)
        img = img * (1 + 0.10 * pulse * energy)
        # light leak sweep at shot start
        if shot.get('leak'):
            lk = math.exp(-((t - shot['t0']) * 3.0))
            leak = np.exp(-((gx - W * (1.2 - u * 0.8)) ** 2) / (2 * (W * 0.35) ** 2))[..., None]
            img = img + leak * np.array([150, 60, 255], np.float32) * 0.35 * lk
        img = img * (1 - band * 0.9)
        g = cv2.resize(grain_bank[fi % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        img = img + g * 5.0
    # flash cuts
    for fa in flash_at:
        dt = t - fa
        if 0 <= dt < 0.2:
            img = img + 255 * 0.85 * math.exp(-dt * 18)
    # text
    for a, b, rgba in lyr:
        if a - 0.15 <= t <= b + 0.15:
            al = min(1, (t - a + 0.15) / 0.15, (b + 0.15 - t) / 0.15)
            img = over(img, rgba, al)
    for a, b, style, rgba in floats:
        if a <= t <= b:
            k = (t - a) / max(b - a, 1e-3)
            al = min(1, (t - a) / 0.25, (b - t) / 0.25)
            if style == 'pop':
                s = 1 + 0.18 * math.exp(-(t - a) * 9)
                M = cv2.getRotationMatrix2D((W / 2, H * 0.6), 0, s)
                rgba = cv2.warpAffine(rgba, M, (W, H))
            img = over(img, rgba, al)
    # global fade in/out
    img = img * min(1, t / 0.25) * min(1, (DUR - t) / 0.6)
    ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    if fi % 150 == 0:
        print(f'frame {fi}/{NF}', flush=True)
ff.stdin.close(); ff.wait()
fo = max(0.0, DUR - 1.5)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + '.video.mp4', '-ss', str(T0), '-t', str(DUR),
                '-i', f'{S}/src/song_fixed.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                '-af', f'afade=t=in:d=0.08,afade=t=out:st={fo}:d=1.5', '-shortest', '-movflags', '+faststart', OUT],
               check=True)
print('done', OUT)
