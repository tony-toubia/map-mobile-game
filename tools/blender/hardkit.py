"""Hard-surface parts for sculptkit: bevelled plates, turned parts and helmet shells.

Every part is made twice from the same formula: a dense copy with panel lines,
bolts, scratches and edge wear, and a light copy that the detail is baked onto.
"""
from sculptkit import *  # noqa: F401,F403
from sculptkit import Creature, cells, fbm, hexcol, mix, noise, np, smooth

BARE = hexcol(0x9aa0a4)
DUST = hexcol(0x6a5a44)
ROUGH = {'paint': 0.52, 'steel': 0.36, 'poly': 0.74, 'cloth': 0.95, 'lens': 0.14}


def basis(out, up):
    z = np.array(out, float) / np.linalg.norm(out)
    y = np.array(up, float)
    y = y - z * y.dot(z)
    y /= np.linalg.norm(y)
    return np.stack([np.cross(y, z), y, z], 1)


def weather(p, base, kind, edge, groove, seed, wear=1.0):
    """Paint, chips, scratches and dust. Returns colour and roughness."""
    col = np.tile(base, (len(p), 1)) if base.ndim == 1 else base.copy()
    big, fine = fbm(p * 9, 3, seed), fbm(p * 46, 3, seed + 4)
    col = col * (1 + 0.35 * big + 0.18 * fine)[:, None]
    rough = np.full(len(p), ROUGH[kind]) + 0.12 * big + 0.08 * fine
    if kind in ('paint', 'steel'):
        chip = smooth(0.62, 0.78, edge * 0.8 + 0.75 * fine + 0.25 * big) * wear
        scratch = (1 - smooth(0.0, 0.05, np.abs(noise(p * np.array([60, 9, 24]) + 5, seed + 9)))) * smooth(0.12, 0.3, big) * 0.5 * wear
        c = np.maximum(chip, scratch)
        col, rough = mix(col, BARE, c), mix(rough, 0.34, c)
    col = col * (1 - 0.72 * groove)[:, None]
    dust = smooth(0.75, 0.0, p[:, 1]) * smooth(-0.25, 0.35, big + 0.4 * fine) * 0.55
    return mix(col, DUST, dust), np.clip(mix(rough + 0.25 * groove, 0.9, dust), 0.1, 1)


class Armoured(Creature):
    """A creature that also takes hard parts. Sizes are in metres."""
    seed = 0

    def _add(self, bone, hv, hf, lv, lf, col, rough, glow):
        self.part(bone, (hv, hf), (lv, lf), np.clip(col, 0, 1), np.stack([rough * 0, rough, glow], 1))

    # ---- plates

    @staticmethod
    def _axis(half, R, step):
        flat = max(half - R, 1e-4)
        if step is None:
            return lambda n: np.concatenate([[-half], np.linspace(-flat, flat, n + 1), [half]])
        k = np.linspace(0, 1, 5)[1:] * R
        return np.concatenate([-(flat + k[::-1]), np.linspace(-flat, flat, max(2, int(2 * flat / step)) + 1), flat + k])

    @staticmethod
    def _box(ax):
        """Closed grid box from three coordinate lists."""
        V, F, base = [], [], 0
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            for side in (0, -1):
                a, b = np.meshgrid(ax[j], ax[k], indexing='ij')
                v = np.empty((a.size, 3))
                v[:, i], v[:, j], v[:, k] = ax[i][side], a.ravel(), b.ravel()
                n, m = a.shape
                g = base + np.arange(n * m).reshape(n, m)
                q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
                F.append(q if side else q[:, ::-1])
                V.append(v)
                base += n * m
        V, F = np.vstack(V), np.vstack(F)
        _, first, inv = np.unique(np.round(V, 6), axis=0, return_index=True, return_inverse=True)
        return V[first], inv.reshape(-1)[F]

    def slab(self, bone, size, pos, out=(0, 0, 1), up=(0, 1, 0), col=0x808080, kind='paint', r=0.3, bend=(0, 0), taper=(0, 0), shear=0.0, cut=0.0, lines=(), bolts=(), lights=(), vents=(), bands=(), seg=(2, 2), glow=0.0, wear=1.0):
        """Bevelled plate. out = facing, up = its top. Detail positions run -1..1 across the face.

        bend: how fast the plate curves away from its facing, across and along.
        cut: chamfered corners. lines: ('v', x), ('h', y), ('r', x0, y0, x1, y1) or ('d', x0, y0, x1, y1).
        """
        Armoured.seed += 1
        seed, half = Armoured.seed, np.array(size, float) / 2
        R = half.min() * 2 * min(r, 0.5)
        B, pos = basis(out, up), np.array(pos, float)

        def shape(q, disp=None):
            core = np.clip(q, -(half - R), half - R)
            d = q - core
            L = np.linalg.norm(d, axis=1)[:, None]
            n = d / np.maximum(L, 1e-9)
            q = core + n * R
            if disp is not None:
                q = q + n * disp(core + n * R, n)[:, None]
            x, y = q[:, 0].copy(), q[:, 1].copy()
            if cut:
                k = np.maximum(1, (np.abs(x) / half[0] + np.abs(y) / half[1]) / (2 - cut))
                x, y = x / k, y / k
            ty = y / half[1]
            x = x * (1 + taper[0] * ty) + shear * y
            z = q[:, 2] * (1 + taper[1] * ty) - bend[0] * x * x - bend[1] * y * y
            return np.stack([x, y, z], 1) @ B.T + pos

        info = {}

        def disp(q, n):
            face = smooth(0.3, 0.7, np.abs(n[:, 2]))
            u, v = q[:, 0], q[:, 1]
            g, deep, lit = np.zeros(len(q)), np.zeros(len(q)), np.zeros(len(q))
            for l in lines:
                k, a = l[0], np.array(l[1:], float)
                if k == 'v':
                    d = np.abs(u - a[0] * half[0])
                elif k == 'h':
                    d = np.abs(v - a[0] * half[1])
                elif k == 'r':
                    c, h = (a[:2] + a[2:]) / 2 * half[:2], np.abs(a[2:] - a[:2]) / 2 * half[:2]
                    e = np.abs(np.stack([u, v], 1) - c) - h
                    d = np.abs(np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0))
                else:
                    p0, p1 = a[:2] * half[:2], a[2:] * half[:2]
                    w = np.stack([u, v], 1) - p0
                    t = np.clip(w @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)), 0, 1)
                    d = np.linalg.norm(w - t[:, None] * (p1 - p0), axis=1)
                g = np.maximum(g, (1 - smooth(0.0012, 0.0032, d)) * (face if k in 'rd' else 1))
            for x0, y0, x1, y1, *n_ in list(lights) + list(vents):
                c, h = np.array([x0 + x1, y0 + y1]) / 2 * half[:2], np.abs([x1 - x0, y1 - y0]) / 2 * half[:2]
                e = (np.abs(np.stack([u, v], 1) - c) - h).max(1)
                inside = (1 - smooth(-0.0012, 0.0012, e)) * face
                if n_:
                    inside = inside * smooth(-0.1, 0.35, np.sin((v / half[1] - y0) / (y1 - y0) * np.pi * 2 * n_[0]))
                    deep = np.maximum(deep, inside)
                else:
                    lit = np.maximum(lit, inside)
            bump = np.zeros(len(q))
            for bx, by in bolts:
                d = np.hypot(u - bx * half[0], v - by * half[1])
                bump += (1 - smooth(0.0042, 0.0058, d)) * face
                g = np.maximum(g, (1 - smooth(0.0008, 0.0022, np.abs(d - 0.0072))) * face * 0.8)
            two = np.sort(np.abs(n), 1)[:, 1] / 0.707
            info.update(g=np.maximum(g, deep), lit=lit, edge=np.clip(two, 0, 1), u=u / half[0], v=v / half[1], bump=bump)
            return -0.003 * g - 0.007 * deep - 0.002 * lit + 0.0025 * bump

        step = 0.0026 if half.max() < 0.12 else 0.0036
        hv, hf = self._box([self._axis(h, R, step) for h in half])
        lo = [self._axis(h, R, None) for h in half]
        lv, lf = self._box([lo[0](seg[0]), lo[1](seg[1]), lo[2](1)])
        p = shape(hv, disp)
        base = np.tile(hexcol(col), (len(p), 1))
        for axis, a, b, c in bands:                       # painted stripes
            t = info['u'] if axis == 'x' else info['v'] if axis == 'y' else info['u'] + info['v']
            base = mix(base, hexcol(c), smooth(a - 0.015, a + 0.015, t) * (1 - smooth(b - 0.015, b + 0.015, t)))
        c, rough = weather(p, base, kind, info['edge'], info['g'], seed, wear)
        c = mix(c, BARE * 0.7, info['bump'] * 0.8)
        lit = np.maximum(info['lit'], glow)
        c = mix(c, hexcol(0xdfe6ea), lit * 0.8)
        self._add(bone, p, hf, shape(lv), lf, c, mix(rough, 0.2, lit), lit * 0.95)

    def guard(self, bone, a, b, t0, t1, R, out, width, thick=0.022, **kw):
        """Curved plate lying along a limb that runs from a to b and has radius R."""
        a, b = np.array(a, float), np.array(b, float)
        ax = b - a
        o = np.array(out, float)
        o = o - ax * o.dot(ax) / ax.dot(ax)
        o /= np.linalg.norm(o)
        kw.setdefault('bend', (0.42 / R, 0))
        kw.setdefault('seg', (4, 2))
        self.slab(bone, (width, np.linalg.norm(ax) * (t1 - t0), thick), a + ax * (t0 + t1) / 2 + o * (R + thick * 0.35), o, -ax, **kw)

    # ---- turned parts

    def lathe(self, bone, a, b, profile, col=0x4b535b, kind='steel', sides=14, bands=(), knurl=None, wear=1.0):
        """Turned part along a-b. profile = [(t, radius)...]; bands = [(t0, t1, colour, kind, glow)]."""
        Armoured.seed += 1
        seed = Armoured.seed
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        ax = (b - a) / L
        ref = np.array([0.0, 1, 0]) if abs(ax[1]) < 0.8 else np.array([0.0, 0, 1])
        x = np.cross(ref, ax)
        x /= np.linalg.norm(x)
        y = np.cross(ax, x)
        prof = np.array(profile, float)

        def turn(pr, n):
            th = np.linspace(0, 2 * np.pi, n, endpoint=False)
            ring = np.cos(th)[:, None] * x + np.sin(th)[:, None] * y
            body = pr[(pr[:, 1] > 1e-6)]
            v = (a + ax * L * body[:, 0][:, None])[:, None] + ring[None] * body[:, 1][:, None, None]
            m = len(body)
            i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij')
            k = (j + 1) % n
            f = np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4).tolist()
            v = np.vstack([v.reshape(-1, 3), a + ax * L * pr[0, 0], a + ax * L * pr[-1, 0]])
            c0, c1 = m * n, m * n + 1
            f += [(q, c0, (q + 1) % n) for q in range(n)] + [((m - 1) * n + q, (m - 1) * n + (q + 1) % n, c1) for q in range(n)]
            return v, f, np.concatenate([np.repeat(body[:, 0], n), [pr[0, 0], pr[-1, 0]]]), np.concatenate([np.tile(th, m), [0, 0]])

        # Dense profile with small rounded shoulders.
        d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(prof[:, 0]) * L, np.diff(prof[:, 1])))])
        s = np.linspace(0, d[-1], max(24, int(d[-1] / 0.0022)))
        t, r = np.interp(s, d, prof[:, 0]), np.interp(s, d, prof[:, 1])
        ker = np.array([1, 2, 1]) / 4
        for _ in range(2):
            t[1:-1], r[1:-1] = np.convolve(t, ker, 'valid'), np.convolve(r, ker, 'valid')
        hv, hf, ht, th = turn(np.stack([t, np.maximum(r, 2e-6)], 1), 56)
        lv, lf, *_ = turn(prof, sides)
        g = np.zeros(len(hv))
        if knurl:
            t0, t1, n = knurl
            inside = (ht > t0) & (ht < t1)
            g = np.where(inside, smooth(0.1, 0.6, np.sin(th * n)), 0)
            rad = hv - (a + np.outer((hv - a) @ ax, ax))
            hv = hv - rad / np.maximum(np.linalg.norm(rad, axis=1), 1e-6)[:, None] * (g * 0.003)[:, None]
        c = np.tile(hexcol(col), (len(hv), 1))
        c, rough = weather(hv, c, kind, np.zeros(len(hv)), g, seed, wear)
        glow = np.zeros(len(hv))
        for t0, t1, bc, bk, bg in bands:
            w = ((ht >= t0) & (ht <= t1)).astype(float)
            c2, r2 = weather(hv, hexcol(bc), bk, np.zeros(len(hv)), g, seed + 50, wear)
            c, rough, glow = mix(c, c2, w), mix(rough, r2, w), np.maximum(glow, w * bg)
        self._add(bone, hv, hf, lv, lf, c, rough, glow)

    def lens(self, bone, a, b, r, col, rim=0x23272b, glow=0.9, sides=14):
        """Round eyepiece facing from a to b."""
        self.lathe(bone, a, b, [(0, r * 1.15), (0.75, r * 1.22), (1.0, r * 1.12), (1.0, r * 0.94), (0.86, r * 0.88), (0.95, 0)], rim, 'steel', sides, [(0.0, 0.0, col, 'lens', 0)])
        n = np.array(b, float) - np.array(a, float)
        a = np.array(a, float) + n * 0.7
        self.lathe(bone, a, a + n * 0.32, [(0, r * 0.9), (0.45, r * 0.72), (0.85, r * 0.36), (1, 0)], col, 'lens', sides, [(0, 1, col, 'lens', glow)], wear=0)

    def hose(self, bone, pts, r, col=0x1c1f22, rings=26, sides=7, segs=9):
        def bump(t, a):
            return 0.14 * smooth(-0.3, 0.6, np.sin(t * rings * 6.283))
        hv, hf, uv = tube(pts, r, r, 20, 130, 1.0, 1.0, bump)
        lv, lf, _ = tube(pts, r * 1.05, r * 1.05, sides, segs)
        c, rough = weather(hv, hexcol(col), 'poly', np.zeros(len(hv)), 1 - smooth(-0.5, 0.3, np.sin(uv[:, 0] * rings * 6.283)), 7)
        self._add(bone, hv, hf, lv, lf, c, rough, rough * 0)

    # ---- helmet shells

    def shell(self, bone, center, radii, fn=None, power=2.5, paint=None, low=(20, 13), kind='paint', col=0x808080, wear=1.0):
        """Closed rounded form. fn(direction) -> (radius scale, groove 0..1); paint(direction) -> (colour, amount)."""
        Armoured.seed += 1
        seed, center, radii = Armoured.seed, np.array(center, float), np.array(radii, float)

        def make(n, m, detail):
            v, f = ellipsoid((0, 0, 0), (1, 1, 1), n, m)
            key, inv = np.unique(np.round(v, 6), axis=0, return_inverse=True)
            f = [tuple(dict.fromkeys(inv.reshape(-1)[list(q)].tolist())) for q in f]
            f = [q for q in f if len(q) > 2]
            d = key / np.linalg.norm(key, axis=1)[:, None]
            r = (np.abs(d) ** power).sum(1) ** (-1 / power)
            k, g = fn(d) if fn else (1, np.zeros(len(d)))
            p = d * (r * k)[:, None] * radii
            if detail:
                p = p - d * (0.003 * g)[:, None]
            return p + center, f, d, g
        hv, hf, d, g = make(150, 96, True)
        lv, lf, *_ = make(*low, False)
        base = np.tile(hexcol(col), (len(hv), 1))
        for c, a in (paint(d) if paint else ()):
            base = mix(base, hexcol(c), a)
        c, rough = weather(hv, base, kind, np.zeros(len(hv)), g, seed, wear)
        self._add(bone, hv, hf, lv, lf, c, rough, rough * 0)


def line(x, w=0.018):
    """Groove where x crosses zero."""
    return 1 - smooth(w * 0.45, w, np.abs(x))
