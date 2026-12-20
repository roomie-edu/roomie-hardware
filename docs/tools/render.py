# Small software renderer for the pictures on the front page: render.py <docs/build> <docs/images>
# Housing parts come from mesh.json (export_mesh.py); the boards' faces get KiCad renders of the bare boards as texture.
import json, math, os, sys
import numpy as np
from PIL import Image

TMP, OUT = sys.argv[1:3]
MESH = {n: (np.array(v, float), np.array(f, int)) for n, (v, f) in json.load(open(os.path.join(TMP, 'mesh.json'))).items()}
SS = 2    # supersampling


def crop(name):
    im = Image.open(os.path.join(TMP, name + '.png')).convert('RGBA')
    return im.crop(im.getchannel('A').point(lambda a: 255 * (a > 128)).getbbox())


TEX = {(b, s): np.asarray(crop('tex_%s-%s' % (f, s)).convert('RGB'), float)
       for b, f in (('main_PCB', 'mainboard'), ('exp_PCB', 'expansion')) for s in ('top', 'bottom')}

BLACK, WHITE, METAL = (45, 46, 50), (236, 234, 226), (188, 190, 194)
EXACT = {'Lid': (112, 120, 132), 'Base': (84, 91, 102), 'Light_pipe': (170, 220, 255), 'Mic_foam': (58, 58, 64),
         'Speaker_LSM_34MF': (52, 54, 62), 'main_U1': METAL, 'main_J1': METAL, 'main_J8': METAL, 'main_U4': (70, 70, 74),
         'exp_MK1': (205, 180, 110), 'exp_U2': (250, 248, 235), 'main_J3': BLACK, 'main_J6': WHITE, 'exp_J6': WHITE,
         'main_J4': WHITE, 'main_J5': WHITE, 'main_J7': WHITE, 'main_F1': (60, 110, 60)}


def colour(n):
    if n in EXACT: return EXACT[n]
    if 'switch' in n: return BLACK
    if 'green' in n: return (46, 160, 84)
    if 'red' in n: return (206, 52, 48)
    if n.startswith('Spacer'): return WHITE
    ref = n.split('_')[-1]
    if ref.startswith('C'): return (190, 160, 120)
    if ref[0] in 'RUQF': return BLACK
    return (150, 152, 156)


def scene(fn, az, el, size, parts, offset=lambda n: (0, 0, 0), margin=0.04, hide=()):
    a, e = math.radians(az), math.radians(el)
    right = np.array([-math.sin(a), math.cos(a), 0])
    back = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])    # towards the viewer
    up = np.cross(back, right)
    cam = np.stack([right, up, back])
    P = {n: MESH[n][0] + np.array(offset(n), float) for n in MESH if parts(n)}
    allp = np.vstack([p @ cam.T for p in P.values()])
    lo, hi = allp[:, :2].min(0), allp[:, :2].max(0)
    W = size * SS
    k = W * (1 - 2 * margin) / (hi - lo)[0]
    H = int((hi - lo)[1] * k + 2 * margin * W)
    zb, col, ids = np.full((H, W), -1e9), np.zeros((H, W, 3)), np.zeros((H, W), int)
    nrm = np.zeros((H, W, 3))
    key = np.array([.45, .35, .82]) @ np.stack([right, up, back]); key /= np.linalg.norm(key)
    for idn, (n, p) in enumerate(P.items(), 1):
        f = MESH[n][1]
        q = p @ cam.T
        s = np.c_[(q[:, 0] - lo[0]) * k + margin * W, H - ((q[:, 1] - lo[1]) * k + margin * W), q[:, 2]]
        fn3 = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
        ln = np.linalg.norm(fn3, axis=1); ok = ln > 1e-12
        f, fn3, ln = f[ok], fn3[ok], ln[ok]
        fn3 = fn3 / ln[:, None]
        # smooth normals: average neighbours that differ by less than about 30 degrees (vertices merged by position)
        key3 = {}; vid = np.array([key3.setdefault(tuple(np.round(x, 3)), len(key3)) for x in p])
        inc = [[] for _ in key3]
        for t, tri in enumerate(vid[f]):
            for v in tri: inc[v].append(t)
        base = np.array(colour(n), float)
        lo3, hi3 = p.min(0), p.max(0)
        for t in range(len(f)):
            S = s[f[t]]
            if fn3[t] @ back <= 0: continue
            x0, y0 = np.maximum(np.floor(S[:, :2].min(0)).astype(int), 0)
            x1, y1 = np.ceil(S[:, :2].max(0)).astype(int); x1, y1 = min(x1, W - 1), min(y1, H - 1)
            if x0 > x1 or y0 > y1: continue
            d = (S[1, 1] - S[2, 1]) * (S[0, 0] - S[2, 0]) + (S[2, 0] - S[1, 0]) * (S[0, 1] - S[2, 1])
            if abs(d) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            A = ((S[1, 1] - S[2, 1]) * (X - S[2, 0]) + (S[2, 0] - S[1, 0]) * (Y - S[2, 1])) / d
            B = ((S[2, 1] - S[0, 1]) * (X - S[2, 0]) + (S[0, 0] - S[2, 0]) * (Y - S[2, 1])) / d
            C = 1 - A - B
            z = A * S[0, 2] + B * S[1, 2] + C * S[2, 2]
            m = (A >= -1e-6) & (B >= -1e-6) & (C >= -1e-6) & (z > zb[Y, X])
            if not m.any(): continue
            vn = []
            for v in vid[f[t]]:
                g = fn3[inc[v]]; g = g[g @ fn3[t] > .87]; g = g.sum(0); vn.append(g / np.linalg.norm(g))
            N = A[m][:, None] * vn[0] + B[m][:, None] * vn[1] + C[m][:, None] * vn[2]
            N /= np.linalg.norm(N, axis=1)[:, None]
            c = np.broadcast_to(base, N.shape)
            if n.endswith('_PCB'):
                if abs(fn3[t][2]) > .9:
                    w = A[m][:, None] * p[f[t][0]] + B[m][:, None] * p[f[t][1]] + C[m][:, None] * p[f[t][2]]
                    u = (w - lo3) / (hi3 - lo3); top = fn3[t][2] > 0
                    T = TEX[n, 'top' if top else 'bottom']
                    ux = u[:, 0] if top else 1 - u[:, 0]
                    c = T[np.clip(((1 - u[:, 1]) * T.shape[0]).astype(int), 0, T.shape[0] - 1), np.clip((ux * T.shape[1]).astype(int), 0, T.shape[1] - 1)]
                else: c = np.broadcast_to((150., 140., 95.), N.shape)
            light = .42 + .58 * np.clip(N @ key, 0, 1) + .10 * np.clip(N[:, 2], 0, 1)
            r = 2 * (N @ key)[:, None] * N - key
            spec = np.clip(r @ back, 0, 1) ** 24 * 34
            yy, xx = Y[m], X[m]
            zb[yy, xx] = z[m]; ids[yy, xx] = idn; nrm[yy, xx] = N
            col[yy, xx] = c * light[:, None] + spec[:, None]
    # contact shading from the depth buffer, then thin outlines where part, depth or direction changes
    occ = np.zeros((H, W)); vis = ids > 0
    for r in (6, 14, 28):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            z2 = np.roll(zb, (dy * r, dx * r), (0, 1)); dz = z2 - zb
            occ += ((dz > .25 + r / k) & (dz < 9)) * 1.0
    col *= (1 - .32 * occ / 24)[..., None]
    edge = np.zeros((H, W), bool)
    for ax in (0, 1):
        i2, z2, n2 = np.roll(ids, 1, ax), np.roll(zb, 1, ax), np.roll(nrm, 1, ax)
        edge |= (i2 != ids) | (vis & (abs(z2 - zb) > 1.2)) | (vis & (i2 == ids) & ((n2 * nrm).sum(-1) < .6))
    col[edge & vis] *= .62
    a = vis * 255.0
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), a]).astype(np.uint8), 'RGBA')
    im = im.resize((W // SS, H // SS), Image.LANCZOS)
    im.save(os.path.join(OUT, fn), optimize=True); print(fn, im.size)


def board_pair(name, fn, height, vertical=False):
    a, b = (crop('%s-%s' % (name, s)) for s in ('top', 'bottom'))
    def fit(i): return i.resize((round(i.width * height / i.height), height), Image.LANCZOS)
    a, b = fit(a), fit(b); g = height // 12
    im = (Image.new('RGBA', (max(a.width, b.width), 2 * height + g)) if vertical else Image.new('RGBA', (a.width + b.width + g, height)))
    im.paste(a, (0, 0)); im.paste(b, (0, height + g) if vertical else (a.width + g, 0))
    im.save(os.path.join(OUT, fn), optimize=True); print(fn, im.size)


def explode(n):
    if n == 'Lid': return (0, 0, 92)
    if n == 'Light_pipe': return (0, 0, 112)
    if n == 'Mic_foam': return (0, 0, 66)
    if n.startswith('exp_'): return (0, 0, 46)
    if n.startswith('main_'): return (0, 0, 22)
    if n.startswith('Spacer'): return (0, 0, 10)
    if n.startswith('Speaker'): return (0, 0, -32)
    if n.startswith('Button'): return (-26 if 'west' in n else 26, 0, 46)
    return (0, 0, 0)


want = sys.argv[3:]
if not want or 'device' in want: scene('device.png', -62, 34, 1200, lambda n: True)
if not want or 'exploded' in want: scene('exploded.png', -62, 24, 1100, lambda n: True, explode)
if not want or 'boards' in want:
    board_pair('mainboard', 'boards-mainboard.png', 1100)
    board_pair('expansion', 'boards-expansion.png', 460)
