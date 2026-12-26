"""Sculpt, reduce, bake, rig and export a creature with Blender.

Model space is the game's: metres, +Y up, facing +Z. A creature is a skeleton,
a list of soft "muscles" that melt into each other, hard parts (horns, teeth,
wings), and a `skin` function that adds surface detail to the dense sculpt.
"""
import os
import bpy
import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.measure import label, marching_cubes

DRAFT = bool(os.environ.get('DRAFT'))      # quick, rough builds while designing
SIZE = 1024 if DRAFT else 2048             # baked texture size


def hexcol(h):
    """sRGB hex to linear RGB."""
    c = np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)
    return a + (b - a) * (t[:, None] if np.ndim(a) > np.ndim(t) or np.ndim(b) > np.ndim(t) or (np.ndim(b) == 1 and len(b) == 3) else t)


# ------------------------------------------------------------------ noise

def _hash(i, seed):
    n = (i[..., 0].astype(np.int64) * 73856093) ^ (i[..., 1].astype(np.int64) * 19349663) ^ (i[..., 2].astype(np.int64) * 83492791) ^ (seed * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177 & 0x7FFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFF) / 0xFFFFF


def noise(p, seed=0):
    """Smooth value noise in -1..1."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for c in np.ndindex(2, 2, 2):
        c = np.array(c)
        w = np.prod(np.where(c, f, 1 - f), axis=-1)
        out = out + w * _hash(i + c, seed)
    return out * 2 - 1


def fbm(p, octaves=4, seed=0):
    s, a = 0, 0.5
    for o in range(octaves):
        s = s + a * noise(p, seed + o)
        p, a = p * 2.03 + 11.7, a * 0.5
    return s


def cells(p, seed=0):
    """Cellular noise: distance to the nearest point, gap to the second, cell id 0..1."""
    i = np.floor(p).astype(np.int64)
    d1 = np.full(len(p), 9.0)
    d2 = d1.copy()
    cid = np.zeros(len(p))
    for c in np.ndindex(3, 3, 3):
        j = i + np.array(c) - 1
        q = j + np.stack([_hash(j, seed + k) for k in (1, 2, 3)], -1) * 0.86 + 0.07
        d = np.linalg.norm(q - p, axis=1)
        near = d < d1
        d2 = np.where(near, d1, np.minimum(d2, d))
        cid = np.where(near, _hash(j, seed + 9), cid)
        d1 = np.where(near, d, d1)
    return d1, d2 - d1, cid


# ------------------------------------------------------------------ geometry helpers

def spline(points, n):
    """Catmull-Rom through points, n+1 samples."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for t in np.linspace(0, len(p) - 3, n + 1):
        i = min(int(t), len(p) - 4)
        f = t - i
        a, b, c, d = p[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)


def tube(points, r0, r1, sides, segs, flat=1.0, power=0.8, bump=None):
    """Tapered tube with a closed tip. Returns verts, faces and per-vertex (t, angle)."""
    c = spline(points, segs)
    tan = np.gradient(c, axis=0)
    tan /= np.linalg.norm(tan, axis=1)[:, None]
    ref = np.array([0.0, 0, 1]) if abs(tan[0][2]) < 0.8 else np.array([1.0, 0, 0])
    V, UV = [], []
    n = np.cross(tan[0], ref)
    for i in range(segs + 1):
        n = n - tan[i] * n.dot(tan[i])
        n /= np.linalg.norm(n)
        b = np.cross(tan[i], n)
        t = i / segs
        for j in range(sides):
            a = 2 * np.pi * j / sides
            r = r0 + (r1 - r0) * t ** power
            if bump is not None:
                r *= 1 + bump(t, a)
            V.append(c[i] + n * np.cos(a) * r + b * np.sin(a) * r * flat)
            UV.append((t, a))
    F = []
    for i in range(segs):
        for j in range(sides):
            k = (j + 1) % sides
            F.append((i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j))
    V.append(c[-1] + tan[-1] * r1)
    UV.append((1, 0))
    for j in range(sides):
        F.append((segs * sides + j, segs * sides + (j + 1) % sides, len(V) - 1))
    return np.array(V), F, np.array(UV)


def ellipsoid(center, radii, seg, ring):
    V, F = [], []
    for i in range(ring + 1):
        for j in range(seg):
            u, v = np.pi * i / ring, 2 * np.pi * j / seg
            V.append(np.array(center) + np.array([np.sin(u) * np.cos(v), np.cos(u), np.sin(u) * np.sin(v)]) * radii)
    for i in range(ring):
        for j in range(seg):
            k = (j + 1) % seg
            F.append((i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j))
    return np.array(V), F


def to_blender(v):
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def from_blender(v):
    return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def make_object(name, v, faces):
    m = bpy.data.meshes.new(name)
    m.from_pydata(to_blender(np.asarray(v)).tolist(), [], [tuple(int(i) for i in f) for f in faces])
    m.validate()
    m.shade_smooth()
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    return o


def coords(o):
    a = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get('co', a)
    return from_blender(a.reshape(-1, 3))


def set_coords(o, v):
    o.data.vertices.foreach_set('co', to_blender(v).ravel())
    o.data.update()


def normals(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertex_normals.foreach_get('vector', a)
    return from_blender(a.reshape(-1, 3))


def paint(o, name, rgb):
    a = o.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.hstack([np.clip(rgb, 0, 1), np.ones((len(rgb), 1))]).astype(np.float32).ravel())


def only(*objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def modifier(o, kind, **kw):
    m = o.modifiers.new('m', kind)
    for k, v in kw.items():
        setattr(m, k, v)
    only(o)
    bpy.ops.object.modifier_apply(modifier=m.name)


# ------------------------------------------------------------------ creature

class Creature:
    def __init__(self, name, bones, voxel=0.022, body_tris=15000, blend=0.1, follow=1.0, cage=None, parts_cage=0.03, sharp=34, joint=22, mirrored=True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.bones, self.voxel, self.body_tris, self.blend = name, bones, voxel, body_tris, blend
        self.order = list(bones)
        self.follow, self.cage = follow, cage or voxel * 2.4     # how closely the reduced mesh tracks fine relief
        self.parts_cage, self.mirrored = parts_cage, mirrored
        self.sharp, self.joint = sharp, joint                    # falloff of colour between muscles, and of skin weights
        self.shapes, self.parts = [], []

    # ---- authoring

    def m(self, bone, a, b=None, r=0.1, r2=None, col=0x808080, k=None, sq=None, plate=0.0, glow=0.0, cut=False):
        """One muscle: a tapered capsule from a to b, or a ball. cut=True carves instead."""
        self.shapes.append(dict(bone=self.order.index(bone), a=np.array(a, float), b=np.array(b if b is not None else a, float), ra=r, rb=r if r2 is None else r2,
                                col=hexcol(col), k=self.blend if k is None else k, sq=None if sq is None else np.array(sq, float), plate=plate, glow=glow, cut=cut))

    def part(self, bone, high, low, col, mask):
        """Hard part. high/low are (verts, faces); col is Nx3; mask is Nx3 (unused, roughness, glow)."""
        self.parts.append((self.order.index(bone), high, low, np.asarray(col), np.asarray(mask)))

    def horn(self, bone, pts, r, r2=0.006, base=0x3a2c26, tip=0xd8c6a0, rings=16, depth=0.07, sides=9, segs=10, flat=1.0, rough=0.45, glow=0.0, power=0.8, seed=1):
        def bump(t, a):
            return depth * (np.sin(t * rings * 6.283 + np.sin(a * 2 + seed) * 0.5) * 0.5 * (1 - t) + 0.35 * np.sin(a * 9 + np.sin(t * 7 + seed) * 2))
        hv, hf, uv = tube(pts, r, r2, 36, 110, flat, power, bump)
        lv, lf, _ = tube(pts, r, r2, sides, segs, flat, power)
        t = uv[:, 0]
        g = smooth(0.0, 0.75, t + 0.12 * noise(hv * 14, seed))
        col = mix(np.tile(hexcol(base), (len(hv), 1)), hexcol(tip), g)
        groove = 0.5 + 0.5 * np.sin(t * rings * 6.283 + np.sin(uv[:, 1] * 2 + seed) * 0.5)
        col = col * (0.62 + 0.38 * groove)[:, None] * (0.85 + 0.3 * noise(hv * 30, seed + 3)[:, None] * 0.5 + 0.1)
        self.part(bone, (hv, hf), (lv, lf), col, np.stack([t * 0, np.full(len(t), rough) - 0.12 * g, np.full(len(t), glow)], 1))

    def ball(self, bone, c, r, col, glow=1.0, rough=0.2):
        r = np.ones(3) * r
        hv, hf = ellipsoid(c, r, 32, 20)
        self.part(bone, (hv, hf), ellipsoid(c, r, 10, 7), np.tile(hexcol(col), (len(hv), 1)), np.tile([0, rough, glow], (len(hv), 1)))

    def rock(self, bone, c, r, seed, cols, squash=(1, 0.8, 1), detail=700, skin=None, up=None):
        """A faceted boulder: a sphere cut by planes, weathered, then reduced."""
        rng = np.random.default_rng(seed)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
        o = bpy.context.object
        d = coords(o)
        rad = np.full(len(d), 1.05)
        for _ in range(13):
            n = rng.normal(size=3)
            n /= np.linalg.norm(n)
            k = d @ n
            rad = np.where(k > 0.05, np.minimum(rad, rng.uniform(0.62, 0.95) / np.maximum(k, 0.05)), rad)
        w = d * r + seed * 3.1
        rough = fbm(w * 5 + 3, 4, seed) * 0.13 + fbm(w * 22, 3, seed + 5) * 0.045
        v = d * (rad + rough)[:, None] * np.array(squash) * r
        a, b = rng.uniform(0, 6.28, 2)
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]) @ np.array([[1, 0, 0], [0, np.cos(b * 0.1), -np.sin(b * 0.1)], [0, np.sin(b * 0.1), np.cos(b * 0.1)]])
        if up is not None:                                # lay the slab flat against a surface
            u = np.array(up, float) / np.linalg.norm(up)
            s = np.cross(u, [0, 0, 1.0])
            s /= np.linalg.norm(s)
            R = np.stack([s, u, np.cross(s, u)], 1) @ np.array([[np.cos(a * 0.08), 0, np.sin(a * 0.08)], [0, 1, 0], [-np.sin(a * 0.08), 0, np.cos(a * 0.08)]])
        v = v @ R.T + np.array(c)
        faces = [tuple(p.vertices) for p in o.data.polygons]
        set_coords(o, v)
        nrm = normals(o)
        modifier(o, 'DECIMATE', ratio=min(1, detail / len(o.data.polygons)))
        low = (coords(o), [tuple(p.vertices) for p in o.data.polygons])
        bpy.data.objects.remove(o)
        base = hexcol(cols[seed % len(cols)])
        col = np.tile(base, (len(v), 1)) * (0.8 + 1.6 * fbm(w * 7, 3, seed + 2) + 1.2 * rough)[:, None]
        mask = np.tile([0, 0.85, 0.0], (len(v), 1))
        if skin:
            col, mask = skin(v, nrm, col, mask)
        self.part(bone, (v, faces), low, col, mask)

    def sheet(self, weights, outline, col, edge, seed=1, bulge=0.12, glow=0.25, ribs=5, thick=0.016):
        """Torn membrane between a root line and an outer curve. outline = (inner pts, outer pts)."""
        def build(nu, nv, detail):
            A, B = spline(outline[0], nu), spline(outline[1], nu)
            u = np.repeat(np.linspace(0, 1, nu + 1), nv + 1)
            v = np.tile(np.linspace(0, 1, nv + 1), nu + 1)
            p = np.repeat(A, nv + 1, 0) * (1 - v)[:, None] + np.repeat(B, nv + 1, 0) * v[:, None]
            rib = np.abs(np.sin(u * np.pi * ribs))
            p[:, 1] += (rib - 0.6) * 0.16 * v ** 3          # scalloped trailing edge
            p[:, 2] -= np.sin(v * np.pi) * bulge * rib
            F = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
            o = make_object('s', p, F)
            n = normals(o)
            bpy.data.objects.remove(o)
            vein = 1 - smooth(0.0, 0.13, rib)
            fine = 1 - smooth(0.0, 0.06, np.abs(noise(np.stack([u * 14, v * 7, u * 0 + seed], 1), seed)))
            t = thick * (1 + (vein * 1.5 + fine * 0.45 if detail else 0)) * (1 - 0.7 * v)
            q = np.vstack([p + n * t[:, None], p - n * t[:, None]])
            N = len(p)
            F2 = F + [tuple(N + i for i in f[::-1]) for f in F]
            rim = [j for j in range(nv)] + [nv + i * (nv + 1) for i in range(nu)] + [nu * (nv + 1) + nv - j for j in range(nv)] + [(nu - i) * (nv + 1) for i in range(nu)]
            F2 += [(rim[i], rim[(i + 1) % len(rim)], N + rim[(i + 1) % len(rim)], N + rim[i]) for i in range(len(rim))]
            return q, F2, np.tile(u, 2), np.tile(v, 2), np.tile(vein, 2), np.tile(fine, 2)
        hv, hf, u, v, vein, fine = build(150, 60, True)
        lv, lf, *_ = build(4 * ribs, 5, False)
        c = mix(np.tile(hexcol(col), (len(hv), 1)), hexcol(edge), smooth(0.45, 1.0, v + 0.25 * noise(hv * 5, seed)) * 0.8) * (0.75 + 0.5 * vein + 0.25 * fine)[:, None]
        self.parts.append((weights, (hv, hf), (lv, lf), c, np.stack([v * 0, np.full(len(v), 0.55), np.clip(fine * glow * (0.35 + v) + vein * glow * 0.5, 0, 1)], 1)))

    # ---- evaluation

    @staticmethod
    def dist(s, p):
        ab = s['b'] - s['a']
        bb = ab @ ab
        t = np.clip(((p - s['a']) @ ab) / bb, 0, 1) if bb > 0 else np.zeros(p.shape[:-1])
        d = p - s['a'] - t[..., None] * ab
        r = s['ra'] + (s['rb'] - s['ra']) * t
        if s['sq'] is None:
            return np.linalg.norm(d, axis=-1) - r
        return (np.linalg.norm(d / s['sq'], axis=-1) - r) * s['sq'].min()

    def surface(self):
        solid = [s for s in self.shapes if not s['cut']]
        ext = lambda s: max(s['ra'], s['rb']) * (1 if s['sq'] is None else s['sq'].max())
        lo = np.min([np.minimum(s['a'], s['b']) - ext(s) for s in solid], 0) - 0.12
        hi = np.max([np.maximum(s['a'], s['b']) + ext(s) for s in solid], 0) + 0.12
        n = np.ceil((hi - lo) / self.voxel).astype(int)
        D = np.full(n, 0.3, np.float32)
        for s in self.shapes:
            pad = ext(s) + s['k'] + 0.06
            i0 = np.maximum(0, np.floor((np.minimum(s['a'], s['b']) - pad - lo) / self.voxel).astype(int))
            i1 = np.minimum(n, np.ceil((np.maximum(s['a'], s['b']) + pad - lo) / self.voxel).astype(int))
            g = np.stack(np.meshgrid(*[lo[i] + np.arange(i0[i], i1[i]) * self.voxel for i in range(3)], indexing='ij'), -1)
            e = self.dist(s, g)
            box = tuple(slice(a, b) for a, b in zip(i0, i1))
            d, k = D[box], s['k']
            if s['cut']:
                h = np.maximum(k - np.abs(-e - d), 0) / k
                D[box] = np.maximum(d, -e) + h * h * k * 0.25
            else:
                h = np.maximum(k - np.abs(e - d), 0) / k
                D[box] = np.minimum(d, e) - h * h * k * 0.25
        # Drop loose crumbs that no muscle connects to the body.
        lab = label(D < 0)
        size = np.bincount(lab.ravel())
        size[0] = 0
        D[np.isin(lab, np.nonzero(size < size.max() * 0.01)[0]) & (lab > 0)] = 0.05
        v, f, _, _ = marching_cubes(D, 0.0)
        return v * self.voxel + lo, f[:, ::-1] if self.flipped(v, f, D) else f

    @staticmethod
    def flipped(v, f, D):
        """Marching cubes winding check: signed volume must be positive."""
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        return np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0

    def attributes(self, p):
        """Blend of colour, plate and glow amounts, the local muscle direction, and carve closeness."""
        tot = np.zeros(len(p))
        col, plate, glow = np.zeros((len(p), 3)), np.zeros(len(p)), np.zeros(len(p))
        axis, best, carve = np.zeros((len(p), 3)), np.full(len(p), 9.0), np.zeros(len(p))
        for s in self.shapes:
            d = self.dist(s, p)
            if s['cut']:
                w = np.exp(-np.maximum(np.abs(d), 0) * 40)
                carve = np.maximum(carve, w)
                w = w * 3
            else:
                w = np.exp(-np.maximum(d, 0) * self.sharp)
                ab = s['b'] - s['a']
                L = np.linalg.norm(ab)
                near = d < best
                best = np.where(near, d, best)
                if L > 0:
                    axis[near] = ab / L
            tot += w
            col += w[:, None] * s['col']
            plate += w * s['plate']
            glow += w * s['glow']
        return dict(col=col / tot[:, None], plate=plate / tot, glow=glow / tot, axis=axis, carve=carve)

    def related(self, a, b):
        A, B = self.order[a], self.order[b]
        return a == b or self.bones[A][0] == B or self.bones[B][0] == A

    def weights(self, p):
        W = np.zeros((len(p), len(self.order)))
        near, own = np.full(len(p), 1e9), np.zeros(len(p), int)
        ds = []
        for s in self.shapes:
            if s['cut']:
                continue
            d = np.maximum(self.dist(s, p), 0)
            raw = self.dist(s, p)
            ds.append((s, d))
            own = np.where(raw < near, s['bone'], own)
            near = np.minimum(raw, near)
        ok = np.array([[self.related(a, b) for b in range(len(self.order))] for a in range(len(self.order))])
        for s, d in ds:
            w = np.exp(-2 * d * self.joint / max(0.25, max(s['ra'], s['rb']) * 1.6))
            W[:, s['bone']] = np.maximum(W[:, s['bone']], np.where(ok[own, s['bone']], w, 0))
        cut4 = np.sort(W, 1)[:, -4][:, None]
        W = np.where(W >= cut4, W, 0)
        return W / W.sum(1)[:, None]

    # ---- pipeline

    def build(self, skin, out, tex=SIZE):
        v, f = self.surface()
        low = make_object('low', v, f)
        modifier(low, 'SMOOTH', factor=0.5, iterations=3)
        high = low.copy()
        high.data = low.data.copy()
        high.name = 'high'
        bpy.context.collection.objects.link(high)
        if not DRAFT:
            modifier(high, 'SUBSURF', levels=1, render_levels=1)
        p, n = coords(high), normals(high)
        A = self.attributes(p)
        disp, col, rough, glow = skin(p, n, A)
        set_coords(high, p + n * disp[:, None])
        paint(high, 'col', col)
        paint(high, 'mask', np.stack([rough, glow, glow * 0], 1))
        # The reduced mesh follows the large forms of the detailed one.
        pl, nl = coords(low), normals(low)
        dl, *_ = skin(pl, nl, self.attributes(pl))
        set_coords(low, pl + nl * (dl * self.follow)[:, None])
        modifier(low, 'DECIMATE', ratio=min(1, self.body_tris / len(low.data.polygons)), use_symmetry=self.mirrored, symmetry_axis='X')
        print(f'{self.name}: sculpt {len(high.data.vertices)} verts, body {len(low.data.polygons)} tris', flush=True)

        W = [self.weights(coords(low))]
        hv, hf, lv, lf, hc, hm = [], [], [], [], [], []
        nh = nl_ = 0
        for bone, (a, fa), (b, fb), c, mk in self.parts:
            hv.append(a); hf += [tuple(nh + i for i in q) for q in fa]; nh += len(a)
            lv.append(b); lf += [tuple(nl_ + i for i in q) for q in fb]; nl_ += len(b)
            hc.append(c); hm.append(mk)
            w = np.zeros((len(b), len(self.order)))
            if callable(bone):
                for k, x in bone(b).items():
                    w[:, self.order.index(k)] = x
            else:
                w[:, bone] = 1
            W.append(w)
        phigh, plow = make_object('phigh', np.vstack(hv), hf), make_object('plow', np.vstack(lv), lf)
        for o in (phigh, plow):
            only(o)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.normals_make_consistent(inside=False)
            bpy.ops.object.mode_set(mode='OBJECT')
        paint(phigh, 'col', np.vstack(hc))
        m = np.vstack(hm)
        paint(phigh, 'mask', np.stack([m[:, 1], m[:, 2], m[:, 0]], 1))
        for o, w in ((low, W[0]), (plow, np.vstack(W[1:]))):
            for i, b in enumerate(self.order):
                g = o.vertex_groups.new(name=b)
                for j in np.nonzero(w[:, i] > 0.004)[0]:
                    g.add([int(j)], float(w[j, i]), 'REPLACE')

        self.unwrap(low, plow)
        maps = self.bake([(high, low, self.cage), (phigh, plow, self.parts_cage)], tex)
        only(low, plow)
        bpy.ops.object.join()
        for o in (high, phigh):
            bpy.data.objects.remove(o)
        self.export(low, maps, out)

    @staticmethod
    def unwrap(low, plow):
        only(low, plow)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=0.0, area_weight=0.2)
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(margin=0.0022, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')

    def bake(self, pairs, tex):
        s = bpy.context.scene
        s.render.engine = 'CYCLES'
        s.cycles.device = 'CPU'
        s.render.bake.use_selected_to_active = True
        s.render.bake.margin = 0                             # islands are padded once, in export
        s.render.bake.use_cage = True                      # rays leave a smoothed shell, so neighbouring faces agree
        s.view_settings.view_transform = 'Standard'
        world = bpy.data.worlds.new('w')
        s.world = world
        maps = {}

        def material(img, attr):
            m = bpy.data.materials.new('bake')
            m.use_nodes = True
            t = m.node_tree
            t.nodes.clear()
            o, e = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeEmission')
            if attr:
                a = t.nodes.new('ShaderNodeVertexColor')
                a.layer_name = attr
                t.links.new(a.outputs['Color'], e.inputs['Color'])
            t.links.new(e.outputs[0], o.inputs['Surface'])
            i = t.nodes.new('ShaderNodeTexImage')
            i.image = img
            t.nodes.active = i
            return m

        for key, kind, attr, samples in (('col', 'EMIT', 'col', 4), ('mask', 'EMIT', 'mask', 4), ('nrm', 'NORMAL', None, 6), ('ao', 'AO', None, 8 if DRAFT else 40)):
            img = bpy.data.images.new(key, tex, tex, float_buffer=True, is_data=True)
            maps[key] = img
            s.cycles.samples = samples
            for hi, lo, cage in pairs:
                for o in (hi, lo):
                    o.data.materials.clear()
                    o.data.materials.append(material(img, attr if o is hi else None))
                only(lo, hi)
                # Hide the other pair, except for occlusion, where everything should shade everything.
                for a, b, _ in pairs:
                    a.hide_render = a is not hi and key != 'ao'
                    b.hide_render = b is not lo
                bpy.ops.object.bake(type=kind, use_clear=False, cage_extrusion=cage, max_ray_distance=cage * 3, margin=0)
        for a, b, _ in pairs:
            a.hide_render = b.hide_render = False
        return maps

    def export(self, low, maps, out):
        px = {k: np.array(i.pixels[:], np.float32).reshape(SIZE_OF(i), -1, 4) for k, i in maps.items()}
        # Spread each island's edge outwards so filtering never picks up an empty pixel.
        i, j = distance_transform_edt(px['nrm'][..., :3].sum(-1) < 1e-4, return_distances=False, return_indices=True)
        px = {k: a[i, j] for k, a in px.items()}
        ao = np.clip(px['ao'][..., 0], 0, 1)
        col = np.clip(px['col'][..., :3] * (0.42 + 0.58 * ao[..., None]), 0, 1)
        srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.maximum(col, 1e-6) ** (1 / 2.4) - 0.055)
        orm = np.stack([ao, px['mask'][..., 0], px['mask'][..., 1]], -1)

        def image(name, rgb, data):
            h, w = rgb.shape[:2]
            i = bpy.data.images.new(name, w, h, is_data=data)
            i.pixels.foreach_set(np.dstack([rgb, np.ones((h, w))]).astype(np.float32).ravel())
            i.update()
            i.pack()
            return i

        half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
        A, N, M = image('albedo', srgb, False), image('normal', np.clip(px['nrm'][..., :3], 0, 1), True), image('orm', half(orm), True)
        m = bpy.data.materials.new(self.name)
        m.use_nodes = True
        t = m.node_tree
        b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        node = lambda i: (lambda n: (setattr(n, 'image', i), n)[1])(t.nodes.new('ShaderNodeTexImage'))
        a, n, o = node(A), node(N), node(M)
        sep, nm = t.nodes.new('ShaderNodeSeparateColor'), t.nodes.new('ShaderNodeNormalMap')
        t.links.new(a.outputs['Color'], b.inputs['Base Color'])
        t.links.new(n.outputs['Color'], nm.inputs['Color'])
        t.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        t.links.new(o.outputs['Color'], sep.inputs['Color'])
        t.links.new(sep.outputs['Green'], b.inputs['Roughness'])
        t.links.new(sep.outputs['Blue'], b.inputs['Metallic'])       # blue carries the glow mask; the game reads it that way
        low.data.materials.clear()
        low.data.materials.append(m)
        for p in low.data.polygons:
            p.material_index = 0

        arm = bpy.data.armatures.new('rig')
        ob = bpy.data.objects.new('rig', arm)
        bpy.context.collection.objects.link(ob)
        only(ob)
        bpy.ops.object.mode_set(mode='EDIT')
        for name, (parent, x, y, z) in self.bones.items():
            e = arm.edit_bones.new(name)
            e.head = (x, -z, y)
            e.tail = (x, -z, y + 0.15)
            if parent:
                e.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        low.parent = ob
        low.name = self.name
        low.modifiers.new('rig', 'ARMATURE').object = ob
        only(ob, low)
        bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_image_format='WEBP', export_image_quality=78, export_tangents=True, export_animations=False, export_yup=True)
        print(f'{self.name}: {len(low.data.polygons)} faces, {os.path.getsize(out) / 1e6:.2f} MB', flush=True)


def SIZE_OF(i):
    return i.size[1]
