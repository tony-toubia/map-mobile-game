"""Builds models/<hunter>.glb: assault, trapper, medic, support.

    python tools/blender/build_hunters.py [assault ...]

A soft undersuit is sculpted first, then armour, helmet, pack and weapon are
added as hard parts. Bones match makeHunter() in js/render/models.js, and the
arms are modelled already holding the weapon.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hardkit import *  # noqa: E402,F403

SIDES = ((1, 'L'), (-1, 'R'))
SUIT, SUIT2, RUBBER, STEEL, DARK, GLOVE = 0x414951, 0x525b63, 0x202327, 0x59626a, 0x24282d, 0x1c1e21
GX, GY = -0.1, 1.33                                     # weapon line

BONES = {
    'hips': (None, 0, 0.98, 0), 'spine': ('hips', 0, 1.14, 0), 'chest': ('spine', 0, 1.34, 0.01), 'head': ('chest', 0, 1.62, 0.02),
    'armL': ('chest', 0.23, 1.48, 0), 'foreL': ('armL', 0.29, 1.23, 0.18), 'armR': ('chest', -0.23, 1.48, 0), 'foreR': ('armR', -0.33, 1.2, 0.06), 'gun': ('chest', -0.13, 1.33, 0.3),
    'legL': ('hips', 0.115, 0.94, 0), 'shinL': ('legL', 0.14, 0.52, 0.04), 'footL': ('shinL', 0.14, 0.1, -0.03), 'legR': ('hips', -0.115, 0.94, 0), 'shinR': ('legR', -0.14, 0.52, 0.04), 'footR': ('shinR', -0.14, 0.1, -0.03)}

ELBOW = {'L': (0.29, 1.23, 0.18), 'R': (-0.33, 1.2, 0.06)}
WRIST = {'L': (-0.005, 1.272, 0.505), 'R': (-0.155, 1.238, 0.235)}


def body(name, w, suit=SUIT, accent=SUIT2, sleeves=None):
    """Undersuit: muscles, padded joints and gripping hands."""
    c = Armoured(name, BONES, voxel=0.0062, body_tris=5600, blend=0.03, follow=0.6, cage=0.012, parts_cage=0.006, sharp=170, joint=9, mirrored=False)
    m, up = c.m, sleeves or suit
    m('hips', (-0.055, 0.965, 0), (0.055, 0.965, 0), 0.128, col=suit)
    m('spine', (0, 1.03, 0.0), (0, 1.24, 0), 0.134 * w, 0.148 * w, accent, plate=0.7)
    m('chest', (-0.08, 1.36, 0), (0.08, 1.36, 0), 0.155 * w, col=suit)
    m('chest', (0, 1.5, 0.0), (0, 1.6, 0.02), 0.075, 0.06, RUBBER, plate=1)
    m('head', (0, 1.71, 0.02), r=0.1, col=RUBBER)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        sh, el, wr = P(0.225 * w, 1.468, 0), ELBOW[n], WRIST[n]
        m('hips', P(0.07, 0.945, -0.045), r=0.084, col=suit, k=0.05)
        m('chest', P(0.13 * w, 1.485, -0.02), P(0.03, 1.55, 0.0), 0.06, 0.05, suit, k=0.04)
        m('arm' + n, sh, r=0.084 * w, col=up, k=0.03)
        m('arm' + n, sh, el, 0.074 * w, 0.053, up, k=0.02)
        m('fore' + n, el, r=0.056, col=RUBBER, plate=1, k=0.02)
        m('fore' + n, el, wr, 0.057, 0.036, up, k=0.02)
        m('leg' + n, P(0.112, 0.92, 0.005), P(0.138, 0.55, 0.035), 0.108 * w, 0.07, suit, k=0.025)
        m('leg' + n, P(0.125, 0.82, 0.04), P(0.138, 0.62, 0.06), 0.07 * w, 0.045, suit, k=0.03)
        m('shin' + n, P(0.14, 0.52, 0.035), r=0.068, col=RUBBER, plate=1, k=0.02)
        m('shin' + n, P(0.14, 0.47, 0.03), P(0.14, 0.14, -0.03), 0.066, 0.047, suit, k=0.02)
        m('shin' + n, P(0.14, 0.4, -0.02), P(0.14, 0.27, -0.03), 0.055, 0.04, suit, k=0.03)
        m('foot' + n, P(0.14, 0.16, -0.032), P(0.14, 0.085, -0.035), 0.056, 0.06, GLOVE, k=0.02)
        m('foot' + n, P(0.14, 0.075, -0.045), P(0.146, 0.06, 0.13), 0.062, 0.05, GLOVE, k=0.02)

    def chain(bone, pts, r, r2, col=GLOVE):
        for i in range(len(pts) - 1):
            m(bone, pts[i], pts[i + 1], r + (r2 - r) * i / (len(pts) - 1), r + (r2 - r) * (i + 1) / (len(pts) - 1), col, k=0.004)
    # Left hand cups the fore-end from below; right hand holds the grip.
    m('foreL', WRIST['L'], (-0.06, 1.268, 0.545), 0.034, 0.03, GLOVE, k=0.012, sq=(1, 0.8, 1.1))
    for i in range(4):
        z = 0.512 + i * 0.024
        chain('foreL', [(-0.055, 1.272, z), (-0.098, 1.276, z + 0.003), (-0.142, 1.292, z + 0.004), (-0.146, 1.322, z + 0.002)], 0.0145, 0.0115)
    chain('foreL', [(-0.045, 1.272, 0.505), (-0.05, 1.305, 0.498), (-0.057, 1.342, 0.512)], 0.0165, 0.012)
    m('foreR', WRIST['R'], (-0.128, 1.243, 0.262), 0.036, 0.032, GLOVE, k=0.012, sq=(0.8, 1.15, 1))
    for i in range(3):
        y = 1.262 - i * 0.024
        chain('foreR', [(-0.138, y, 0.268), (-0.137, y - 0.003, 0.303), (-0.102, y - 0.006, 0.319), (-0.066, y - 0.007, 0.302), (-0.064, y - 0.007, 0.276)], 0.0145, 0.0115)
    chain('foreR', [(-0.137, 1.283, 0.27), (-0.143, 1.292, 0.315), (-0.134, 1.291, 0.35)], 0.0135, 0.011)
    chain('foreR', [(-0.112, 1.272, 0.238), (-0.075, 1.284, 0.25), (-0.058, 1.283, 0.285)], 0.0155, 0.012)
    return c


def cloth_skin(p, n, a):
    """Fabric with creases across the limbs; ribbed rubber where plate > 0.5."""
    rib = smooth(0.45, 0.6, a['plate'])
    along = (p * a['axis']).sum(1)
    lean = np.where(np.linalg.norm(a['axis'], axis=1) > 0, along, p[:, 1])
    ribs = np.sin(np.where(rib > 0, p[:, 1], lean) * 330)
    fold = 1 - smooth(0.0, 0.3, np.abs(noise(np.stack([p[:, 0] * 9, p[:, 1] * 24, p[:, 2] * 9], 1), 5)))
    weave = noise(p * 260, 6)
    ring = np.arctan2(p[:, 0] - np.sign(p[:, 0]) * 0.13 * (p[:, 1] < 0.93), p[:, 2])
    quilt = np.maximum(1 - smooth(0, 0.35, np.abs(np.sin(lean * 95 + ring * 2))), 1 - smooth(0, 0.35, np.abs(np.sin(lean * 95 - ring * 2)))) * (a['col'][:, 2] > hexcol(0x303030)[2])
    d = rib * 0.0022 * ribs + (1 - rib) * (0.0035 * fold + 0.004 * fbm(p * 14, 3, 8) + 0.0005 * weave - 0.0022 * quilt)
    col = a['col'] * (1 + 0.5 * fbm(p * 8, 3, 3) + 0.22 * weave)[:, None] * (0.8 + 0.25 * fold - 0.28 * quilt * (1 - rib))[:, None] * mix(np.ones(len(p)), 0.75 + 0.25 * ribs, rib)[:, None]
    dust = smooth(0.7, 0.0, p[:, 1]) * smooth(-0.3, 0.3, fbm(p * 9, 3, 12)) * 0.55
    return d, mix(col, DUST, dust), mix(np.full(len(p), 0.93), 0.66, rib), np.zeros(len(p))


def armour(c, main, trim, w, shoulder=1.0, second=STEEL, heavy=False, skirts=True):
    """Plates shared by every class; proportions and extras differ."""
    S, G = c.slab, c.guard
    # Chest: two breast plates, a sternum block and a lit core
    for x, n in SIDES:
        S('chest', (0.205 * w, 0.215, 0.05), (0.102 * w * x, 1.42, 0.156 * w), (0.4 * x, 0.14, 1), col=main, bend=(2.4, 0.8), taper=(0.1, 0), cut=0.35, seg=(3, 3), lines=[('r', -0.72, -0.7, 0.72, 0.3), ('h', 0.55)], bolts=[(-0.8, 0.78), (0.8, 0.78)])
        S('chest', (0.12 * w, 0.075, 0.035), (0.115 * w * x, 1.285, 0.132 * w), (0.7 * x, -0.1, 1), col=second, kind='steel', bend=(3, 0), cut=0.3, seg=(3, 1), vents=[(-0.6, -0.55, 0.6, 0.55, 3)])
        S('chest', (0.05, 0.16, 0.045), (0.095 * w * x, 1.53, 0.055), (0.1 * x, 0.75, 0.6), (0, 0.6, -1), col=DARK, kind='poly', bend=(0, 3), lines=[('v', -0.5), ('v', 0.5)])
    S('chest', (0.062, 0.17, 0.05), (0, 1.4, 0.176 * w), (0, 0.12, 1), col=second, kind='steel', cut=0.4, lines=[('h', -0.45), ('h', 0.7)], bolts=[(0, -0.72)])
    c.lens('chest', (0, 1.42, 0.184 * w), (0, 1.424, 0.21 * w), 0.019, trim)
    # Segmented abdomen and belt
    for i in range(3):
        S('spine', ((0.215 - i * 0.012) * w, 0.05, 0.035), (0, 1.235 - i * 0.053, 0.15 * w - i * 0.003), (0, 0.05 - 0.05 * i, 1), col=second if i % 2 else DARK, kind='steel' if i % 2 else 'poly', bend=(3.2, 0), cut=0.3, seg=(4, 1), lines=[('v', -0.4), ('v', 0.4)])
    for z in (1, -1):
        S('hips', (0.27 * w, 0.055, 0.03), (0, 1.045, 0.134 * z), (0, 0, z), col=DARK, kind='poly', bend=(2.9, 0), seg=(5, 1), lines=[('h', 0.7), ('h', -0.7)])
    S('hips', (0.07, 0.062, 0.03), (0, 1.043, 0.154), col=second, kind='steel', cut=0.4, lines=[('r', -0.55, -0.5, 0.55, 0.5)])
    S('hips', (0.105, 0.17, 0.035), (0, 0.935, 0.118), (0, -0.12, 1), col=main, taper=(0.32, 0), cut=0.3, bend=(3, 1), seg=(3, 2), lines=[('v', 0), ('h', 0.62)])
    # Back plate and spine
    S('chest', (0.3 * w, 0.26, 0.05), (0, 1.42, -0.16 * w), (0, 0.05, -1), col=second, kind='steel', bend=(1.8, 0.9), taper=(0.12, 0), cut=0.3, seg=(4, 2), lines=[('v', -0.45), ('v', 0.45), ('h', -0.4)])
    for i in range(4):
        S('spine' if i else 'chest', (0.075 - i * 0.004, 0.04, 0.035), (0, 1.262 - i * 0.05, -0.153 * w + i * 0.003), (0, 0, -1), col=DARK, kind='poly', cut=0.4, lines=[('h', 0)])
    # Collar
    c.lathe('chest', (0, 1.535, 0.0), (0, 1.605, 0.012), [(0, 0.118), (0.3, 0.121), (0.8, 0.101), (1, 0.094), (1, 0.08), (0.7, 0)], second, 'steel', 18, [(0.36, 0.5, RUBBER, 'poly', 0)])
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        o = shoulder
        sh, el, wr = P(0.225 * w, 1.468, 0), ELBOW[n], WRIST[n]
        out = P(1, 0.62, 0)
        S('chest', (0.13, 0.17, 0.03), P(0.158 * w, 1.33, -0.025), P(1, -0.12, -0.15), col=DARK, kind='poly', bend=(4, 0), cut=0.3, seg=(4, 1), lines=[('h', -0.4), ('h', 0), ('h', 0.4)])          # flank
        # Layered shoulder: cap, trim light, two lames
        S('arm' + n, (0.215 * o, 0.165 * o, 0.034), P(0.225 * w + 0.064 * w * o, 1.468 + 0.05 * w * o, 0), out, (-0.62 * x, 1, 0), col=main, bend=(2.9 / o, 3.6 / o), cut=0.36, seg=(4, 4), lines=[('r', -0.7, -0.35, 0.7, 0.68), ('h', -0.62)], bolts=[(-0.55, 0.5), (0.55, 0.5)], lights=[(-0.4, -0.56, 0.4, -0.44)])
        S('arm' + n, (0.185 * o, 0.075, 0.024), P(0.225 * w + 0.09 * w, 1.412, 0.018), P(1, 0.12, 0.05), (0, 1, -0.2), col=second, kind='steel', bend=(3.8, 0), cut=0.3, seg=(4, 1), lines=[('h', -0.4)])
        S('arm' + n, (0.155 * o, 0.06, 0.022), P(0.225 * w + 0.086 * w, 1.366, 0.058), P(1, 0, 0.0), (0, 1, -0.4), col=DARK, kind='poly', bend=(4.6, 0), cut=0.3, seg=(4, 1))
        # Forearm: outer shell, inner strap, elbow cop
        side = np.cross(np.array(wr) - el, (0, 1, 0)) * -x
        G('fore' + n, el, wr, 0.16, 0.8, 0.052, side + np.array([0, 0.05 * x * x, 0]), 0.1, 0.026, col=main, cut=0.35, taper=(0.16, 0), lines=[('r', -0.6, -0.62, 0.6, 0.55)], bolts=[(0, 0.76)], lights=[(-0.16, -0.4, 0.16, 0.2)])
        G('fore' + n, el, wr, 0.3, 0.72, 0.047, -side, 0.075, 0.018, col=DARK, kind='poly', lines=[('h', -0.4), ('h', 0.4)])
        mid = (np.array(sh) + el) / 2
        S('fore' + n, (0.075, 0.08, 0.03), np.array(el) + (np.array(el) - (np.array(sh) + wr) / 2) * 0.3, np.array(el) - (np.array(sh) + wr) / 2, (0, 1, 0.3), col=second, kind='steel', bend=(6, 5), cut=0.45, seg=(3, 3), bolts=[(0, 0)])
        # Thigh, knee, shin
        hip, knee, ank = P(0.112, 0.92, 0.005), P(0.139, 0.53, 0.04), P(0.14, 0.13, -0.03)
        G('leg' + n, hip, knee, 0.12, 0.76, 0.089 * w, P(0.55, 0, 1), 0.175 * w, 0.03, col=main, cut=0.32, taper=(0.14, 0), lines=[('r', -0.7, -0.75, 0.7, 0.45), ('h', 0.68)], bolts=[(-0.6, 0.84), (0.6, 0.84)])
        G('leg' + n, hip, knee, 0.3, 0.74, 0.084 * w, P(0.1, 0, -1), 0.145 * w, 0.026, col=second, kind='steel', cut=0.34, taper=(0.12, 0), lines=[('r', -0.6, -0.7, 0.6, 0.3), ('h', 0.6)])
        S('hips', (0.148, 0.125, 0.026), P(0.082, 0.965, -0.139), P(0.32, -0.1, -1), P(-0.12, 1, 0), col=main, bend=(3, 2), taper=(-0.06, 0), cut=0.36, seg=(4, 2), lines=[('r', -0.68, -0.62, 0.68, 0.4)], bolts=[(-0.7, 0.72), (0.7, 0.72)])
        S('shin' + n, (0.108, 0.115, 0.042), P(0.142, 0.532, 0.103), P(0.12, 0.05, 1), col=second, kind='steel', bend=(5.5, 4.5), cut=0.5, seg=(3, 3), lines=[('r', -0.5, -0.45, 0.5, 0.45)], bolts=[(0, 0)])
        G('shin' + n, knee, ank, 0.17, 0.93, 0.062, P(0.12, 0, 1), 0.122, 0.034, col=main, cut=0.34, taper=(0.18, 0), lines=[('v', -0.55), ('v', 0.55), ('h', -0.6)], bolts=[(0, 0.76)], bands=[('y', 0.42, 0.52, trim)])
        G('shin' + n, knee, ank, 0.2, 0.82, 0.068, P(0.1, 0, -1), 0.105, 0.026, col=second, kind='steel', cut=0.3, taper=(0.14, 0), vents=[(-0.45, -0.2, 0.45, 0.5, 4)], lines=[('h', -0.55)])
        # Boot
        S('foot' + n, (0.118, 0.295, 0.034), P(0.145, 0.018, 0.042), (0, -1, 0), (0.03 * x, 0, 1), col=RUBBER, kind='poly', r=0.35, cut=0.22, taper=(0.04, 0), seg=(2, 3))
        S('foot' + n, (0.108, 0.115, 0.05), P(0.147, 0.072, 0.138), P(0.02, 0.72, 0.6), (0, 0.6, -0.7), col=second, kind='steel', bend=(4.5, 2.5), cut=0.4, seg=(3, 3), lines=[('h', 0.4)])
        S('foot' + n, (0.098, 0.105, 0.03), P(0.143, 0.137, 0.045), (0, 0.72, 0.7), (0, 1, -0.75), col=main, bend=(5, 0), cut=0.35, seg=(3, 1), lines=[('h', 0.0)])
        S('foot' + n, (0.095, 0.08, 0.03), P(0.14, 0.085, -0.098), (0, 0.05, -1), col=second, kind='steel', bend=(5, 0), cut=0.35, seg=(3, 1))
        if skirts:
            S('hips', (0.155, 0.15 + 0.03 * heavy, 0.026), P(0.132 + 0.098 * w, 0.952, 0.0), P(1, 0.14, 0.05), P(-0.15, 1, 0), col=main, bend=(2.6, 0), taper=(-0.08, 0), cut=0.32, seg=(4, 1), lines=[('r', -0.7, -0.6, 0.7, 0.4), ('h', 0.7)], bolts=[(-0.8, 0.84), (0.8, 0.84)])


def pouch(c, bone, pos, out, size=(0.062, 0.082, 0.042), col=0x3b3a30):
    c.slab(bone, size, pos, out, col=col, kind='cloth', r=0.4, lines=[('h', 0.25)], bolts=[(0, 0.02)], wear=0)


def nozzles(c, trim, y=1.2, s=1.0, x0=0.1):
    for x, n in SIDES:
        a = np.array([x0 * x, y, -0.225])
        c.lathe('chest', a, a + np.array([0.014 * x, -0.135 * s, -0.024]), [(0, 0.03 * s), (0.12, 0.052 * s), (0.3, 0.052 * s), (0.42, 0.04 * s), (1, 0.064 * s), (1, 0.052 * s), (0.72, 0)], DARK, 'steel', 14, [(0.18, 0.26, trim, 'paint', 0)])
        b = a + np.array([0.01 * x, -0.1 * s, -0.018])
        c.lathe('chest', b, b + np.array([0.003 * x, -0.03 * s, -0.005]), [(0, 0.044 * s), (1, 0.044 * s), (1, 0)], trim, 'lens', 12, [(0, 1, trim, 'lens', 0.85)], wear=0)


def gun_parts(c):
    """(length, height, width) boxes along the barrel, and turned parts."""
    def G(l, h, w, pos, col=DARK, kind='steel', tilt=0.0, **kw):
        kw.setdefault('r', 0.2)
        c.slab('gun', (l, h, w), (GX + pos[0], GY + pos[1], pos[2]), (1, 0, 0), (0, 1, tilt), col=col, kind=kind, **kw)

    def T(z0, z1, prof, x=0.0, y=0.0, col=STEEL, kind='steel', **kw):
        c.lathe('gun', (GX + x, GY + y, z0), (GX + x, GY + y, z1), prof, col, kind, **kw)

    def grip(col=RUBBER):
        G(0.046, 0.115, 0.036, (0, -0.093, 0.29), col, 'poly', tilt=0.22, r=0.4, lines=[('h', 0.35), ('h', 0.1), ('h', -0.15), ('h', -0.4)])
        G(0.075, 0.008, 0.016, (0, -0.075, 0.345), DARK)                                           # trigger guard
        G(0.01, 0.03, 0.01, (0, -0.055, 0.335), STEEL, tilt=-0.3)
    return G, T, grip


# ---------------------------------------------------------------------- classes

def assault():
    """Breacher: the widest silhouette, slab shoulders, crested helm and twin boosters."""
    main, trim, w = 0xb5452a, 0xff8a4d, 1.13
    c = body('assault', w)
    armour(c, main, trim, w, shoulder=1.24, heavy=True)
    S = c.slab

    def helm(d):
        x, y, z = d.T
        g = np.maximum(line(np.abs(x) - 0.42) * (z < 0.55), line(y + 0.32) * (z < 0.4))
        k = 1 - 0.07 * smooth(0.3, 0.7, z) * smooth(-0.62, -0.2, y) * smooth(0.42, 0.2, y)
        return k, g
    c.shell('head', (0, 1.742, 0.008), (0.119, 0.139, 0.142), helm, 2.7, lambda d: [(DARK, smooth(-0.3, -0.36, d[:, 1]))], col=main)
    S('head', (0.215, 0.046, 0.03), (0, 1.752, 0.142), (0, 0.02, 1), col=0xffc9a0, kind='lens', glow=0.92, bend=(5.2, 0), seg=(6, 1), taper=(0.06, 0), cut=0.2, wear=0)
    S('head', (0.235, 0.04, 0.05), (0, 1.798, 0.128), (0, 0.42, 1), col=main, bend=(4.4, 0), seg=(6, 1), cut=0.25, lines=[('v', -0.5), ('v', 0.5)])
    S('head', (0.135, 0.095, 0.05), (0, 1.672, 0.127), (0, -0.2, 1), col=STEEL, kind='steel', bend=(6, 0), taper=(0.2, 0), cut=0.4, seg=(4, 2), vents=[(-0.62, -0.5, -0.14, 0.5, 4), (0.14, -0.5, 0.62, 0.5, 4)])
    S('head', (0.25, 0.085, 0.036), (0, 1.876, -0.03), (1, 0, 0), (0, 1, 0), col=main, cut=0.75, shear=0.7, seg=(3, 1), lines=[('h', -0.1)], bands=[('x', -0.2, 0.05, 0xe8e0d0)])
    for x, n in SIDES:
        c.lathe('head', (0.106 * x, 1.728, -0.004), (0.142 * x, 1.728, -0.004), [(0, 0.044), (0.5, 0.044), (0.7, 0.036), (1, 0.034), (1, 0.018), (0.8, 0)], STEEL, 'steel', 14, [(0.75, 0.82, trim, 'paint', 0)])
        S('head', (0.05, 0.1, 0.03), (0.098 * x, 1.675, 0.07), (x, -0.1, 0.55), col=main, cut=0.4, bend=(4, 0), lines=[('h', 0.4)])
        # Boosters
        a, b = (0.105 * x, 1.27, -0.222), (0.112 * x, 1.6, -0.236)
        c.lathe('chest', a, b, [(0, 0.05), (0.05, 0.07), (0.32, 0.07), (0.34, 0.062), (0.4, 0.062), (0.42, 0.072), (0.8, 0.072), (0.86, 0.064), (0.95, 0.042), (1, 0)], main, 'paint', 16, [(0.325, 0.41, DARK, 'steel', 0), (0.62, 0.68, 0xe8e0d0, 'paint', 0), (0.84, 1.0, STEEL, 'steel', 0)])
        S('chest', (0.19, 0.1, 0.018), (0.262 * x, 1.475, -0.245), (0, 0.1, -1), (0.25 * x, 1, 0), col=STEEL, kind='steel', cut=0.45, shear=0.5 * x, seg=(2, 1), lines=[('r', -0.6, -0.5, 0.6, 0.5)], bands=[('x', 0.55, 0.8, main) if x > 0 else ('x', -0.8, -0.55, main)])
        c.hose('chest', [(0.1 * x, 1.59, -0.2), (0.15 * x, 1.63, -0.12), (0.12 * x, 1.56, -0.04)], 0.013)
        for i in range(3):
            pouch(c, 'hips', (x * (0.075 + i * 0.045), 1.0, 0.14 - i * i * 0.017), (x * (0.2 + i * 0.35), 0, 1), (0.04, 0.075, 0.032), 0x2e2c28) if x > 0 else None
    S('chest', (0.13, 0.24, 0.05), (0, 1.43, -0.2), (0, 0, -1), col=DARK, kind='steel', cut=0.3, lines=[('r', -0.6, -0.7, 0.6, 0.1)], vents=[(-0.55, 0.3, 0.55, 0.8, 3)])
    pouch(c, 'hips', (-0.13, 0.985, -0.115), (-0.6, 0, -1), (0.09, 0.085, 0.05), 0x2e2c28)
    nozzles(c, trim, 1.255, 1.12, 0.105)
    G, T, grip = gun_parts(c)
    grip()
    G(0.34, 0.092, 0.05, (0, 0.012, 0.34), DARK, cut=0.18, lines=[('h', -0.1), ('v', 0.2), ('r', -0.75, 0.15, -0.1, 0.75)], bolts=[(0.6, 0.45), (0.35, -0.55), (-0.85, -0.5)])
    G(0.2, 0.05, 0.054, (0, 0.045, 0.33), main, 'paint', cut=0.3, lights=[(-0.6, -0.12, 0.6, 0.12)])
    G(0.2, 0.06, 0.046, (0, 0.012, 0.575), STEEL, cut=0.25, vents=[(-0.8, -0.35, 0.8, 0.35, 1)], lines=[('v', -0.4), ('v', 0.0), ('v', 0.4)])
    T(0.66, 0.98, [(0, 0.017), (0.5, 0.017), (0.52, 0.026), (0.95, 0.028), (1, 0.024), (1, 0.013), (0.9, 0)], y=0.012, knurl=(0.58, 0.9, 8))
    T(0.66, 0.8, [(0, 0.01), (0.9, 0.01), (1, 0)], y=-0.022, col=DARK, sides=8)
    G(0.055, 0.15, 0.034, (0, -0.105, 0.42), STEEL, tilt=-0.16, lines=[('v', -0.4), ('v', 0.4), ('h', -0.75)])
    G(0.16, 0.1, 0.04, (0, -0.02, 0.1), DARK, 'poly', cut=0.35, lines=[('v', 0.6), ('h', 0.2)])
    T(0.27, 0.42, [(0, 0.017), (0.12, 0.021), (0.3, 0.017), (0.7, 0.017), (0.88, 0.022), (1, 0.021), (1, 0.014), (0.95, 0)], y=0.092, col=DARK, bands=[(0.97, 1, trim, 'lens', 0.7)])
    G(0.06, 0.02, 0.02, (0, 0.07, 0.35), STEEL)
    return c, cloth_skin


def trapper():
    """Tracker: hooded cowl, goggles and respirator, cable drum and a harpoon rod."""
    main, trim, w = 0x5d7a3a, 0xb6f26a, 0.97
    cloth, leather = 0x4c5a34, 0x5a4330
    c = body('trapper', w, 0x4a4a3c, 0x5a563f, 0x565f43)
    m = c.m
    # Hood and shoulder cowl
    m('head', (0, 1.752, -0.018), r=0.152, col=cloth, sq=(0.94, 1.02, 1.0), k=0.03, glow=1)
    m('head', (0, 1.79, 0.05), r=0.13, col=cloth, sq=(1, 0.9, 1), k=0.03, glow=1)
    m('head', (0, 1.83, -0.09), (0, 1.77, -0.16), 0.07, 0.03, cloth, k=0.05, glow=1)
    m('head', (0, 1.715, 0.17), r=0.108, col=RUBBER, sq=(0.86, 1.12, 1.0), cut=True, k=0.018)
    m('chest', (0, 1.55, -0.01), r=0.15, col=cloth, sq=(1.12, 0.52, 1.0), k=0.04, glow=1)
    for x, n in SIDES:
        m('chest', (0.05 * x, 1.52, 0.09), (0.15 * x, 1.52, 0.0), 0.05, 0.055, cloth, k=0.04, glow=1)
        m('chest', (0.08 * x, 1.53, -0.09), (0.15 * x, 1.52, -0.03), 0.055, 0.055, cloth, k=0.04, glow=1)
    armour(c, main, trim, w, shoulder=0.92, second=0x51574c, skirts=False)
    S = c.slab
    S('head', (0.19, 0.068, 0.032), (0, 1.742, 0.105), (0, 0.02, 1), col=DARK, kind='poly', bend=(4, 0), cut=0.3, seg=(4, 1))
    for x, n in SIDES:
        c.lens('head', (0.044 * x, 1.744, 0.108), (0.05 * x, 1.745, 0.162), 0.032, trim)
        c.lathe('head', (0.036 * x, 1.655, 0.122), (0.082 * x, 1.63, 0.148), [(0, 0.024), (0.3, 0.031), (0.85, 0.031), (1, 0.026), (1, 0.012), (0.9, 0)], 0x51574c, 'steel', 12, knurl=(0.35, 0.8, 12))
        # Coat tails and thigh rig
        for j, z in enumerate((0.075, -0.075)):
            S('leg' + n, (0.13, 0.27, 0.014), (0.19 * x, 0.83, z), (x, 0.12, 0.55 if j == 0 else -0.55), col=cloth, kind='cloth', bend=(3, 0), taper=(-0.12, 0), seg=(3, 2), lines=[('h', -0.88), ('v', 0.86), ('v', -0.86)], wear=0)
    S('head', (0.09, 0.08, 0.05), (0, 1.66, 0.112), (0, -0.1, 1), col=0x51574c, kind='steel', cut=0.45, bend=(5, 0), seg=(3, 1), vents=[(-0.4, -0.4, 0.4, 0.4, 3)])
    # Bandolier with shells
    S('chest', (0.045, 0.4, 0.014), (0.0, 1.38, 0.212), (0, 0.05, 1), (0.8, 1, 0), col=leather, kind='cloth', bend=(0, 1.9), seg=(1, 6), lines=[('v', 0.8), ('v', -0.8)], wear=0)
    for i in range(5):
        t = (i - 2) * 0.052
        a = np.array([0.625 * t - 0.012, 1.37 + 0.78 * t, 0.226 - 1.9 * t * t])
        c.lathe('chest', a - np.array([0.016, -0.013, 0]), a + np.array([0.022, -0.018, 0]), [(0, 0.0095), (0.7, 0.0095), (1, 0.004)], 0xb08a4a, 'steel', 8, [(0.72, 1, trim, 'paint', 0.5)])
    for a in ((-0.15, 0.99, 0.085, -1, 0.5), (0.155, 0.985, 0.07, 1, 0.5), (0.165, 0.985, -0.04, 1, -0.3), (-0.1, 0.99, -0.13, -0.5, -1), (0.08, 0.99, -0.135, 0.3, -1)):
        pouch(c, 'hips', a[:3], (a[3], 0, a[4]), col=leather)
    # Cable drum, harpoon rod across the back
    c.lathe('chest', (-0.1, 1.42, -0.245), (0.1, 1.42, -0.245), [(0, 0.125), (0.13, 0.13), (0.14, 0.1), (0.86, 0.1), (0.87, 0.13), (1, 0.125), (1, 0.05), (0.96, 0)], main, 'paint', 20, [(0.15, 0.85, 0x7a7d78, 'steel', 0)], knurl=None)
    for i in range(9):
        c.lathe('chest', (-0.066 + i * 0.0165, 1.42, -0.245), (-0.052 + i * 0.0165, 1.42, -0.245), [(0, 0.098), (0.25, 0.107), (0.75, 0.107), (1, 0.098)], 0x8b8f88, 'steel', 14)
    for x, n in SIDES:
        c.lathe('chest', (0.095 * x, 1.42, -0.245), (0.122 * x, 1.42, -0.245), [(0, 0.05), (0.6, 0.05), (1, 0.036), (1, 0.02), (0.8, 0)], DARK, 'steel', 14, [(0.98, 1, trim, 'lens', 0.8)])
        S('chest', (0.03, 0.2, 0.09), (0.128 * x, 1.42, -0.19), (0, 0.1, -1), col=DARK, kind='steel', cut=0.3, lines=[('h', 0.3)])
    c.lathe('chest', (0.225, 1.13, -0.21), (0.135, 1.93, -0.27), [(0, 0.012), (0.03, 0.018), (0.12, 0.018), (0.13, 0.012), (0.74, 0.012), (0.75, 0.02), (0.8, 0.02), (0.82, 0.011), (0.88, 0.011), (0.9, 0.024), (1, 0)], 0x6b7066, 'steel', 10, [(0.75, 0.8, trim, 'paint', 0.6), (0.89, 1, 0x9aa0a4, 'steel', 0)], knurl=(0.03, 0.12, 10))
    for x in (1, -1):
        S('chest', (0.02, 0.07, 0.008), (0.146 + 0.017 * x, 1.83, -0.263), (0, 0, -1), (-0.55 * x, 1, 0), col=0x9aa0a4, kind='steel', cut=0.6)
    nozzles(c, trim, 1.255, 0.9)
    G, T, grip = gun_parts(c)
    grip(leather)
    G(0.27, 0.078, 0.046, (0, 0.008, 0.36), DARK, cut=0.2, lines=[('h', 0.1), ('v', -0.3)], bolts=[(0.7, -0.5), (-0.7, -0.5)])
    G(0.14, 0.026, 0.05, (0, 0.05, 0.33), main, 'paint', cut=0.3)
    G(0.15, 0.052, 0.044, (0, 0.006, 0.56), leather, 'poly', cut=0.3, lines=[('v', -0.6), ('v', -0.2), ('v', 0.2), ('v', 0.6)])
    T(0.6, 0.79, [(0, 0.014), (0.35, 0.014), (0.37, 0.023), (0.95, 0.023), (1, 0.019), (1, 0.011), (0.9, 0)], y=0.012, knurl=(0.42, 0.9, 6))
    G(0.044, 0.19, 0.03, (0, -0.12, 0.42), STEEL, tilt=-0.1, lines=[('h', -0.5), ('h', 0), ('h', 0.4)])
    G(0.15, 0.022, 0.03, (0, 0.012, 0.16), STEEL)
    G(0.025, 0.1, 0.034, (0, -0.02, 0.085), RUBBER, 'poly', r=0.4)
    # Under-slung harpoon tube
    T(0.4, 0.68, [(0, 0.016), (0.1, 0.022), (0.9, 0.022), (1, 0.018), (1, 0)], x=0.045, y=0.006, col=0x51574c, sides=10, bands=[(0.2, 0.28, trim, 'paint', 0.7), (0.72, 0.8, trim, 'paint', 0.7)])
    T(0.67, 0.82, [(0, 0.007), (0.6, 0.007), (0.62, 0.016), (1, 0)], x=0.045, y=0.006, col=0x9aa0a4, sides=8)
    return c, hooded_skin


def hooded_skin(p, n, a):
    d, col, rough, glow = cloth_skin(p, n, a)
    hood = smooth(0.4, 0.6, a['glow'])                                      # the glow channel only marks the cowl here
    heavy = 1 - smooth(0.0, 0.35, np.abs(noise(p * np.array([13, 7, 13]) + 4, 21)))
    hem = 1 - smooth(0.0, 0.004, np.abs(a['carve'] - 0.4) * 0.02)
    return d + hood * (0.006 * heavy - 0.0015 * hem), col * (1 + hood * (0.35 * heavy - 0.12))[:, None], rough, glow


def medic():
    """Field surgeon: clean white shell, full glass face, serum tanks and an injector gun."""
    main, trim, w = 0xc9d2d6, 0x3fa8e0, 0.95
    c = body('medic', w, 0x3a4d5c, 0x4a6677)
    armour(c, main, trim, w, shoulder=0.95, second=0x4b6472)
    S = c.slab

    def helm(d):
        x, y, z = d.T
        face = smooth(0.35, 0.62, z + 0.12 * y)
        g = np.maximum(line(x) * (z < 0.3), line(z + 0.12 + 0.3 * y) * (np.abs(x) > 0.1))
        return 1 - 0.09 * face, g
    c.shell('head', (0, 1.742, 0.0), (0.126, 0.137, 0.14), helm, 2.25, lambda d: [(trim, smooth(0.07, 0.09, np.abs(d[:, 0])) * smooth(0.19, 0.17, np.abs(d[:, 0])) * (d[:, 2] < 0.35) * (d[:, 1] > 0))], col=main)
    c.shell('head', (0, 1.742, 0.034), (0.1, 0.092, 0.112), None, 2.2, None, (18, 11), 'lens', 0x12384c, 0)
    for y, wd in ((1.768, 0.12), (1.722, 0.085)):                               # readout glowing behind the glass
        S('head', (wd, 0.009, 0.012), (0, y, 0.142), (0, (y - 1.74) * 6, 1), col=trim, kind='lens', glow=1, bend=(4.6, 0), seg=(5, 1), wear=0)
    S('head', (0.17, 0.036, 0.04), (0, 1.648, 0.092), (0, -0.45, 1), col=main, bend=(5, 0), cut=0.3, seg=(5, 1), lines=[('v', -0.4), ('v', 0.4)])
    for x, n in SIDES:
        c.lathe('head', (0.112 * x, 1.735, 0.0), (0.15 * x, 1.735, 0.0), [(0, 0.05), (0.45, 0.05), (0.6, 0.042), (1, 0.04), (1, 0.026), (0.85, 0)], main, 'paint', 16, [(0.97, 1, trim, 'lens', 0.9), (0.46, 0.6, 0x4b6472, 'steel', 0)])
        # Serum tanks
        a, b = (0.098 * x, 1.265, -0.205), (0.098 * x, 1.585, -0.215)
        c.lathe('chest', a, b, [(0, 0.03), (0.04, 0.05), (0.2, 0.05), (0.21, 0.043), (0.76, 0.043), (0.77, 0.05), (0.93, 0.05), (1, 0.03), (1, 0)], main, 'paint', 14, [(0.21, 0.765, trim, 'lens', 0.62), (0.44, 0.52, main, 'paint', 0)])
        c.hose('chest', [(0.098 * x, 1.58, -0.21), (0.11 * x, 1.64, -0.17), (0.16 * x, 1.6, -0.08), (0.17 * x, 1.53, -0.02)], 0.011, 0x4b6472)
        # Medical mark on the shoulder: a plain blue plus
        for size in ((0.05, 0.016, 0.01), (0.016, 0.05, 0.01)):
            S('arm' + n, size, (0.316 * w * x, 1.545, 0.0), (x, 0.62, 0), (-0.62 * x, 1, 0), col=trim, wear=0.4, glow=0.35)
    S('chest', (0.14, 0.3, 0.08), (0, 1.425, -0.21), (0, 0, -1), col=main, cut=0.3, lines=[('r', -0.72, -0.8, 0.72, 0.15), ('h', 0.4)], lights=[(-0.5, 0.58, 0.5, 0.7)])
    for size in ((0.07, 0.024, 0.012), (0.024, 0.07, 0.012)):
        S('chest', size, (0, 1.38, -0.251), (0, 0, -1), col=trim, wear=0.4, glow=0.5)
    S('chest', (0.3, 0.034, 0.075), (0, 1.6, -0.205), (0, 0.2, -1), col=0x4b6472, kind='steel', cut=0.3, lines=[('v', -0.4), ('v', 0.4)])
    for a in ((0.15, 0.985, 0.07, 1, 0.5), (-0.155, 0.985, 0.06, -1, 0.5)):
        pouch(c, 'hips', a[:3], (a[3], 0, a[4]), (0.07, 0.09, 0.05), 0x9fb0b8)
    S('leg' + 'L', (0.1, 0.13, 0.05), (0.232, 0.77, 0.01), (1, 0.05, 0), col=main, cut=0.25, lines=[('h', 0.4), ('r', -0.35, -0.7, 0.35, 0.1)], bolts=[(0, 0.68)])
    nozzles(c, trim, 1.245, 0.85)
    G, T, grip = gun_parts(c)
    grip(0x38505f)
    G(0.27, 0.088, 0.052, (0, 0.006, 0.38), main, 'paint', cut=0.4, lines=[('h', -0.25), ('v', 0.35)], bolts=[(0.7, 0.3)], lights=[(-0.75, 0.1, 0.15, 0.3)])
    T(0.29, 0.47, [(0, 0.016), (0.08, 0.025), (0.2, 0.025), (0.21, 0.02), (0.79, 0.02), (0.8, 0.025), (0.92, 0.025), (1, 0.016), (1, 0)], y=0.074, col=0x4b6472, bands=[(0.21, 0.79, trim, 'lens', 0.75)], sides=12)
    G(0.17, 0.048, 0.044, (0, 0.002, 0.565), 0x4b6472, cut=0.35, lines=[('v', -0.5), ('v', 0), ('v', 0.5)])
    T(0.62, 0.9, [(0, 0.022), (0.2, 0.022), (0.25, 0.013), (0.72, 0.013), (0.74, 0.024), (0.9, 0.024), (1, 0.014), (1, 0)], y=0.008, col=STEEL, bands=[(0.76, 0.88, trim, 'lens', 0.8)])
    for y in (0.034, -0.018):
        T(0.62, 0.8, [(0, 0.006), (0.95, 0.006), (1, 0)], y=y, col=main, kind='paint', sides=6)
    G(0.075, 0.064, 0.038, (0, -0.012, 0.215), main, 'paint', cut=0.4)
    c.hose('gun', [(GX, GY + 0.07, 0.29), (GX + 0.05, GY + 0.06, 0.24), (GX + 0.045, GY - 0.01, 0.26)], 0.008, 0x3fa8e0)
    return c, cloth_skin


def support():
    """Siege engineer: one-eyed plate mask, uplink dish and a double-barrelled scattergun."""
    main, trim, w = 0x5a4694, 0xc9a2ff, 1.06
    second = 0x5b5a68
    c = body('support', w, 0x423f50, 0x545068)
    armour(c, main, trim, w, shoulder=1.08, second=second)
    S = c.slab

    def helm(d):
        x, y, z = d.T
        g = np.maximum(line(np.abs(x) - 0.55) * (z < 0.5), line(y - 0.35 + 0.35 * z) * (z < 0.55))
        return 1 - 0.05 * smooth(0.5, 0.8, z), g
    c.shell('head', (0, 1.742, 0.004), (0.12, 0.138, 0.138), helm, 3.0, None, col=second, kind='steel')
    S('head', (0.205, 0.2, 0.04), (0, 1.724, 0.126), (0, -0.04, 1), col=main, bend=(4.6, 1.2), taper=(0.2, 0), cut=0.5, seg=(5, 4), lines=[('v', -0.62), ('d', -0.62, -0.1, 0.9, -0.3), ('h', 0.72)], bolts=[(-0.8, 0.5), (0.8, 0.55)], vents=[(-0.35, -0.78, 0.35, -0.45, 2)])
    c.lens('head', (0.034, 1.755, 0.128), (0.036, 1.757, 0.182), 0.036, trim)
    S('head', (0.06, 0.012, 0.014), (-0.052, 1.752, 0.144), (-0.4, 0, 1), col=trim, kind='lens', glow=0.9, wear=0)
    c.lathe('head', (-0.108, 1.74, -0.01), (-0.146, 1.74, -0.01), [(0, 0.05), (0.6, 0.05), (0.8, 0.04), (1, 0.038), (1, 0.015), (0.8, 0)], main, 'paint', 14)
    c.lathe('head', (-0.136, 1.74, -0.02), (-0.15, 2.03, -0.06), [(0, 0.011), (0.12, 0.011), (0.14, 0.006), (0.9, 0.0045), (0.91, 0.01), (1, 0.008), (1, 0)], DARK, 'steel', 7, [(0.9, 1, trim, 'lens', 0.9)])
    c.lathe('head', (0.108, 1.735, -0.01), (0.136, 1.735, -0.01), [(0, 0.045), (0.7, 0.045), (1, 0.03), (1, 0)], DARK, 'steel', 14)
    # Uplink pack and dish
    S('chest', (0.27, 0.3, 0.1), (0, 1.415, -0.215), (0, 0, -1), col=main, cut=0.22, r=0.16, lines=[('r', -0.8, -0.82, 0.05, 0.3), ('v', 0.3), ('h', 0.55)], vents=[(0.42, -0.7, 0.85, 0.3, 5)], lights=[(-0.7, 0.7, -0.1, 0.8)], bolts=[(-0.88, 0.88), (0.88, 0.88), (0.88, -0.88), (-0.88, -0.88)])
    S('chest', (0.13, 0.11, 0.02), (-0.045, 1.38, -0.27), (0, 0, -1), col=DARK, kind='steel', lights=[(-0.7, 0.35, 0.3, 0.6), (-0.7, -0.05, 0.6, 0.15), (-0.7, -0.5, -0.1, -0.3)])
    c.lathe('chest', (0.13, 1.54, -0.225), (0.13, 1.69, -0.24), [(0, 0.024), (0.3, 0.024), (0.32, 0.013), (0.85, 0.013), (0.87, 0.02), (1, 0.02), (1, 0)], second, 'steel', 10)
    a, d = np.array([0.13, 1.7, -0.245]), np.array([0.3, 0.62, -0.72])
    d = d / np.linalg.norm(d)
    c.lathe('chest', a, a + d * 0.075, [(0, 0.02), (0.2, 0.06), (0.6, 0.112), (1, 0.135), (1, 0.128), (0.7, 0.105), (0.42, 0.055), (0.34, 0)], second, 'steel', 22, [(0.93, 1, main, 'paint', 0)])
    c.lathe('chest', a + d * 0.02, a + d * 0.11, [(0, 0.007), (0.75, 0.007), (0.77, 0.018), (0.95, 0.018), (1, 0)], DARK, 'steel', 10, [(0.76, 1, trim, 'lens', 0.95)])
    c.hose('chest', [(0.13, 1.6, -0.23), (0.19, 1.6, -0.2), (0.17, 1.5, -0.18)], 0.01)
    # Shield emitters clipped to the shoulders, tool rolls at the belt
    for x, n in SIDES:
        c.lathe('arm' + n, (0.3 * w * x, 1.565, 0.0), (0.332 * w * x, 1.592, 0.0), [(0, 0.036), (0.5, 0.036), (0.8, 0.028), (1, 0.026), (1, 0.014), (0.9, 0)], second, 'steel', 12, [(0.96, 1, trim, 'lens', 0.9)])
        pouch(c, 'hips', (0.1 * x, 0.99, -0.13), (0.4 * x, 0, -1), (0.085, 0.09, 0.055), 0x35323f)
    c.lathe('hips', (0.12, 1.0, 0.13), (0.2, 1.0, 0.05), [(0, 0.024), (0.05, 0.028), (0.95, 0.028), (1, 0.024), (1, 0)], 0x35323f, 'cloth', 10, [(0.2, 0.28, second, 'steel', 0), (0.72, 0.8, second, 'steel', 0)])
    nozzles(c, trim, 1.24, 0.95)
    G, T, grip = gun_parts(c)
    grip()
    G(0.31, 0.1, 0.062, (0, 0.008, 0.345), DARK, cut=0.22, lines=[('h', 0.3), ('v', 0.45), ('r', -0.8, -0.65, 0.0, 0.1)], bolts=[(0.7, -0.3), (0.7, 0.6)])
    G(0.2, 0.028, 0.066, (0, 0.062, 0.34), main, 'paint', cut=0.3, lights=[(-0.75, -0.3, 0.75, 0.3)])
    G(0.17, 0.056, 0.076, (0, -0.012, 0.57), main, 'paint', cut=0.35, lines=[('v', -0.65), ('v', -0.3), ('v', 0.05), ('v', 0.4), ('v', 0.75)])
    for x in (1, -1):
        T(0.49, 0.95, [(0, 0.025), (0.86, 0.025), (0.87, 0.031), (0.98, 0.031), (1, 0.027), (1, 0.017), (0.93, 0)], x=0.031 * x, y=0.022, knurl=(0.45, 0.8, 5))
    G(0.03, 0.05, 0.08, (0, 0.022, 0.8), second, cut=0.3)
    G(0.18, 0.1, 0.044, (0, -0.028, 0.1), 0x35323f, 'poly', cut=0.35, lines=[('v', 0.7), ('h', 0.45)])
    for i in range(4):
        c.lathe('gun', (GX + 0.044, GY - 0.022, 0.255 + i * 0.03), (GX + 0.044, GY + 0.03, 0.255 + i * 0.03), [(0, 0.011), (0.25, 0.011), (0.28, 0.0095), (0.95, 0.0095), (1, 0)], main, 'paint', 8, [(0, 0.26, 0xb08a4a, 'steel', 0)])
    return c, cloth_skin


BUILDERS = {'assault': assault, 'trapper': trapper, 'medic': medic, 'support': support}

if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'models'))
    for name in sys.argv[1:] or BUILDERS:
        t = time.time()
        c, skin = BUILDERS[name]()
        c.build(skin, os.path.join(root, name + '.glb'), 1024 if DRAFT else 1536)
        print(f'{name}: {time.time() - t:.0f}s', flush=True)
