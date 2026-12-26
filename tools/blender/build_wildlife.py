"""Builds models/<animal>.glb: small, medium, large, ridgefang, tuskhulk, fernclaw.

    python tools/blender/build_wildlife.py [small ...]

Bone names are the ones the 'quad' and 'lizard' animations in js/render/models.js
drive. Common animals appear in herds, so they get few triangles and small textures.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hardkit import *  # noqa: E402,F403

SIDES = ((1, 'L'), (-1, 'R'))
IVORY, IVORY_ROOT = 0xdccaa2, 0x4a3b2c


def limbs(b, arm, fore, leg, shin):
    for x, n in SIDES:
        for name, parent, (px, y, z) in (('arm', 'chest', arm), ('fore', 'arm' + n, fore), ('leg', 'hips', leg), ('shin', 'leg' + n, shin)):
            b[name + n] = (parent, px * x, y, z)


def hide(size, dark, belly, scale=1.0, fur=0.0, pattern=None, glow=None, wrinkle=1.0, back=0.7, moss=0.0):
    """Skin for an animal about `size` metres tall. fur: 0 scales .. 1 long hair."""
    f = 2.0 / size

    def skin(p, n, a):
        q = p * f
        _, gap, cid = cells(q * 15 / scale, 3)
        pebble = smooth(0.0, 0.3, gap)
        fold = 1 - smooth(0.0, 0.22, np.abs(noise(q * np.array([3, 9, 3]), 6)))
        hair = 0.65 * noise(q * np.array([42, 6, 42]) + noise(q * 5, 3)[:, None], 9) + 0.35 * noise(q * np.array([80, 11, 80]), 10)
        clump = noise(q * np.array([11, 2.6, 11]), 12)
        amount = fur * (1 - a['plate'])
        d = (1 - amount) * (0.006 * pebble * scale - 0.012 * wrinkle * fold) + amount * (0.012 * hair + 0.022 * clump) + 0.02 * fbm(q * 3, 3, 4)
        big = fbm(q * 2.4, 3, 20)
        col = a['col'] * (1 + 0.55 * big)[:, None]
        col = mix(col, hexcol(belly), smooth(-0.1, -0.75, n[:, 1] + 0.3 * big) * 0.8 * (1 - a['plate']))
        col = mix(col, hexcol(dark), smooth(0.25, 0.85, n[:, 1] + 0.4 * big) * back * (1 - a['plate']))
        if pattern:
            c, t = pattern(q, n, a)
            col = mix(col, hexcol(c), t * (1 - a['plate']))
        col = col * mix(0.68 + 0.32 * pebble + 0.12 * (cid - 0.5) - 0.2 * wrinkle * fold, 0.95 + 0.55 * hair + 0.25 * clump, amount)[:, None]
        if moss:
            m = moss * smooth(0.2, 0.7, n[:, 1] + 0.5 * fbm(q * 4, 3, 40)) * smooth(-0.15, 0.2, fbm(q * 1.8, 3, 41))
            col = mix(col, hexcol(0x4f6a2a) * (0.8 + 0.6 * noise(q * 40, 42))[:, None], m)
            d = d + 0.012 * m * (1 + noise(q * 34, 43))
        g = glow(q, n, a, gap) if glow else np.zeros(len(p))
        g = np.clip(np.maximum(g, 0.42 * smooth(0.25, 0.8, a['glow'])), 0, 1)
        rough = mix(0.72 - 0.16 * pebble + 0.1 * big, 0.92, np.maximum(amount, 0.0))
        return d / f, np.clip(col, 0, 1), np.clip(rough, 0.35, 1), g
    return skin


def eye(c, bone, pos, r, col, lid, x):
    """Eyeball set under a heavy lid."""
    c.ball(bone, pos, r, col, glow=0.9)
    p = np.array(pos)
    c.m(bone, p + np.array([-0.2 * r * x, 1.0 * r, -0.9 * r]), p + np.array([-0.4 * r * x, 0.8 * r, 0.9 * r]), r * 0.62, col=lid, k=r * 0.6)


def leaf(c, bone, pts, width, base, tip, seed=1, teeth=13, segs=6):
    """Fern frond: a flat ribbon with a toothed edge."""
    c.horn(bone, pts, width, width * 0.08, base=base, tip=tip, rings=teeth, depth=0.55, sides=4, segs=segs, flat=0.16, rough=0.8, power=1.4, seed=seed)


def claws(c, bone, centers, length, r, drop, base=0x2b241f, tip=0xb8a684):
    for x, y, z in centers:
        c.horn(bone, [(x, y, z), (x, y + drop * 0.15, z + length * 0.55), (x, y - drop, z + length)], r, r * 0.12, base=base, tip=tip, rings=3, depth=0.04, sides=5, segs=3, rough=0.5)


# ---------------------------------------------------------------------- common animals

def small():
    """Skitterling: fan-eared runner with a lit tail tuft."""
    main, dark, cream = 0x8a6a42, 0x46331f, 0xd2b98c
    B = {'hips': (None, 0, 0.3, -0.16), 'chest': ('hips', 0, 0.31, 0.12), 'neck': ('chest', 0, 0.35, 0.21), 'head': ('neck', 0, 0.43, 0.31), 'jaw': ('head', 0, 0.405, 0.345), 'tail1': ('hips', 0, 0.32, -0.25), 'tail2': ('tail1', 0, 0.36, -0.42)}
    limbs(B, (0.08, 0.28, 0.14), (0.095, 0.165, 0.11), (0.085, 0.29, -0.16), (0.105, 0.17, -0.1))
    c = Armoured('small', B, voxel=0.0055, body_tris=2700, blend=0.03, follow=0.7, cage=0.013, parts_cage=0.005, sharp=190, joint=60)
    m = c.m
    m('hips', (0, 0.3, -0.16), r=0.1, col=main)
    m('hips', (0, 0.31, -0.14), (0, 0.32, 0.0), 0.1, 0.092, main)
    m('chest', (0, 0.315, 0.0), (0, 0.315, 0.14), 0.092, 0.098, main)
    m('chest', (0, 0.29, 0.165), r=0.062, col=cream)
    m('neck', (0, 0.335, 0.19), (0, 0.42, 0.3), 0.066, 0.054, main)
    m('head', (0, 0.452, 0.335), r=0.083, col=main, sq=(1.0, 0.88, 1.04))
    m('head', (0, 0.44, 0.39), (0, 0.412, 0.485), 0.05, 0.024, cream, k=0.02)
    m('head', (0, 0.42, 0.503), r=0.017, col=0x1d1512, k=0.008, plate=1)
    m('jaw', (0, 0.4, 0.36), (0, 0.39, 0.455), 0.027, 0.014, cream, k=0.012)
    m('tail1', (0, 0.32, -0.23), (0, 0.36, -0.42), 0.05, 0.034, main)
    m('tail2', (0, 0.36, -0.42), (0, 0.48, -0.6), 0.034, 0.05, dark)
    m('tail2', (0, 0.49, -0.61), (0, 0.6, -0.68), 0.062, 0.02, 0xe07a24, glow=1)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.045, 0.42, 0.355), r=0.04, col=cream, k=0.02)
        m('arm' + n, P(0.075, 0.29, 0.14), P(0.095, 0.17, 0.11), 0.05, 0.028, main, k=0.02)
        m('fore' + n, P(0.095, 0.17, 0.11), P(0.095, 0.04, 0.145), 0.025, 0.017, dark, k=0.012)
        m('fore' + n, P(0.095, 0.022, 0.155), P(0.097, 0.018, 0.185), 0.022, 0.018, dark, k=0.012)
        m('leg' + n, P(0.08, 0.29, -0.17), P(0.105, 0.175, -0.1), 0.07, 0.036, main, k=0.025)
        m('shin' + n, P(0.105, 0.175, -0.1), P(0.105, 0.09, -0.215), 0.03, 0.019, main, k=0.012)
        m('shin' + n, P(0.105, 0.09, -0.215), P(0.107, 0.025, -0.165), 0.018, 0.018, dark, k=0.012)
        m('shin' + n, P(0.107, 0.02, -0.16), P(0.11, 0.017, -0.11), 0.021, 0.018, dark, k=0.012)
        eye(c, 'head', P(0.064, 0.468, 0.375), 0.021, 0xffd890, dark, x)
        m('head', P(0.052, 0.5, 0.305), P(0.125, 0.61, 0.27), 0.036, 0.082, main, k=0.015, sq=(1, 1, 0.24))                   # ears
        m('head', P(0.125, 0.61, 0.27), P(0.185, 0.74, 0.235), 0.082, 0.02, dark, k=0.015, sq=(1, 1, 0.24))
        m('head', P(0.1, 0.575, 0.3), P(0.15, 0.665, 0.275), 0.036, 0.04, 0xd08a68, k=0.012, cut=True, sq=(1, 1, 0.3))
        claws(c, 'fore' + n, [P(0.095 + o, 0.016, 0.198) for o in (-0.011, 0.011)], 0.024, 0.006, 0.014)
        claws(c, 'shin' + n, [P(0.11 + o, 0.016, -0.098) for o in (-0.011, 0.011)], 0.024, 0.006, 0.014)
    for i in range(8):                                                    # back quills
        z = 0.17 - i * 0.052
        b, h = 'chest' if i < 4 else 'hips', 0.05 + 0.03 * np.sin(i / 7 * np.pi)
        c.horn(b, [(0, 0.395, z), (0, 0.41 + h * 0.6, z - 0.025), (0, 0.41 + h, z - 0.07)], 0.016, 0.003, base=dark, tip=0xffb860, rings=3, sides=5, segs=3, flat=0.6, glow=0.12)
    spots = lambda q, n, a: (0xe8cf9c, (1 - smooth(0.16, 0.22, cells(q * 2.6, 8)[0])) * smooth(-0.1, 0.3, n[:, 1]) * 0.8)
    return c, hide(0.6, dark, cream, fur=0.75, pattern=spots), 768


def medium():
    """Longhorn: a lean grazer with swept, ringed horns."""
    main, dark, cream = 0x9c6a3e, 0x3a261a, 0xd8c09a
    B = {'hips': (None, 0, 1.12, -0.48), 'chest': ('hips', 0, 1.12, 0.28), 'neck': ('chest', 0, 1.24, 0.5), 'head': ('neck', 0, 1.66, 0.82), 'jaw': ('head', 0, 1.6, 0.88), 'tail1': ('hips', 0, 1.24, -0.72), 'tail2': ('tail1', 0, 1.02, -0.82)}
    limbs(B, (0.16, 0.98, 0.33), (0.15, 0.59, 0.32), (0.16, 1.06, -0.48), (0.17, 0.78, -0.34))
    c = Armoured('medium', B, voxel=0.0125, body_tris=4600, blend=0.06, follow=0.7, cage=0.028, parts_cage=0.01, sharp=85, joint=26)
    m = c.m
    m('hips', (0, 1.13, -0.5), r=0.25, col=main, sq=(0.88, 1, 1))
    m('hips', (0, 1.1, -0.38), (0, 1.07, -0.05), 0.228, 0.238, main)
    m('chest', (0, 1.07, -0.05), (0, 1.07, 0.25), 0.238, 0.268, main)
    m('chest', (0, 1.06, 0.36), r=0.245, col=main, sq=(0.8, 1.15, 0.9))
    m('chest', (0, 1.33, 0.2), (0, 1.27, -0.12), 0.115, 0.1, dark)
    m('neck', (0, 1.2, 0.42), (0, 1.62, 0.77), 0.175, 0.098, main)
    m('neck', (0, 1.08, 0.5), (0, 1.48, 0.76), 0.095, 0.055, cream, k=0.05)
    m('head', (0, 1.69, 0.83), r=0.104, col=main, k=0.05)
    m('head', (0, 1.68, 0.9), (0, 1.55, 1.15), 0.083, 0.056, main, k=0.035)
    m('head', (0, 1.545, 1.17), r=0.054, col=dark, k=0.02, sq=(1.05, 0.9, 0.8))
    m('jaw', (0, 1.585, 0.88), (0, 1.495, 1.12), 0.05, 0.034, cream, k=0.02)
    m('tail1', (0, 1.26, -0.7), (0, 1.02, -0.82), 0.045, 0.028, main, k=0.04)
    m('tail2', (0, 1.02, -0.82), (0, 0.74, -0.84), 0.036, 0.05, dark, k=0.03)
    m('tail2', (0, 0.74, -0.84), (0, 0.62, -0.83), 0.045, 0.012, dark, k=0.03)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('chest', P(0.14, 1.2, 0.26), P(0.155, 0.95, 0.38), 0.13, 0.095, main, k=0.05)
        m('arm' + n, P(0.155, 0.99, 0.34), P(0.15, 0.6, 0.32), 0.095, 0.05, main, k=0.04)
        m('fore' + n, P(0.15, 0.59, 0.325), r=0.053, col=main, k=0.02)
        m('fore' + n, P(0.15, 0.58, 0.325), P(0.15, 0.17, 0.315), 0.038, 0.03, dark, k=0.02)
        m('fore' + n, P(0.15, 0.15, 0.315), r=0.04, col=cream, k=0.02)
        m('leg' + n, P(0.13, 1.1, -0.5), P(0.17, 0.79, -0.35), 0.185, 0.095, main, k=0.05)
        m('shin' + n, P(0.17, 0.79, -0.35), P(0.16, 0.54, -0.6), 0.08, 0.043, main, k=0.03)
        m('shin' + n, P(0.16, 0.53, -0.605), r=0.05, col=main, k=0.02)
        m('shin' + n, P(0.16, 0.52, -0.6), P(0.16, 0.17, -0.545), 0.038, 0.03, dark, k=0.02)
        m('shin' + n, P(0.16, 0.15, -0.54), r=0.04, col=cream, k=0.02)
        for bone, px, z in (('fore' + n, 0.15, 0.33), ('shin' + n, 0.16, -0.525)):
            for o in (-0.021, 0.021):                                     # cloven hooves
                m(bone, P(px + o, 0.1, z), P(px + o, 0.03, z + 0.035), 0.021, 0.028, 0x1e1714, k=0.006, plate=1)
        eye(c, 'head', P(0.088, 1.712, 0.875), 0.019, 0xffe2a8, main, x)
        m('head', P(0.03, 1.555, 1.215), r=0.012, col=0x0d0908, cut=True, k=0.01)
        m('head', P(0.08, 1.74, 0.77), P(0.2, 1.77, 0.72), 0.025, 0.044, main, k=0.02, sq=(1, 1, 0.5))
        m('head', P(0.2, 1.77, 0.72), P(0.29, 1.78, 0.7), 0.044, 0.008, dark, k=0.02, sq=(1, 1, 0.5))
        c.horn('head', [P(0.045, 1.77, 0.81), P(0.14, 1.98, 0.72), P(0.25, 2.24, 0.48), P(0.25, 2.46, 0.2), P(0.36, 2.6, 0.12)], 0.042, 0.005, base=0x2e241c, tip=IVORY, rings=26, depth=0.16, sides=7, segs=12, rough=0.5)
    for a, b, r0, r1, bone in (((0, 1.76, 0.74), (0, 1.55, 0.5), 0.06, 0.1, 'neck'), ((0, 1.55, 0.5), (0, 1.37, 0.24), 0.1, 0.09, 'neck'), ((0, 1.38, 0.24), (0, 1.33, 0.0), 0.08, 0.05, 'chest')):
        m(bone, a, b, r0, r1, dark, k=0.025, sq=(0.34, 1, 1))              # upright mane
    c.horn('jaw', [(0, 1.52, 1.0), (0, 1.43, 1.02), (0, 1.33, 0.99)], 0.032, 0.004, base=dark, tip=0x6b4a30, rings=2, depth=0.1, sides=5, segs=3, rough=0.95)

    def stripes(q, n, a):
        w = np.sin(q[:, 2] * 17 + 1.6 * noise(q * 2.2, 5) + q[:, 1] * 3)
        return 0xe6d2ac, smooth(0.72, 0.9, w) * smooth(-0.95, -0.35, q[:, 2]) * smooth(0.45, 0.1, q[:, 2]) * smooth(0.95, 1.15, q[:, 1]) * 0.75
    return c, hide(1.75, dark, cream, fur=0.35, pattern=stripes, wrinkle=0.35, scale=0.6), 1024


def large():
    """Mossback: a tortoise-like grazer carrying a garden of lit mushrooms."""
    main, dark, belly = 0x6a6248, 0x3a3828, 0x8c8060
    B = {'hips': (None, 0, 1.0, -0.65), 'chest': ('hips', 0, 1.0, 0.6), 'neck': ('chest', 0, 1.02, 1.1), 'head': ('neck', 0, 1.12, 1.62), 'jaw': ('head', 0, 1.02, 1.7), 'tail1': ('hips', 0, 0.85, -1.25), 'tail2': ('tail1', 0, 0.68, -1.55)}
    limbs(B, (0.6, 0.86, 0.72), (0.72, 0.48, 0.78), (0.6, 0.86, -0.78), (0.72, 0.48, -0.78))
    c = Armoured('large', B, voxel=0.019, body_tris=4200, blend=0.1, follow=0.6, cage=0.045, parts_cage=0.018, sharp=60, joint=18)
    m = c.m
    m('hips', (0, 0.9, -0.6), (0, 0.9, 0.0), 0.62, 0.68, belly, sq=(1.15, 0.8, 1))
    m('chest', (0, 0.9, 0.0), (0, 0.92, 0.6), 0.68, 0.62, belly, sq=(1.15, 0.8, 1))
    for z, b in ((-0.42, 'hips'), (0.35, 'chest')):
        m(b, (0, 1.12, z), r=0.8, col=dark, sq=(1.06, 0.88, 1.05), plate=1, k=0.15)
    m('neck', (0, 0.98, 0.9), (0, 1.1, 1.55), 0.37, 0.25, main)
    m('head', (0, 1.17, 1.7), r=0.27, col=main, sq=(0.98, 0.86, 1.15))
    m('head', (0, 1.2, 1.88), (0, 1.02, 2.14), 0.17, 0.055, 0x4a4234, k=0.06, plate=1)
    m('jaw', (0, 1.0, 1.7), (0, 0.95, 1.99), 0.16, 0.085, belly, k=0.04)
    m('tail1', (0, 0.88, -1.15), (0, 0.68, -1.55), 0.24, 0.13, main)
    m('tail2', (0, 0.68, -1.55), (0, 0.52, -1.95), 0.13, 0.025, main)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.15, 1.32, 1.6), P(0.2, 1.29, 1.86), 0.07, 0.055, 0x4a4234, k=0.05, plate=1)
        eye(c, 'head', P(0.222, 1.2, 1.83), 0.036, 0xffd070, 0x4a4234, x)
        m('head', P(0.045, 1.13, 2.08), r=0.018, col=0x120e0a, cut=True, k=0.015)
        for up, low, z in (('arm', 'fore', 0.76), ('leg', 'shin', -0.8)):
            m(up + n, P(0.58, 0.86, z), P(0.72, 0.48, z + 0.02), 0.31, 0.24, main, k=0.08)
            m(low + n, P(0.72, 0.48, z + 0.02), P(0.72, 0.16, z + 0.03), 0.235, 0.24, main, k=0.06)
            for i in range(4):
                m(low + n, P(0.76, 0.4 - i * 0.07, z + 0.12), r=0.13, col=dark, plate=0.9, k=0.02, sq=(1.1, 0.5, 1))
            claws(c, low + n, [P(0.72 + o, 0.1, z + 0.21 + 0.03 * (1 - (o / 0.15) ** 2)) for o in (-0.15, -0.05, 0.05, 0.15)], 0.13, 0.055, 0.07)

    def shell_skin(v, n, col, mask):
        grow = smooth(0.1, 0.55, n[:, 1] + 0.6 * fbm(v * 5, 3, 30))
        col = mix(col, hexcol(0x4c6b26) * (0.75 + 0.7 * noise(v * 34, 31))[:, None], grow * 0.92)
        mask = mask.copy()
        mask[:, 1] = 0.93
        return np.clip(col, 0, 1), mask
    greys, rng, seed = (0x6a5f49, 0x5a523f, 0x776b52), np.random.default_rng(4), 1
    for row, (ang, count, r) in enumerate(((0.0, 5, 0.33), (0.55, 5, 0.31), (1.05, 6, 0.27), (1.5, 6, 0.21))):                # scutes in rows
        for i in range(count):
            z = (i - (count - 1) / 2) * 2.2 / count - 0.03
            w = np.sqrt(max(0.05, 1 - (z / 1.42) ** 2))
            for x in ((1,) if row == 0 else (1, -1)):
                up = (np.sin(ang) * x, np.cos(ang) + 0.02, z * 0.45)
                pos = (np.sin(ang) * 0.9 * w * x, 1.08 + np.cos(ang) * 0.77 * w, z)
                c.rock('hips' if z < 0 else 'chest', pos, r * rng.uniform(0.95, 1.08), seed, greys, squash=(1.05, 0.42, 1.0), detail=84, skin=shell_skin, up=up)
                seed += 1
    for i, (a, z, s) in enumerate(((0.3, 0.55, 1.0), (0.42, 0.42, 0.65), (-0.5, 0.1, 1.15), (-0.35, 0.24, 0.6), (0.75, -0.3, 0.9), (0.6, -0.45, 0.6), (-0.2, -0.75, 1.0), (-0.42, -0.68, 0.7), (-0.95, 0.6, 0.7), (0.1, -0.1, 0.55))):   # mushrooms
        w = np.sqrt(1 - (z / 1.42) ** 2)
        p = np.array([np.sin(a) * 0.95 * w, 1.1 + np.cos(a) * 0.86 * w, z])
        d = np.array([np.sin(a) * 0.5, 1, z * 0.15])
        d = d / np.linalg.norm(d) * 0.26 * s
        b = 'hips' if z < 0 else 'chest'
        c.lathe(b, p - d * 0.3, p + d, [(0, 0.03 * s), (0.6, 0.022 * s), (1, 0.02 * s), (1, 0)], 0xd8c9a0, 'cloth', 6, wear=0)
        c.lathe(b, p + d * 0.62, p + d * 1.3, [(0, 0.05 * s), (0.02, 0.115 * s), (0.3, 0.105 * s), (0.7, 0.066 * s), (1, 0)], 0xd06a1c, 'poly', 9, [(0, 1, 0xd06a1c, 'poly', 0.2), (0, 0.12, 0xf0a040, 'poly', 0.6)], wear=0)
    for i in range(12):
        a, z = rng.uniform(-0.9, 0.9), rng.uniform(-0.95, 0.85)
        w = np.sqrt(1 - (z / 1.42) ** 2)
        p = np.array([np.sin(a) * 0.95 * w, 1.13 + np.cos(a) * 0.84 * w, z])
        o = np.array([np.sin(i * 2.4), 0, np.cos(i * 2.4)]) * 0.16
        leaf(c, 'hips' if z < 0 else 'chest', [p, p + o * 0.6 + np.array([0, 0.17, 0]), p + o * 1.7 + np.array([0, 0.12, 0])], 0.045, 0x2f4a1c, 0x86a83e, seed=i, teeth=9, segs=4)
    return c, hide(1.95, dark, belly, scale=1.5, moss=0.7, wrinkle=1.3), 1024


# ---------------------------------------------------------------------- elites

def tuskhulk():
    """Tuskhulk: shaggy four-tusked giant with charged crystals in its hump."""
    main, dark, pale = 0x5e5266, 0x322a3c, 0x8a7c8c
    B = {'hips': (None, 0, 1.95, -1.05), 'chest': ('hips', 0, 2.15, 0.7), 'neck': ('chest', 0, 2.5, 1.35), 'head': ('neck', 0, 2.5, 1.95), 'jaw': ('head', 0, 2.1, 2.1), 'tail1': ('hips', 0, 2.1, -1.8), 'tail2': ('tail1', 0, 1.6, -2.0)}
    limbs(B, (0.68, 1.9, 0.82), (0.74, 1.02, 0.9), (0.62, 1.8, -1.05), (0.7, 1.0, -0.9))
    c = Armoured('tuskhulk', B, voxel=0.027, body_tris=9200, blend=0.14, follow=0.7, cage=0.065, parts_cage=0.022, sharp=36, joint=16)
    m = c.m
    m('hips', (0, 2.0, -1.05), r=0.86, col=main, sq=(0.95, 1, 0.95))
    m('hips', (0, 1.98, -0.8), (0, 2.02, -0.1), 0.88, 0.95, main)
    m('chest', (0, 2.04, -0.1), (0, 2.16, 0.72), 0.95, 1.0, main)
    m('chest', (0, 2.86, 0.42), r=0.7, col=dark, sq=(0.9, 1, 1.15), k=0.3)
    m('neck', (0, 2.5, 1.1), (0, 2.52, 1.85), 0.74, 0.54, dark, k=0.2)
    m('head', (0, 2.56, 2.08), r=0.5, col=main, sq=(0.96, 1.08, 1))
    m('head', (0, 2.92, 2.02), r=0.33, col=dark, k=0.16)
    m('head', (0, 2.42, 2.36), (0, 2.06, 2.78), 0.34, 0.25, pale, k=0.1)
    m('head', (0, 2.04, 2.86), r=0.23, col=pale, sq=(1.15, 0.8, 0.7), k=0.08, plate=0.6)
    m('jaw', (0, 2.02, 2.1), (0, 1.82, 2.55), 0.26, 0.17, pale, k=0.06)
    m('tail1', (0, 2.2, -1.72), (0, 1.6, -2.0), 0.15, 0.08, main, k=0.12)
    m('tail2', (0, 1.6, -2.0), (0, 1.02, -2.05), 0.08, 0.13, dark, k=0.08)
    m('tail2', (0, 1.02, -2.05), (0, 0.8, -2.04), 0.12, 0.02, dark, k=0.06)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.24, 2.74, 2.4), P(0.45, 2.7, 2.1), 0.12, 0.13, dark, k=0.07, plate=0.8)
        eye(c, 'head', P(0.405, 2.55, 2.42), 0.055, 0xcfc4ff, dark, x)
        m('head', P(0.24, 2.16, 2.5), P(0.32, 2.1, 2.66), 0.16, 0.13, pale, k=0.08)
        m('head', P(0.1, 2.07, 3.03), r=0.05, col=0x0c0810, cut=True, k=0.03)
        m('head', P(0.45, 2.66, 1.85), P(0.86, 2.5, 1.65), 0.09, 0.2, main, k=0.06, sq=(1, 1, 0.42))                      # ears
        m('head', P(0.86, 2.5, 1.65), P(0.98, 2.2, 1.6), 0.19, 0.05, dark, k=0.06, sq=(1, 1, 0.42))
        m('chest', P(0.6, 2.3, 0.7), r=0.62, col=main, k=0.2)
        m('arm' + n, P(0.68, 1.95, 0.82), P(0.74, 1.04, 0.9), 0.46, 0.31, main, k=0.12)
        m('fore' + n, P(0.74, 1.02, 0.9), P(0.74, 0.26, 0.93), 0.3, 0.32, dark, k=0.08)
        m('leg' + n, P(0.6, 1.85, -1.05), P(0.7, 1.02, -0.86), 0.52, 0.31, main, k=0.12)
        m('shin' + n, P(0.7, 1.0, -0.88), P(0.7, 0.26, -1.05), 0.29, 0.29, dark, k=0.08)
        for b, px, z in (('fore', 0.74, 1.15), ('shin', 0.7, -0.84)):
            for o in (-0.17, 0.0, 0.17):
                m(b + n, P(px + o, 0.13, z - 0.05 * abs(o) / 0.17), r=0.12, col=0x2a2422, plate=1, k=0.03, sq=(0.85, 1, 0.8))
        c.horn('head', [P(0.27, 2.2, 2.45), P(0.62, 1.62, 2.75), P(0.78, 1.42, 3.4), P(0.62, 1.78, 3.95), P(0.42, 2.12, 4.05)], 0.135, 0.018, base=IVORY_ROOT, tip=IVORY, rings=24, depth=0.06, sides=9, segs=14)
        c.horn('head', [P(0.33, 2.28, 2.3), P(0.68, 1.98, 2.5), P(0.86, 1.94, 2.95), P(0.8, 2.2, 3.25)], 0.085, 0.012, base=IVORY_ROOT, tip=IVORY, rings=16, depth=0.06, sides=7, segs=9)
        rng = np.random.default_rng(8)
        for i in range(11):                                               # coat hanging off the flanks
            z = -1.5 + i * 0.235
            r, l = 0.9 - 0.13 * (z + 0.1) ** 2, rng.uniform(0.62, 0.95)
            m('hips' if z < -0.1 else 'chest', P(r, 1.75 + 0.06 * z, z), P(r * 0.93, 1.75 - l, z - 0.1), 0.21, 0.05, dark if i % 2 else 0x4a3f52, k=0.05, sq=(0.5, 1, 1))
        for i in range(4):                                                # beard and chest hair
            t = i / 3
            m('chest' if i < 2 else 'neck', P(0.42 - 0.3 * t, 1.75 + 0.14 * t, 1.35 + 0.2 * t), P(0.36 - 0.26 * t, 1.0 + 0.16 * t, 1.38 + 0.2 * t), 0.22, 0.05, dark, k=0.06, sq=(1, 1, 0.7))

    def crystal(v, n, col, mask):
        k = smooth(2.9, 3.75, v[:, 1] + 0.15 * noise(v * 6, 3))
        col = mix(np.tile(hexcol(0x2c2748), (len(v), 1)), hexcol(0x6a5cf0), k)
        return col, np.stack([k * 0, np.full(len(v), 0.25), 0.14 + 0.24 * k], 1)
    for i, (x, z, r, lean) in enumerate(((0.0, 0.62, 0.36, 0.1), (0.24, 0.32, 0.32, 0.5), (-0.27, 0.42, 0.29, -0.55), (0.08, 0.05, 0.31, 0.15), (-0.2, -0.05, 0.22, -0.5), (0.3, 0.72, 0.2, 0.7), (-0.18, 0.8, 0.22, -0.35))):
        c.rock('chest', (x, 3.46 - 0.9 * x * x, z), r, 60 + i, (0x504880,), squash=(0.4, 1.5, 0.4), detail=90, skin=crystal, up=(lean, 1, 0.25 * (z - 0.4)))

    def veins(q, n, a, gap):
        w = 1 - smooth(0.0, 0.07, np.abs(noise(q * np.array([4, 3, 4]) + 3, 51)))
        return w * smooth(1.35, 1.75, q[:, 1]) * smooth(0.0, 0.3, noise(q * 1.5, 52)) * 0.75
    return c, hide(3.4, dark, pale, fur=0.95, glow=veins, back=0.6), 1536


def fernclaw():
    """Fernclaw: sloth-like digger wearing a living mantle of ferns."""
    main, dark, pale = 0x5f5a3a, 0x33331f, 0x968a5e
    B = {'hips': (None, 0, 1.3, -0.65), 'chest': ('hips', 0, 1.6, 0.45), 'neck': ('chest', 0, 1.88, 0.85), 'head': ('neck', 0, 2.02, 1.3), 'jaw': ('head', 0, 1.88, 1.42), 'tail1': ('hips', 0, 1.2, -1.25), 'tail2': ('tail1', 0, 1.0, -1.5)}
    limbs(B, (0.58, 1.6, 0.6), (0.78, 0.98, 0.82), (0.48, 1.2, -0.65), (0.6, 0.68, -0.42))
    c = Armoured('fernclaw', B, voxel=0.021, body_tris=6400, blend=0.11, follow=0.7, cage=0.05, parts_cage=0.017, sharp=46, joint=18)
    m = c.m
    m('hips', (0, 1.3, -0.68), r=0.66, col=main)
    m('hips', (0, 1.33, -0.5), (0, 1.46, 0.0), 0.66, 0.7, main)
    m('chest', (0, 1.46, 0.0), (0, 1.62, 0.5), 0.7, 0.7, main)
    m('chest', (0, 1.98, 0.42), r=0.5, col=dark, k=0.25)
    m('chest', (0, 1.32, 0.6), r=0.48, col=pale, k=0.15)
    m('neck', (0, 1.88, 0.75), (0, 2.02, 1.25), 0.43, 0.29, main)
    m('head', (0, 2.08, 1.38), r=0.28, col=main, sq=(0.94, 0.9, 1.08))
    m('head', (0, 2.03, 1.55), (0, 1.92, 1.9), 0.18, 0.115, pale, k=0.06)
    m('head', (0, 1.945, 1.985), r=0.075, col=0x1f1a14, k=0.03, plate=1, sq=(1.2, 0.8, 0.8))
    m('jaw', (0, 1.86, 1.42), (0, 1.8, 1.8), 0.135, 0.075, pale, k=0.035)
    m('tail1', (0, 1.25, -1.2), (0, 1.0, -1.55), 0.2, 0.07, main)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.1, 2.22, 1.6), P(0.22, 2.19, 1.42), 0.07, 0.08, dark, k=0.05)
        eye(c, 'head', P(0.175, 2.1, 1.6), 0.036, 0xd8ffb0, dark, x)
        m('head', P(0.2, 2.26, 1.24), P(0.31, 2.36, 1.16), 0.07, 0.06, main, k=0.04, sq=(1, 1, 0.6))
        m('chest', P(0.46, 1.78, 0.5), r=0.4, col=main, k=0.12)
        m('arm' + n, P(0.56, 1.64, 0.62), P(0.78, 1.0, 0.82), 0.33, 0.21, main, k=0.09)
        m('fore' + n, P(0.78, 0.98, 0.82), P(0.76, 0.34, 0.96), 0.215, 0.18, main, k=0.07)
        m('fore' + n, P(0.76, 0.22, 1.02), r=0.18, col=dark, sq=(1.1, 0.8, 1.1), k=0.06)
        for i, o in enumerate((-0.13, 0.0, 0.13)):
            c.horn('fore' + n, [P(0.76 + o, 0.26, 1.13), P(0.77 + o * 1.25, 0.37, 1.42), P(0.77 + o * 1.4, 0.24, 1.72), P(0.76 + o * 1.35, 0.03, 1.88)], 0.07, 0.007, base=0x2a231b, tip=0xd6c79c, rings=14, depth=0.05, sides=7, segs=8, flat=0.62)
        m('leg' + n, P(0.46, 1.2, -0.66), P(0.6, 0.7, -0.42), 0.42, 0.25, main, k=0.1)
        m('shin' + n, P(0.6, 0.68, -0.42), P(0.6, 0.2, -0.72), 0.23, 0.17, main, k=0.07)
        m('shin' + n, P(0.6, 0.12, -0.7), P(0.62, 0.1, -0.42), 0.14, 0.13, dark, k=0.06)
        claws(c, 'shin' + n, [P(0.62 + o, 0.1, -0.32) for o in (-0.09, 0.0, 0.09)], 0.18, 0.04, 0.08)
        for i in range(5):                                                # shaggy forearms
            t = i / 4
            c.horn('fore' + n, [P(0.86, 1.0 - 0.45 * t, 0.76 + 0.1 * t), P(0.98, 0.82 - 0.45 * t, 0.68 + 0.1 * t), P(0.95, 0.6 - 0.42 * t, 0.58 + 0.12 * t)], 0.09, 0.006, base=dark, tip=0x7f7a4c, rings=2, depth=0.3, sides=5, segs=3, flat=0.45, rough=0.95, seed=i)
    rng = np.random.default_rng(21)
    greens = ((0x24401a, 0x7fae3c), (0x1d3a20, 0x5f9a48), (0x31481a, 0xa4bf4a))
    for i in range(84):                                                   # fern mantle, front rows overlapping back
        t = (i + 0.5) / 84
        z = 0.95 - 1.95 * t
        a = ((i * 0.618) % 1 - 0.5) * 2.9
        top = np.interp(z, [-1.1, -0.5, 0.0, 0.42, 0.8, 1.0], [0.52, 0.66, 0.74, 0.92, 0.6, 0.42])
        cy = np.interp(z, [-1.1, -0.5, 0.0, 0.5, 1.0], [1.26, 1.33, 1.46, 1.62, 1.92])
        d = np.array([np.sin(a), np.cos(a), 0])
        side = np.interp(abs(a), [0, 1.25], [top, 0.68])
        p = np.array([0, cy, z]) + d * (side - 0.05)
        l = rng.uniform(0.45, 0.72)
        b, tip = greens[i % 3]
        leaf(c, 'neck' if z > 0.8 else 'chest' if z > 0 else 'hips', [p, p + d * l * 0.42 + np.array([0, 0.05, -l * 0.4]), p + d * l * 0.38 + np.array([np.sin(a) * 0.1, -0.12, -l * 1.02])], 0.17, b, tip, seed=i, teeth=12, segs=5)
    for i in range(11):                                                   # spore pods
        z, a = 0.7 - i * 0.15, ((i * 0.618 + 0.3) % 1 - 0.5) * 1.9
        top = np.interp(z, [-1.1, -0.5, 0.0, 0.42, 0.8], [0.55, 0.68, 0.76, 0.93, 0.62])
        cy = np.interp(z, [-1.1, -0.5, 0.0, 0.5, 1.0], [1.26, 1.33, 1.46, 1.62, 1.92])
        p = np.array([np.sin(a) * top, cy + np.cos(a) * top, z])
        d = np.array([np.sin(a), np.cos(a) + 0.3, -0.2]) * 0.24
        c.lathe('chest' if z > 0 else 'hips', p, p + d, [(0, 0.012), (0.62, 0.01), (0.64, 0.036), (0.82, 0.05), (1, 0)], 0x3b5a24, 'poly', 7, [(0.63, 1, 0x4fc048, 'lens', 0.45)], wear=0)
    return c, hide(2.6, dark, pale, fur=0.95, moss=0.8, back=0.5), 1536


def ridgefang():
    """Ridgefang: long-jawed sprinter with a double row of heated back blades."""
    main, dark, belly = 0x8c3a28, 0x2c1618, 0xc29468
    B = {'hips': (None, 0, 1.75, -0.2), 'chest': ('hips', 0, 1.92, 0.55), 'neck': ('chest', 0, 2.15, 0.95), 'head': ('neck', 0, 2.5, 1.35), 'jaw': ('head', 0, 2.36, 1.42), 'tail1': ('hips', 0, 1.75, -0.9), 'tail2': ('tail1', 0, 1.7, -1.8), 'tail3': ('tail2', 0, 1.75, -2.5)}
    for x, n in SIDES:
        B['arm' + n], B['leg' + n] = ('chest', 0.35 * x, 1.75, 0.85), ('hips', 0.36 * x, 1.65, -0.15)
        B['shin' + n], B['foot' + n] = ('leg' + n, 0.46 * x, 0.98, 0.2), ('shin' + n, 0.46 * x, 0.32, -0.28)
    c = Armoured('ridgefang', B, voxel=0.019, body_tris=7600, blend=0.1, follow=0.8, cage=0.045, parts_cage=0.016, sharp=50, joint=18)
    m = c.m
    m('hips', (0, 1.76, -0.32), (0, 1.86, 0.2), 0.48, 0.48, main, sq=(0.88, 1, 1))
    m('chest', (0, 1.86, 0.2), (0, 1.94, 0.62), 0.48, 0.42, main, sq=(0.88, 1, 1))
    m('chest', (0, 1.66, 0.5), r=0.36, col=belly)
    m('neck', (0, 2.0, 0.72), (0, 2.46, 1.2), 0.38, 0.25, main)
    m('neck', (0, 1.88, 0.86), (0, 2.28, 1.26), 0.22, 0.14, belly, k=0.08)
    m('head', (0, 2.57, 1.32), r=0.27, col=main, sq=(0.92, 0.88, 1.1))
    m('head', (0, 2.56, 1.45), (0, 2.45, 2.12), 0.2, 0.115, main, k=0.06, sq=(0.9, 0.92, 1))
    m('head', (0, 2.55, 2.1), r=0.08, col=dark, k=0.05)
    m('jaw', (0, 2.3, 1.36), (0, 2.18, 2.0), 0.145, 0.078, belly, k=0.03, sq=(1, 0.75, 1))
    m('jaw', (0, 2.36, 1.5), (0, 2.27, 1.98), 0.075, 0.04, 0x9c3a34, cut=True, k=0.03)
    m('tail1', (0, 1.76, -0.6), (0, 1.7, -1.8), 0.43, 0.21, main, sq=(0.88, 1, 1))
    m('tail2', (0, 1.7, -1.8), (0, 1.75, -2.5), 0.21, 0.11, main)
    m('tail3', (0, 1.75, -2.5), (0, 1.92, -3.3), 0.11, 0.018, dark)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.1, 2.72, 1.66), P(0.22, 2.74, 1.3), 0.06, 0.09, dark, k=0.05, plate=1)                                 # brow
        m('head', P(0.17, 2.4, 1.32), P(0.13, 2.38, 1.62), 0.12, 0.07, main, k=0.05)                                        # jaw muscle
        eye(c, 'head', P(0.182, 2.62, 1.58), 0.036, 0xffd060, dark, x)
        m('head', P(0.05, 2.56, 2.18), r=0.024, col=0x140808, cut=True, k=0.02)
        for i, (u, l) in enumerate(((0.04, 0.11), (0.14, 0.07), (0.24, 0.13), (0.34, 0.08), (0.44, 0.1), (0.54, 0.07), (0.64, 0.08))):
            z, w = 2.14 - u, 0.075 + 0.12 * u
            y = 2.36 + 0.03 * u
            c.horn('head', [P(w, y, z), P(w * 1.06, y - l * 0.55, z), P(w, y - l, z - 0.025)], 0.022, 0.003, base=0x8a7450, tip=0xefe4c4, rings=2, depth=0.03, sides=5, segs=3, rough=0.35, seed=i)
            if i < 6:
                z2, w2 = 2.0 - u, 0.05 + 0.12 * u
                c.horn('jaw', [P(w2, 2.215 + 0.1 * u, z2), P(w2 * 1.1, 2.26 + 0.1 * u + l * 0.35, z2), P(w2, 2.25 + 0.1 * u + l * 0.65, z2 - 0.015)], 0.019, 0.003, base=0x8a7450, tip=0xefe4c4, rings=2, depth=0.03, sides=5, segs=3, rough=0.35, seed=i)
        c.horn('head', [P(0.2, 2.74, 1.26), P(0.32, 2.92, 1.1), P(0.36, 3.08, 0.82)], 0.065, 0.007, base=0x32201c, tip=IVORY, rings=12, sides=7, segs=6)
        c.horn('head', [P(0.23, 2.52, 1.2), P(0.36, 2.56, 1.06), P(0.44, 2.6, 0.86)], 0.045, 0.006, base=0x32201c, tip=IVORY, rings=8, sides=6, segs=4)
        m('arm' + n, P(0.3, 1.82, 0.78), P(0.4, 1.55, 0.95), 0.13, 0.07, main, k=0.05)
        m('arm' + n, P(0.4, 1.55, 0.95), P(0.36, 1.46, 1.2), 0.062, 0.042, dark, k=0.03)
        claws(c, 'arm' + n, [P(0.36 + o, 1.45, 1.22) for o in (-0.03, 0.03)], 0.13, 0.024, 0.08)
        m('leg' + n, P(0.33, 1.7, -0.18), P(0.46, 1.02, 0.18), 0.4, 0.2, main, k=0.1, sq=(0.8, 1, 1))
        m('shin' + n, P(0.46, 1.0, 0.18), P(0.46, 0.7, -0.02), 0.2, 0.14, main, k=0.05)
        m('shin' + n, P(0.46, 0.7, -0.02), P(0.46, 0.34, -0.28), 0.13, 0.082, dark, k=0.05)
        m('foot' + n, P(0.46, 0.33, -0.28), P(0.46, 0.1, -0.05), 0.085, 0.082, dark, k=0.04)
        for o, l in ((-0.12, 0.26), (0.0, 0.34), (0.12, 0.26)):
            m('foot' + n, P(0.46 + o * 0.35, 0.09, -0.03), P(0.46 + o, 0.055, l - 0.04), 0.07, 0.05, dark, k=0.03)
        claws(c, 'foot' + n, [P(0.46 + o, 0.07, l) for o, l in ((-0.12, 0.25), (0.0, 0.33), (0.12, 0.25))], 0.17, 0.038, 0.065)
        for i in range(12):                                               # twin row of blades
            t = i / 11
            z = 0.95 - t * 3.0
            y = np.interp(z, [-2.1, -1.8, -0.9, -0.3, 0.3, 0.7, 0.95], [1.86, 1.9, 2.1, 2.22, 2.32, 2.36, 2.47]) - 0.05
            h = 0.16 + 0.36 * np.sin(min(1, t * 1.25 + 0.12) * np.pi) ** 1.2
            w = 0.13 - 0.06 * t
            b = 'neck' if z > 0.75 else 'chest' if z > 0.2 else 'hips' if z > -0.75 else 'tail1' if z > -1.75 else 'tail2'
            c.horn(b, [P(w, y - 0.05, z), P(w * 1.6, y + h * 0.6, z - 0.08), P(w * 1.7, y + h, z - 0.26)], 0.1 - 0.035 * t, 0.006, base=0xff7a38, tip=0x1d1012, rings=5, depth=0.08, sides=6, segs=5, flat=0.38, rough=0.4, glow=0.0, seed=i)

    def stripes(q, n, a):
        w = np.sin(q[:, 2] * 11 + 2.2 * noise(q * 2.5, 5) + np.abs(q[:, 0]) * 4)
        return dark, smooth(0.25, 0.65, w) * smooth(-0.35, 0.3, n[:, 1]) * 0.85

    def heat(q, n, a, gap):
        y = np.interp(q[:, 2] / (2 / 3.0), [-2.1, -1.8, -0.9, -0.3, 0.3, 0.7, 0.95], [1.86, 1.9, 2.1, 2.22, 2.32, 2.36, 2.47]) * 2 / 3.0
        near = smooth(0.11, 0.0, np.abs(q[:, 1] - y) + np.maximum(0, np.abs(q[:, 0]) - 0.13))
        return near * (1 - smooth(0.05, 0.2, gap)) * smooth(0.75, 0.55, q[:, 2]) * smooth(-1.4, -1.1, q[:, 2]) * 0.9
    return c, hide(3.0, dark, belly, scale=1.1, pattern=stripes, glow=heat, back=0.5), 1536


BUILDERS = {'small': small, 'medium': medium, 'large': large, 'ridgefang': ridgefang, 'tuskhulk': tuskhulk, 'fernclaw': fernclaw}

if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'models'))
    for name in sys.argv[1:] or BUILDERS:
        t = time.time()
        c, skin, tex = BUILDERS[name]()
        c.build(skin, os.path.join(root, name + '.glb'), tex if tex < 1024 else 1024 if DRAFT else tex)
        print(f'{name}: {time.time() - t:.0f}s', flush=True)
