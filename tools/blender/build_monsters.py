"""Builds models/<monster>.glb.

    pip install bpy scipy scikit-image        # Blender 5 as a Python module
    python tools/blender/build_monsters.py [cindermaw stormveil ...]

Bone names and positions must match the skeletons in js/render/models.js,
because the game's animation drives them by name.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptkit import *  # noqa: E402,F403

SIDES = ((1, 'L'), (-1, 'R'))


def limb_bones(b, names, pts, parent):
    for x, n in SIDES:
        prev = parent
        for name, (px, y, z) in zip(names, pts):
            b[name + n] = (prev, px * x, y, z)
            prev = name + n


# ---------------------------------------------------------------------- Cindermaw

def cindermaw():
    """Furnace beast: charred plates over molten flesh, with a second mouth torn down its belly."""
    hide, char, meat, belly = 0x4a3530, 0x1d1514, 0x5f3d33, 0x6e4c40
    B = {'hips': (None, 0, 1.95, -0.05), 'spine': ('hips', 0, 2.45, 0.02), 'chest': ('spine', 0, 3.05, 0.22), 'neck': ('chest', 0, 3.62, 0.72), 'head': ('neck', 0, 3.72, 1.08), 'jaw': ('head', 0, 3.58, 1.12),
         'tail1': ('hips', 0, 1.8, -0.55), 'tail2': ('tail1', 0, 1.45, -1.25), 'tail3': ('tail2', 0, 1.2, -1.95)}
    limb_bones(B, ('arm', 'fore', 'hand'), ((1.02, 3.38, 0.3), (1.56, 2.4, 0.25), (1.56, 1.25, 0.66)), 'chest')
    limb_bones(B, ('leg', 'shin', 'foot'), ((0.52, 1.85, 0), (0.66, 1.08, 0.3), (0.66, 0.32, -0.08)), 'hips')
    c = Creature('cindermaw', B, voxel=0.023, body_tris=16000, blend=0.09)
    m = c.m
    m('hips', (0, 1.95, -0.05), r=0.56, col=hide, sq=(1.05, 0.85, 0.9), k=0.15)
    m('spine', (0, 2.1, 0.02), (0, 2.75, 0.15), 0.5, 0.68, belly, k=0.15)
    m('chest', (-0.36, 3.02, 0.2), (0.36, 3.02, 0.2), 0.74, col=hide, k=0.18)
    m('chest', (0, 3.45, -0.15), r=0.66, col=char, sq=(1.3, 0.8, 0.9), k=0.18, plate=1)
    for i in range(6):                                                    # spine ridge
        y = 3.62 - i * 0.3
        m('chest' if i < 3 else 'spine' if i < 5 else 'hips', (0, y, -0.62 + abs(i - 2) * 0.055), r=0.17, col=char, plate=1, k=0.08)
    m('neck', (0, 3.45, 0.4), (0, 3.68, 0.98), 0.44, 0.33, hide, k=0.12)
    # Skull
    m('head', (0, 3.86, 1.02), r=0.33, col=char, sq=(1.05, 0.85, 1.1), plate=0.8)
    m('head', (0, 3.78, 1.12), (0, 3.71, 1.62), 0.27, 0.16, hide, k=0.08)
    m('head', (0, 3.88, 1.2), (0, 3.80, 1.60), 0.1, 0.075, char, k=0.05, plate=0.8)
    m('jaw', (0, 3.5, 1.05), (0, 3.42, 1.55), 0.22, 0.13, char, k=0.03)
    m('jaw', (0, 3.36, 1.50), r=0.09, col=char, k=0.05)
    m('tail1', (0, 1.85, -0.4), (0, 1.45, -1.25), 0.4, 0.27, hide, k=0.14)
    m('tail2', (0, 1.45, -1.25), (0, 1.2, -1.95), 0.27, 0.17, hide)
    m('tail3', (0, 1.2, -1.95), (0, 1.25, -2.65), 0.17, 0.04, char, plate=1)
    for i in range(9):
        t = i / 8
        m('tail1' if t < 0.35 else 'tail2' if t < 0.7 else 'tail3', (0, 1.98 - t * 0.62 + 0.18 * (1 - t), -0.6 - t * 1.75), r=0.15 - t * 0.09, col=char, plate=1, k=0.05)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.17, 3.93, 1.33), P(0.3, 3.99, 1.06), 0.085, 0.1, char, k=0.04, plate=0.6)      # brow
        m('head', P(0.24, 3.70, 1.12), P(0.17, 3.66, 1.42), 0.12, 0.07, meat, k=0.05)                 # cheek
        m('head', P(0.10, 3.76, 1.66), r=0.07, col=hide, k=0.04)
        m('jaw', P(0.17, 3.55, 1.05), P(0.12, 3.44, 1.45), 0.11, 0.08, meat, k=0.04)
        m('neck', P(0.3, 3.75, 0.95), P(0.14, 3.2, 0.72), 0.1, 0.1, meat, k=0.05)
        m('neck', P(0.28, 3.86, 0.7), P(0.78, 3.72, 0.05), 0.22, 0.24, hide, k=0.1)                   # trapezius
        m('chest', P(0.52, 3.2, 0.72), P(0.2, 3.02, 0.86), 0.3, 0.2, meat, k=0.06)                    # pectorals
        m('chest', P(0.78, 3.0, -0.1), P(0.5, 2.3, -0.12), 0.34, 0.22, hide, k=0.08)                  # lats
        for i in range(3):
            m('spine', P(0.60, 2.72 - i * 0.2, 0.42 - i * 0.04), P(0.36, 2.60 - i * 0.2, 0.62 - i * 0.05), 0.11, 0.085, meat, k=0.04)   # ribs
        m('arm' + n, P(1.0, 3.48, 0.22), r=0.42, col=char, plate=1, sq=(1.05, 0.9, 1))
        m('arm' + n, P(1.12, 3.36, 0.46), P(1.36, 2.98, 0.34), 0.27, 0.17, hide, k=0.05)
        m('arm' + n, P(1.16, 3.36, 0.04), P(1.42, 2.95, 0.08), 0.28, 0.17, hide, k=0.05)
        m('arm' + n, P(1.2, 3.1, 0.38), P(1.5, 2.55, 0.36), 0.19, 0.15, meat, k=0.05)                 # biceps
        m('arm' + n, P(1.28, 3.1, 0.06), P(1.56, 2.55, 0.06), 0.21, 0.15, hide, k=0.05)               # triceps
        m('fore' + n, P(1.57, 2.42, 0.08), r=0.17, col=char, plate=0.8, k=0.06)
        m('fore' + n, P(1.66, 2.3, 0.26), P(1.66, 1.5, 0.56), 0.26, 0.28, char, k=0.07, plate=1, glow=0.3)
        m('fore' + n, P(1.47, 2.3, 0.32), P(1.5, 1.5, 0.62), 0.22, 0.24, meat, k=0.06)
        m('fore' + n, P(1.6, 1.95, 0.24), P(1.62, 1.42, 0.46), 0.24, 0.3, char, k=0.08, plate=1, glow=0.3)
        m('hand' + n, P(1.57, 1.2, 0.68), r=0.3, col=char, sq=(1.0, 0.8, 1), plate=0.7, glow=0.2)
        for j, o in enumerate((-0.23, -0.07, 0.09, 0.25)):
            m('hand' + n, P(1.56 + o, 1.12, 0.88), P(1.55 + o * 1.1, 0.9, 0.99), 0.098, 0.085, char, k=0.035, plate=0.5)
            m('hand' + n, P(1.55 + o * 1.1, 0.9, 0.99), P(1.53 + o * 1.1, 0.7, 0.97), 0.085, 0.062, char, k=0.025, plate=0.5)
        m('hand' + n, P(1.34, 1.14, 0.74), P(1.22, 0.92, 0.92), 0.1, 0.065, char, k=0.04)
        m('hips', P(0.34, 1.9, -0.32), r=0.4, col=hide, k=0.1)
        m('leg' + n, P(0.52, 1.86, 0.08), P(0.62, 1.22, 0.38), 0.33, 0.18, meat, k=0.06)
        m('leg' + n, P(0.74, 1.86, 0.0), P(0.78, 1.25, 0.24), 0.28, 0.16, hide, k=0.05)
        m('leg' + n, P(0.5, 1.8, -0.18), P(0.62, 1.16, 0.1), 0.32, 0.16, hide, k=0.06)
        m('shin' + n, P(0.66, 1.12, 0.38), r=0.2, col=char, plate=1, k=0.05)
        m('shin' + n, P(0.66, 1.05, 0.12), P(0.66, 0.5, -0.12), 0.23, 0.11, meat, k=0.05)
        m('shin' + n, P(0.67, 1.0, 0.3), P(0.66, 0.36, 0.02), 0.15, 0.13, char, k=0.05, plate=1)
        m('foot' + n, P(0.66, 0.24, -0.1), P(0.67, 0.18, 0.2), 0.19, 0.17, char, plate=0.6)
        for o in (-0.16, 0.0, 0.16):
            m('foot' + n, P(0.67 + o, 0.17, 0.24), P(0.67 + o * 1.35, 0.11, 0.52), 0.11, 0.085, char, k=0.035, plate=0.4)
        m('head', P(0.185, 3.845, 1.42), r=0.06, col=0x100808, cut=True, k=0.03)
        m('head', P(0.06, 3.78, 1.80), r=0.03, col=0x100808, cut=True, k=0.02)
        m('jaw', P(0.0, 3.555, 1.30), P(0.0, 3.55, 1.75), 0.05, col=0x3a0c08, cut=True, k=0.02, glow=0.35)
    # The belly maw
    m('spine', (0, 2.98, 0.98), (0, 2.12, 0.62), 0.15, 0.09, 0x4a0d06, cut=True, k=0.05, glow=1.0)
    m('spine', (0, 2.72, 0.80), (0, 2.45, 0.70), 0.16, 0.13, 0x4a0d06, cut=True, k=0.05, glow=1.0)

    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        c.horn('head', [P(0.24, 3.98, 1.0), P(0.56, 4.14, 0.9), P(0.72, 4.26, 1.25), P(0.56, 4.34, 1.68)], 0.135, rings=22, sides=10, segs=14)
        c.horn('head', [P(0.27, 3.82, 0.92), P(0.46, 3.84, 0.72), P(0.58, 3.98, 0.52)], 0.07, rings=9, sides=7, segs=6, seed=3)
        c.ball('head', P(0.172, 3.845, 1.425), 0.047, 0xffc070)
        for i in range(6):
            z, w = 1.70 - i * 0.085, 0.085 + i * 0.022
            L = 0.12 if i in (0, 1) else 0.075
            c.horn('head', [P(w, 3.64, z), P(w * 1.04, 3.60 - L * 0.4, z + 0.012), P(w * 0.98, 3.62 - L, z)], 0.027 if i > 1 else 0.034, 0.004, base=0x7c5c3c, tip=0xe8dcc0, rings=2, depth=0.03, sides=6, segs=4, seed=i)
            c.horn('jaw', [P(w * 0.92, 3.49, z - 0.05), P(w, 3.52 + L * 0.4, z - 0.035), P(w * 0.98, 3.49 + L, z - 0.045)], 0.026, 0.004, base=0x7c5c3c, tip=0xe8dcc0, rings=2, depth=0.03, sides=6, segs=4, seed=i + 7)
        for i in range(7):                                                # teeth around the belly maw
            t = i / 6
            y, z, w = 2.93 - t * 0.74, 0.985 - t * 0.30, 0.155 - abs(t - 0.45) * 0.09
            c.horn('spine' if t > 0.15 else 'chest', [P(w + 0.05, y, z - 0.03), P(w * 0.7, y + 0.01, z + 0.075), P(w * 0.18, y - 0.02, z + 0.055)], 0.048 - 0.012 * abs(t - 0.5), 0.005, base=0x2a1a16, tip=0xe0c89c, rings=5, depth=0.05, sides=7, segs=5, seed=i)
        c.horn('arm' + n, [P(1.16, 3.72, 0.2), P(1.48, 3.98, 0.08), P(1.6, 4.36, 0.12)], 0.17, rings=12, sides=9, segs=9, seed=5)
        c.horn('arm' + n, [P(1.32, 3.5, 0.12), P(1.7, 3.62, 0.0), P(1.94, 3.88, -0.02)], 0.125, rings=10, sides=8, segs=8, seed=6)
        c.horn('arm' + n, [P(1.02, 3.78, -0.08), P(1.2, 4.0, -0.3), P(1.24, 4.26, -0.42)], 0.1, rings=9, sides=7, segs=7, seed=8)
        for i, (y, r) in enumerate(((2.2, 0.1), (1.92, 0.085), (1.66, 0.07))):
            c.horn('fore' + n, [P(1.82, y, 0.2 + i * 0.1), P(2.04, y + 0.12, -0.02 + i * 0.1), P(2.1, y + 0.36, -0.2 + i * 0.1)], r, rings=8, sides=7, segs=6, seed=i + 11)
        for j, o in enumerate((-0.23, -0.07, 0.09, 0.25)):
            c.horn('hand' + n, [P(1.53 + o * 1.1, 0.74, 0.98), P(1.52 + o * 1.1, 0.54, 1.03), P(1.5 + o * 1.1, 0.36, 0.95)], 0.06, 0.005, base=0x1c1412, tip=0xb89a70, rings=4, depth=0.03, sides=7, segs=6, seed=j)
        c.horn('hand' + n, [P(1.23, 0.95, 0.91), P(1.15, 0.8, 1.0), P(1.13, 0.64, 0.98)], 0.05, 0.005, base=0x1c1412, tip=0xb89a70, rings=4, depth=0.03, sides=7, segs=5)
        for o in (-0.16, 0.0, 0.16):
            c.horn('foot' + n, [P(0.67 + o * 1.35, 0.13, 0.5), P(0.67 + o * 1.4, 0.13, 0.66), P(0.67 + o * 1.4, 0.02, 0.8)], 0.06, 0.005, base=0x1c1412, tip=0xb89a70, rings=4, depth=0.03, sides=7, segs=5)
        for i in range(7):                                                # dorsal spikes
            t = i / 6
            y, z, L = 3.95 - t * 1.75, -0.42 - np.sin(t * 2.4) * 0.36, 0.78 - abs(t - 0.3) * 0.7
            c.horn('chest' if t < 0.55 else 'spine' if t < 0.8 else 'hips', [P(0.22 * (1 + t * 0.2), y, z), P(0.34, y + L * 0.4, z - L * 0.5), P(0.36, y + L * 0.95, z - L * 0.75)], 0.13 * (1.1 - t * 0.4), rings=11, sides=8, segs=8, seed=i)

    def skin(p, n, a):
        pl = smooth(0.25, 0.65, a['plate'] + 0.18 * fbm(p * 2.2, 3, 4))
        q = p + 0.05 * np.stack([noise(p * 6, i) for i in (31, 32, 33)], 1)
        _, gap, cid = cells(q * 4.4, 3)
        slab = smooth(0.03, 0.17, gap)
        _, g2, _ = cells(q * 17, 8)
        scale = smooth(0.0, 0.3, g2)
        ax = a['axis']
        along = (p * ax).sum(1)[:, None] * ax
        fibre = fbm((p - along) * 26 + along * 3, 3, 5)
        fold = np.abs(noise(p * np.array([5, 13, 5]) + 4, 6))
        crag = fbm(p * 11, 4, 7)
        d = pl * (0.040 * slab + 0.022 * (cid - 0.5) * slab + 0.020 * crag) + (1 - pl) * (0.007 * scale + 0.017 * fibre - 0.013 * (1 - smooth(0, 0.16, fold)) + 0.006 * crag)
        d *= 1 - 0.75 * a['carve']
        col = a['col'] * (1.0 + 0.55 * fbm(p * 3, 4, 9))[:, None]
        col = mix(col, hexcol(0x120d0d), pl * 0.72)
        col = mix(col, hexcol(0x57504c), pl * slab * smooth(0.02, 0.35, crag) * 0.5)      # ash on raised slabs
        col *= (0.55 + 0.45 * mix(scale, slab, pl))[:, None] * (0.8 + 0.5 * np.clip(fibre + 0.35, 0, 1))[:, None]
        heat = smooth(-0.32, 0.12, fbm(p * 1.3 + 2, 3, 12)) * smooth(0.9, 1.9, p[:, 1])
        glow = pl * (1 - smooth(0.0, 0.075, gap)) * heat * 0.95
        glow = np.maximum(glow, smooth(0.25, 0.8, a['glow'] * np.where(a['carve'] > 0.25, 1.15, 0.0)))
        near = np.exp(-((p[:, 0] / 0.42) ** 2 + ((p[:, 1] - 2.6) / 0.55) ** 2)) * smooth(0.35, 0.6, p[:, 2])
        glow = np.maximum(glow, near * (1 - smooth(0.0, 0.07, np.abs(noise(p * 6.5, 14)))) * 0.75)       # veins feeding the maw
        rough = np.clip(0.74 + 0.16 * crag - 0.2 * (1 - pl) * scale + 0.1 * pl, 0.3, 1)
        return d, col, rough, np.clip(glow, 0, 1)
    return c, skin


# ---------------------------------------------------------------------- Stormveil

def stormveil():
    """Living thunderhead: a hooded, many-eyed drifter with manta wings and lightning under its skin."""
    skin_, deep, pale, vent = 0x1f3a55, 0x0c1828, 0x6f9fb2, 0x2f6f8f
    B = {'hips': (None, 0, 2.3, 0), 'spine': ('hips', 0, 2.8, 0), 'chest': ('spine', 0, 3.3, 0.12), 'neck': ('chest', 0, 3.75, 0.35), 'head': ('neck', 0, 4.0, 0.6), 'jaw': ('head', 0, 3.85, 0.7)}
    ring = [(np.cos(i / 6 * 6.283 + 0.52), np.sin(i / 6 * 6.283 + 0.52)) for i in range(6)]
    for i, (cx, cz) in enumerate(ring):
        B[f't{i}a'] = ('hips', cx * 0.28, 2.1, cz * 0.28)
        B[f't{i}b'] = (f't{i}a', cx * 0.5, 1.45, cz * 0.5)
        B[f't{i}c'] = (f't{i}b', cx * 0.62, 0.8, cz * 0.62)
    limb_bones(B, ('wing', 'tip'), ((0.4, 3.55, -0.15), (1.5, 4.1, -0.45)), 'chest')
    limb_bones(B, ('arm', 'fore'), ((0.6, 3.35, 0.2), (0.95, 2.8, 0.35)), 'chest')
    c = Creature('stormveil', B, voxel=0.02, body_tris=15000, blend=0.09)
    m = c.m
    m('hips', (0, 2.28, 0), r=0.36, col=skin_, k=0.14)
    m('spine', (0, 2.4, 0), (0, 3.0, 0.05), 0.27, 0.38, pale, k=0.12)
    m('chest', (-0.2, 3.28, 0.1), (0.2, 3.28, 0.1), 0.44, col=skin_, k=0.14)
    m('chest', (0, 3.5, -0.25), r=0.36, col=deep, plate=1, k=0.12)
    m('neck', (0, 3.5, 0.15), (0, 3.95, 0.45), 0.29, 0.22, skin_, k=0.1)
    # Hood sweeping back from a long skull
    m('head', (0, 4.14, 0.42), (0, 3.99, 0.98), 0.26, 0.13, skin_, k=0.08)
    m('head', (0, 4.28, 0.18), r=0.33, col=deep, sq=(1.1, 0.85, 1.1), plate=1, k=0.1)
    m('head', (0, 4.36, 0.0), (0, 4.72, -0.72), 0.25, 0.05, deep, k=0.1, plate=1)
    m('head', (0, 4.24, 0.5), (0, 4.10, 0.98), 0.09, 0.05, deep, k=0.05, plate=1)
    m('jaw', (0, 3.85, 0.62), (0, 3.80, 0.93), 0.12, 0.06, pale, k=0.03)
    for i in range(7):                                                    # vertebral fins
        t = i / 6
        m('chest' if t < 0.4 else 'spine' if t < 0.8 else 'hips', (0, 3.72 - t * 1.45, -0.56 + 0.22 * t), (0, 3.80 - t * 1.45, -0.72 + 0.26 * t), 0.09, 0.03, deep, k=0.06, plate=1)
    for i, (cx, cz) in enumerate(ring):
        m(f't{i}a', (cx * 0.2, 2.25, cz * 0.2), (cx * 0.5, 1.45, cz * 0.5), 0.2, 0.145, skin_, k=0.1)
        m(f't{i}b', (cx * 0.5, 1.45, cz * 0.5), (cx * 0.62, 0.8, cz * 0.62), 0.145, 0.088, skin_, k=0.06)
        m(f't{i}c', (cx * 0.62, 0.8, cz * 0.62), (cx * 0.86, 0.22, cz * 0.86), 0.088, 0.02, pale, k=0.05, glow=0.12)
        for j in range(8):                                                # suckers on the inside
            t = j / 7
            y = 1.9 - t * 1.35
            r_ = np.interp(y, (0.22, 0.8, 1.45, 2.25), (0.86, 0.62, 0.5, 0.2)) - np.interp(y, (0.22, 0.8, 1.45, 2.25), (0.02, 0.085, 0.14, 0.2))
            m(f't{i}a' if y > 1.45 else f't{i}b' if y > 0.8 else f't{i}c', (cx * r_, y, cz * r_), r=0.05 - t * 0.02, col=pale, k=0.02, glow=0.5)
    for i in range(5):                                                    # beard of feelers
        for x, n in SIDES:
            m('jaw', ((0.03 + i * 0.035) * x, 3.80, 0.92 - i * 0.075), ((0.07 + i * 0.075) * x, 3.42 + i * 0.03, 1.0 - i * 0.09), 0.045, 0.028, pale, k=0.025)
            m('jaw', ((0.07 + i * 0.075) * x, 3.42 + i * 0.03, 1.0 - i * 0.09), ((0.06 + i * 0.1) * x, 3.06 + i * 0.07, 0.92 - i * 0.1), 0.028, 0.008, pale, k=0.02, glow=0.6)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.12, 4.17, 0.8), P(0.25, 4.24, 0.42), 0.075, 0.1, deep, k=0.04, plate=0.8)     # brow
        m('head', P(0.2, 4.02, 0.5), P(0.12, 3.95, 0.86), 0.1, 0.06, skin_, k=0.04)
        m('head', P(0.26, 4.26, 0.2), P(0.56, 4.24, -0.3), 0.17, 0.05, deep, k=0.08, plate=1)       # hood edge
        m('neck', P(0.2, 4.0, 0.35), P(0.3, 3.45, 0.2), 0.1, 0.13, skin_, k=0.05)
        for i in range(4):                                                # gill slits
            m('neck', P(0.27 + i * 0.012, 3.86 - i * 0.09, 0.36 - i * 0.03), P(0.31 + i * 0.012, 3.84 - i * 0.09, 0.2 - i * 0.03), 0.022, col=vent, cut=True, k=0.02, glow=0.8)
        m('chest', P(0.42, 3.42, 0.32), P(0.12, 3.2, 0.5), 0.2, 0.13, skin_, k=0.05)
        for i in range(4):
            m('spine', P(0.33, 3.02 - i * 0.14, 0.18), P(0.1, 2.9 - i * 0.14, 0.37 - i * 0.015), 0.055, 0.035, pale, k=0.03)
        m('wing' + n, P(0.3, 3.55, -0.1), P(1.5, 4.1, -0.45), 0.2, 0.085, deep, k=0.1, plate=0.7)
        m('wing' + n, P(0.35, 3.3, -0.1), P(1.0, 3.8, -0.32), 0.17, 0.06, skin_, k=0.08)
        m('tip' + n, P(1.5, 4.1, -0.45), P(2.72, 3.76, -0.7), 0.085, 0.02, deep, k=0.05, plate=0.7)
        m('arm' + n, P(0.52, 3.42, 0.18), r=0.2, col=deep, k=0.06, plate=0.8)
        m('arm' + n, P(0.6, 3.36, 0.24), P(0.95, 2.82, 0.36), 0.12, 0.08, skin_, k=0.05)
        m('arm' + n, P(0.68, 3.34, 0.12), P(0.98, 2.84, 0.26), 0.11, 0.07, skin_, k=0.05)
        m('fore' + n, P(0.96, 2.82, 0.33), P(0.86, 2.4, 0.84), 0.105, 0.06, skin_, k=0.05)
        m('fore' + n, P(1.0, 2.88, 0.24), P(0.99, 2.62, 0.58), 0.07, 0.05, deep, k=0.05, plate=1)
        for j, o in enumerate((-0.08, 0.0, 0.08)):
            m('fore' + n, P(0.85 + o, 2.4, 0.86), P(0.83 + o * 1.5, 2.25, 1.03), 0.045, 0.03, skin_, k=0.025)
        for ex, ey, ez, er in ((0.155, 4.10, 0.86, 0.055), (0.215, 4.16, 0.68, 0.042), (0.12, 4.02, 0.97, 0.034), (0.25, 4.10, 0.55, 0.03)):
            m('head', P(ex, ey, ez), r=er, col=0x060a10, cut=True, k=0.02)
            c.ball('head', P(ex - 0.006, ey, ez - 0.006), er * 0.86, 0xc8f6ff)
        c.horn('head', [P(0.2, 4.42, 0.22), P(0.44, 4.68, -0.12), P(0.5, 5.02, -0.66), P(0.4, 5.18, -1.02)], 0.085, base=0x1a2c3c, tip=0x9fd0dc, rings=18, sides=8, segs=11, rough=0.35)
        c.horn('head', [P(0.36, 4.3, 0.02), P(0.58, 4.4, -0.28), P(0.66, 4.55, -0.62)], 0.055, base=0x1a2c3c, tip=0x9fd0dc, rings=10, sides=7, segs=7, rough=0.35, seed=4)
        c.horn('wing' + n, [P(1.48, 4.12, -0.42), P(1.58, 4.34, -0.36), P(1.6, 4.52, -0.22)], 0.05, base=0x1a2c3c, tip=0xbfe6ee, rings=5, sides=7, segs=5, rough=0.35)
        for o in (-0.08, 0.0, 0.08):
            c.horn('fore' + n, [P(0.83 + o * 1.5, 2.27, 1.01), P(0.81 + o * 1.6, 2.15, 1.12), P(0.79 + o * 1.6, 1.98, 1.1)], 0.03, 0.003, base=0x14222e, tip=0xcfe9ee, rings=3, depth=0.03, sides=6, segs=5, rough=0.3)

        def wing_weights(v, n=n):
            t = smooth(1.25, 1.8, np.abs(v[:, 0]))
            root = 0.5 * (1 - smooth(0.2, 0.6, np.abs(v[:, 0])))
            return {'chest': root, 'wing' + n: (1 - root) * (1 - t), 'tip' + n: t}
        c.sheet(wing_weights, ([P(0.22, 3.42, -0.2), P(0.9, 3.8, -0.34), P(1.5, 4.08, -0.46), P(2.15, 3.95, -0.6), P(2.7, 3.76, -0.7)],
                               [P(0.16, 2.1, -0.36), P(0.85, 2.0, -0.62), P(1.6, 2.25, -0.8), P(2.3, 2.75, -0.88), P(2.95, 3.35, -0.85)]), 0x16324a, 0x3f8fae, seed=3, glow=0.5, ribs=5)

    def skin(p, n, a):
        pl = smooth(0.3, 0.7, a['plate'] + 0.12 * fbm(p * 3, 3, 4))
        d1, gap, cid = cells(p * np.array([20, 13, 20]), 3)
        scale = smooth(0.0, 0.25, gap)
        ax = a['axis']
        along = (p * ax).sum(1)[:, None] * ax
        fibre = fbm((p - along) * 24 + along * 2, 3, 5)
        ridge = np.sin(((p * ax).sum(1)) * 46 + 1.5 * noise(p * 5, 6))
        d = pl * (0.012 * scale + 0.009 * np.clip(ridge, 0, 1)) + (1 - pl) * (0.010 * fibre + 0.0035 * scale) + 0.004 * fbm(p * 14, 3, 7)
        d *= 1 - 0.7 * a['carve']
        col = a['col'] * (1.0 + 0.6 * fbm(p * 3.2, 4, 9))[:, None]
        spots = smooth(0.12, 0.3, fbm(p * 6, 3, 21))
        col = mix(col, hexcol(0x3f8296), spots * 0.45 * (1 - pl))
        col = mix(col, hexcol(0xa9cdd0), smooth(0.5, 1.0, -n[:, 1]) * 0.25 * (1 - pl))        # paler underneath
        col *= (0.72 + 0.28 * scale)[:, None]
        w = p + 0.10 * np.stack([noise(p * 4, i) for i in (41, 42, 43)], 1)
        bolt = 1 - smooth(0.0, 0.026, np.abs(noise(w * 3.1, 15)))                              # branching light under the skin
        bolt = np.maximum(bolt, 0.7 * (1 - smooth(0.0, 0.03, np.abs(noise(w * 7.3, 17)))) * smooth(-0.1, 0.3, noise(p * 1.7, 18)))
        zone = smooth(-0.15, 0.25, noise(p * 1.5 + 5, 16))
        glow = np.maximum(bolt * zone * 0.6, a['glow'] * 0.7)
        rough = np.clip(0.30 + 0.22 * pl + 0.18 * fbm(p * 9, 3, 8) + 0.1 * (1 - scale), 0.14, 1)
        return d, col, rough, np.clip(glow, 0, 1)
    return c, skin


# ---------------------------------------------------------------------- Duskreaver

def duskreaver():
    """Starved night hunter: bare ribs, a split carapace hood and scythes grown from its wrists."""
    skin_, shell, pale, raw = 0x342c40, 0x15101c, 0x85748c, 0x432a40
    B = {'hips': (None, 0, 2.0, -0.1), 'spine': ('hips', 0, 2.5, -0.05), 'chest': ('spine', 0, 3.0, 0.08), 'neck': ('chest', 0, 3.4, 0.3), 'head': ('neck', 0, 3.62, 0.52), 'jaw': ('head', 0, 3.5, 0.55),
         'tail1': ('hips', 0, 1.7, -0.2), 'tail2': ('tail1', 0, 1.15, -0.45), 'tail3': ('tail2', 0, 0.7, -0.85)}
    limb_bones(B, ('arm', 'fore', 'hand'), ((0.55, 3.22, 0.05), (1.05, 2.7, 0.1), (1.1, 2.1, 0.6)), 'chest')
    limb_bones(B, ('sub',), ((0.35, 2.85, 0.25),), 'chest')
    c = Creature('duskreaver', B, voxel=0.0175, body_tris=14000, blend=0.06)
    m = c.m
    m('hips', (0, 2.08, -0.1), (0, 1.86, -0.14), 0.165, 0.17, skin_, k=0.1)
    m('spine', (0, 2.0, -0.14), (0, 2.72, -0.08), 0.12, 0.15, raw, k=0.08)
    m('chest', (0, 2.86, 0.02), r=0.27, col=raw, sq=(1.05, 1.0, 0.85), k=0.08)
    m('chest', (0, 3.18, 0.02), r=0.32, col=skin_, sq=(1.25, 0.8, 0.9), k=0.1)
    m('chest', (0, 3.32, -0.18), r=0.27, col=shell, sq=(1.35, 0.9, 0.9), plate=1, k=0.08)
    m('neck', (0, 3.25, 0.12), (0, 3.55, 0.4), 0.14, 0.12, skin_, k=0.07)
    # Narrow skull under a split hood
    m('head', (0, 3.74, 0.42), (0, 3.6, 0.80), 0.19, 0.075, pale, k=0.05)
    m('head', (0, 3.66, 0.80), (0, 3.60, 0.90), 0.05, 0.03, pale, k=0.03)
    m('jaw', (0, 3.52, 0.52), (0, 3.43, 0.80), 0.075, 0.035, pale, k=0.02)
    m('head', (0, 3.88, 0.36), r=0.2, col=shell, sq=(1.05, 0.8, 1.15), plate=1, k=0.05)
    for i in range(12):                                                   # vertebrae
        t = i / 11
        m('chest' if t < 0.35 else 'spine' if t < 0.75 else 'hips', (0, 3.38 - t * 1.3, -0.44 + 0.24 * t), (0, 3.41 - t * 1.3, -0.54 + 0.24 * t), 0.062, 0.022, shell, k=0.03, plate=1)
    m('tail1', (0, 1.95, -0.12), (0, 1.15, -0.45), 0.18, 0.125, skin_, k=0.08)
    m('tail2', (0, 1.15, -0.45), (0, 0.7, -0.85), 0.125, 0.08, skin_)
    m('tail3', (0, 0.7, -0.85), (0, 0.58, -1.5), 0.08, 0.03, shell, plate=1)
    for i in range(12):
        t = i / 11
        y = 1.85 - 1.22 * smooth(0, 0.85, t)
        z = np.interp(y, (0.58, 0.7, 1.15, 1.95), (-1.5, -0.85, -0.45, -0.12)) - np.interp(y, (0.58, 0.7, 1.15, 1.95), (0.02, 0.06, 0.1, 0.15))
        y += np.interp(y, (0.58, 0.7, 1.15), (0.03, 0.05, 0.0))
        m('tail1' if t < 0.42 else 'tail2' if t < 0.7 else 'tail3', (0, y, z), (0, y + 0.03, z - 0.09), 0.07 - 0.04 * t, 0.02, shell, k=0.03, plate=1)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.08, 3.80, 0.66), P(0.19, 3.86, 0.42), 0.045, 0.06, shell, k=0.03, plate=0.8)   # brow
        m('head', P(0.15, 3.64, 0.45), P(0.07, 3.59, 0.74), 0.055, 0.03, pale, k=0.03)
        m('head', P(0.09, 3.92, 0.28), P(0.2, 4.1, -0.42), 0.15, 0.035, shell, k=0.045, plate=1)     # hood halves
        m('head', P(0.17, 3.80, 0.24), P(0.36, 3.80, -0.28), 0.11, 0.03, shell, k=0.045, plate=1)
        m('neck', P(0.1, 3.55, 0.42), P(0.05, 3.2, 0.26), 0.045, 0.05, raw, k=0.03)
        m('neck', P(0.13, 3.6, 0.28), P(0.36, 3.36, 0.02), 0.075, 0.09, skin_, k=0.05)
        for i in range(6):                                                # bare ribs
            y, w = 3.02 - i * 0.105, 0.30 - 0.02 * abs(i - 1.5)
            m('chest' if i < 3 else 'spine', P(0.09, y + 0.07, -0.17), P(w, y, 0.05), 0.034, 0.032, pale, k=0.022)
            m('chest' if i < 3 else 'spine', P(w, y, 0.05), P(0.07 + 0.012 * i, y - 0.09, 0.31 - 0.018 * i), 0.032, 0.022, pale, k=0.022)
        m('chest', P(0.34, 3.2, 0.2), P(0.1, 3.06, 0.32), 0.12, 0.07, raw, k=0.04)
        m('hips', P(0.13, 2.14, -0.04), P(0.1, 1.84, -0.12), 0.085, 0.07, raw, k=0.09)
        m('arm' + n, P(0.52, 3.26, 0.04), r=0.165, col=shell, plate=1, k=0.05)
        m('arm' + n, P(0.58, 3.18, 0.1), P(1.03, 2.74, 0.14), 0.09, 0.055, raw, k=0.035)
        m('arm' + n, P(0.62, 3.22, -0.02), P(1.06, 2.74, 0.04), 0.085, 0.055, skin_, k=0.035)
        m('fore' + n, P(1.06, 2.71, 0.06), r=0.085, col=shell, k=0.035, plate=1)
        m('fore' + n, P(1.03, 2.66, 0.14), P(1.08, 2.14, 0.6), 0.08, 0.055, raw, k=0.035)
        m('fore' + n, P(1.12, 2.68, 0.1), P(1.15, 2.2, 0.5), 0.085, 0.075, shell, k=0.035, plate=1)
        m('hand' + n, P(1.1, 2.1, 0.6), r=0.115, col=shell, plate=1, k=0.04)
        m('sub' + n, P(0.27, 2.84, 0.2), P(0.42, 2.46, 0.52), 0.06, 0.04, skin_, k=0.035)
        m('sub' + n, P(0.42, 2.46, 0.52), P(0.24, 2.38, 0.82), 0.038, 0.025, skin_, k=0.03)
        m('head', P(0.105, 3.725, 0.665), P(0.135, 3.745, 0.60), 0.04, 0.035, 0x08050c, cut=True, k=0.02)
        c.ball('head', P(0.108, 3.722, 0.655), (0.032, 0.018, 0.034), 0xe8b0ff)
        c.ball('head', P(0.157, 3.79, 0.555), (0.017, 0.013, 0.02), 0xe8b0ff)
        c.ball('head', P(0.18, 3.76, 0.47), (0.014, 0.011, 0.017), 0xe8b0ff)
        # Scythes: wide in the plane of the swing, thin across it
        c.horn('hand' + n, [P(1.1, 2.18, 0.52), P(1.2, 1.62, 0.8), P(1.12, 0.98, 1.3), P(0.86, 0.6, 1.98)], 0.042, 0.004, base=0x1a1222, tip=0xd9cfe4, rings=26, depth=0.05, sides=8, segs=16, flat=3.6, rough=0.28, power=1.3)
        c.horn('hand' + n, [P(1.13, 2.16, 0.52), P(1.3, 2.52, 0.3), P(1.38, 2.96, 0.24)], 0.03, 0.004, base=0x1a1222, tip=0xb9a8c8, rings=9, sides=7, segs=7, flat=2.4, rough=0.3)
        for i in range(4):                                                # barbs along the blade's back
            t = 0.12 + i * 0.13
            b = spline([(1.1, 2.18, 0.52), (1.2, 1.62, 0.8), (1.12, 0.98, 1.3), (0.86, 0.6, 1.98)], 100)[int(t * 100)]
            c.horn('hand' + n, [P(b[0], b[1] - 0.05, b[2] - 0.09), P(b[0] + 0.02, b[1] - 0.1, b[2] - 0.2), P(b[0] + 0.02, b[1] - 0.06, b[2] - 0.3)], 0.034 - i * 0.004, 0.003, base=0x1a1222, tip=0xb9a8c8, rings=3, sides=6, segs=4, rough=0.3)
        for i in range(5):                                                # needle teeth
            z, w = 0.84 - i * 0.055, 0.035 + i * 0.012
            c.horn('head', [P(w, 3.57 + i * 0.006, z), P(w * 1.05, 3.52, z + 0.012), P(w, 3.47 + i * 0.008, z)], 0.011, 0.002, base=0x7c6c80, tip=0xe6dcea, rings=1, depth=0.02, sides=5, segs=3)
            c.horn('jaw', [P(w * 0.8, 3.455, z - 0.04), P(w * 0.9, 3.50, z - 0.028), P(w * 0.85, 3.54, z - 0.035)], 0.010, 0.002, base=0x7c6c80, tip=0xe6dcea, rings=1, depth=0.02, sides=5, segs=3)
        c.horn('jaw', [P(0.09, 3.5, 0.6), P(0.2, 3.36, 0.78), P(0.1, 3.28, 0.97)], 0.032, 0.003, base=0x1a1222, tip=0xcbbad6, rings=6, sides=7, segs=7, rough=0.3)      # mandible
        c.horn('head', [P(0.2, 3.95, 0.12), P(0.42, 4.14, -0.2), P(0.44, 4.26, -0.72)], 0.05, base=0x1a1222, tip=0xb9a8c8, rings=12, sides=7, segs=8, rough=0.35)
        c.horn('arm' + n, [P(0.56, 3.4, -0.02), P(0.82, 3.7, -0.2), P(0.92, 4.08, -0.24)], 0.07, base=0x1a1222, tip=0xb9a8c8, rings=11, sides=7, segs=8, rough=0.35)
        c.horn('arm' + n, [P(0.66, 3.3, -0.04), P(0.94, 3.42, -0.2), P(1.1, 3.64, -0.26)], 0.05, base=0x1a1222, tip=0xb9a8c8, rings=8, sides=6, segs=6, rough=0.35, seed=5)
        for o in (-0.03, 0.03):
            c.horn('sub' + n, [P(0.25 + o, 2.38, 0.81), P(0.19 + o, 2.35, 0.92), P(0.16 + o, 2.27, 0.97)], 0.017, 0.002, base=0x1a1222, tip=0xd9cfe4, rings=2, sides=5, segs=4)

        def cape(v, n=n):
            low = smooth(2.9, 1.7, v[:, 1])
            return {'chest': 1 - 0.75 * low, 'spine': 0.35 * low, 'hips': 0.4 * low}
        c.sheet(cape, ([P(0.02, 3.42, -0.36), P(0.3, 3.44, -0.3), P(0.62, 3.3, -0.2)],
                       [P(0.06, 1.45, -1.0), P(0.55, 1.2, -1.15), P(1.02, 1.75, -0.9)]), 0x20142c, 0x6a3f86, seed=6, bulge=-0.14, glow=0.4, ribs=4)
    c.horn('tail3', [(0, 0.6, -1.42), (0, 0.66, -1.7), (0, 0.9, -1.95)], 0.045, 0.004, base=0x1a1222, tip=0xd9cfe4, rings=8, sides=7, segs=7, flat=1.8, rough=0.3)

    def skin(p, n, a):
        pl = smooth(0.3, 0.7, a['plate'] + 0.12 * fbm(p * 4, 3, 4))
        ax = a['axis']
        s = (p * ax).sum(1)
        along = s[:, None] * ax
        fibre = fbm((p - along) * 38 + along * 3, 3, 5)
        _, gap, _ = cells(p * 34, 3)
        grain = smooth(0, 0.3, gap)
        rings = np.sin(s * 62 + 2 * noise(p * 6, 6))
        d = pl * (0.006 * np.clip(rings, -0.2, 1) + 0.006 * fbm(p * 18, 3, 7)) + (1 - pl) * (0.011 * fibre + 0.003 * grain)
        d *= 1 - 0.7 * a['carve']
        col = a['col'] * (1.0 + 0.6 * fbm(p * 4, 4, 9))[:, None]
        col *= (0.8 + 0.7 * np.clip(fibre + 0.25, 0, 0.7))[:, None]
        col = mix(col, hexcol(0x4b3560), pl * smooth(0.45, 0.95, n[:, 1]) * 0.45)
        col = mix(col, hexcol(0x6b2450), (1 - pl) * smooth(0.05, 0.3, noise(p * 5, 22)) * 0.35)
        w = p + 0.06 * np.stack([noise(p * 6, i) for i in (41, 42, 43)], 1)
        vein = 1 - smooth(0.0, 0.035, np.abs(noise(w * 5.2, 15)))
        zone = smooth(0.0, 0.3, noise(p * 2.1 + 5, 16))
        chest = np.exp(-((p[:, 0] / 0.16) ** 2 + ((p[:, 1] - 2.72) / 0.32) ** 2 + ((p[:, 2] - 0.04) / 0.22) ** 2))
        glow = np.maximum(vein * zone * 0.75 * (0.4 + 0.6 * (1 - pl)), smooth(0.35, 0.85, chest) * 0.95)       # a light behind the ribs
        tail = smooth(1.5, 0.6, p[:, 1]) * (np.abs(p[:, 0]) < 0.3)
        glow = np.maximum(glow, tail * smooth(0.6, 0.95, rings) * 0.6)
        rough = np.clip(0.36 + 0.14 * (1 - pl) + 0.22 * fbm(p * 11, 3, 8), 0.16, 1)
        return d, col, rough, np.clip(glow, 0, 1)
    return c, skin


# ---------------------------------------------------------------------- Cragback

def cragback():
    """Walking hillside: a slab-backed brute with moss in its joints and a banked fire inside."""
    hide, stone, dark, belly = 0x4d4238, 0x625a50, 0x2a2420, 0x6f5743
    B = {'hips': (None, 0, 2.1, -0.9), 'spine': ('hips', 0, 2.5, -0.1), 'chest': ('spine', 0, 2.4, 0.8), 'neck': ('chest', 0, 2.1, 1.6), 'head': ('neck', 0, 1.95, 2.1), 'jaw': ('head', 0, 1.7, 2.1),
         'tail1': ('hips', 0, 1.9, -1.9), 'tail2': ('tail1', 0, 1.6, -2.6)}
    limb_bones(B, ('arm', 'fore', 'hand'), ((1.15, 2.1, 1.0), (1.4, 1.2, 1.15), (1.4, 0.4, 1.25)), 'chest')
    limb_bones(B, ('leg', 'shin', 'foot'), ((0.95, 1.7, -1.0), (1.1, 0.95, -0.8), (1.1, 0.3, -1.0)), 'hips')
    c = Creature('cragback', B, voxel=0.034, body_tris=15000, blend=0.14, follow=0.35, cage=0.1)
    m = c.m
    m('hips', (0, 2.12, -0.9), r=1.08, col=hide, k=0.25)
    m('spine', (0, 2.42, -0.4), (0, 2.46, 0.5), 1.36, 1.3, hide, k=0.3, plate=0.6)
    m('spine', (0, 1.72, 0.0), r=1.08, col=belly, sq=(1, 0.8, 1.2), k=0.2)
    m('chest', (0, 2.36, 0.9), r=1.12, col=hide, k=0.25)
    m('neck', (0, 2.2, 1.4), (0, 2.02, 2.0), 0.72, 0.55, hide, k=0.2)
    # Blunt, heavy skull with an underbite
    m('head', (0, 2.14, 2.08), r=0.5, col=stone, sq=(1.05, 0.8, 1.0), plate=1, k=0.12)
    m('head', (0, 1.98, 2.2), (0, 1.88, 2.72), 0.38, 0.27, hide, k=0.1)
    m('head', (0, 2.16, 2.3), (0, 2.02, 2.80), 0.17, 0.12, stone, plate=1, k=0.07)
    m('jaw', (0, 1.58, 2.05), (0, 1.52, 2.66), 0.35, 0.25, belly, k=0.05)
    m('jaw', (0, 1.42, 2.68), r=0.2, col=stone, plate=0.8, k=0.1)
    m('tail1', (0, 1.95, -1.7), (0, 1.6, -2.6), 0.47, 0.27, hide, k=0.2)
    m('tail2', (0, 1.6, -2.6), (0, 1.42, -3.1), 0.27, 0.24, dark)
    for i in range(4):                                                    # belly folds
        m('chest' if i > 2 else 'spine' if i > 0 else 'hips', (-0.62, 1.12 - 0.03 * i, -0.7 + i * 0.45), (0.62, 1.12 - 0.03 * i, -0.7 + i * 0.45), 0.24, col=belly, k=0.07)
    for x, n in SIDES:
        P = lambda a, y, z: (a * x, y, z)
        m('head', P(0.2, 2.28, 2.46), P(0.46, 2.26, 2.12), 0.13, 0.16, stone, plate=1, k=0.06)       # brow shelf
        m('head', P(0.38, 1.92, 2.16), P(0.26, 1.84, 2.56), 0.18, 0.13, hide, k=0.07)
        m('head', P(0.13, 1.98, 2.86), r=0.1, col=hide, k=0.05)
        m('jaw', P(0.36, 1.66, 2.02), P(0.2, 1.55, 2.6), 0.17, 0.13, belly, k=0.06)
        m('neck', P(0.5, 2.5, 1.35), P(0.34, 2.24, 1.95), 0.34, 0.22, hide, k=0.12)
        m('chest', P(0.82, 2.66, 0.82), r=0.62, col=stone, plate=1, k=0.16)                           # shoulder boss
        m('chest', P(0.62, 1.7, 1.35), P(0.2, 1.62, 1.5), 0.42, 0.34, belly, k=0.1)
        for i in range(4):
            m('spine', P(1.18, 2.12 - 0.03 * i, 0.42 - i * 0.32), P(0.82, 1.26, 0.36 - i * 0.32), 0.17, 0.14, hide, k=0.07)      # flank ribs
        m('arm' + n, P(1.08, 2.3, 0.98), r=0.58, col=hide, k=0.12)
        m('arm' + n, P(1.24, 2.0, 1.2), P(1.42, 1.32, 1.26), 0.36, 0.25, hide, k=0.08)
        m('arm' + n, P(1.32, 2.0, 0.84), P(1.46, 1.34, 0.96), 0.36, 0.24, hide, k=0.08)
        m('fore' + n, P(1.44, 1.24, 1.04), r=0.32, col=stone, plate=1, k=0.09)
        m('fore' + n, P(1.4, 1.2, 1.2), P(1.41, 0.45, 1.24), 0.33, 0.37, dark, k=0.09, plate=0.9, glow=0.25)
        m('fore' + n, P(1.56, 1.05, 1.18), P(1.56, 0.55, 1.22), 0.25, 0.3, stone, k=0.08, plate=1)
        m('hand' + n, P(1.4, 0.3, 1.33), r=0.37, col=dark, sq=(1.1, 0.7, 1.15), plate=0.7)
        for o in (-0.27, 0.0, 0.27):
            m('hand' + n, P(1.4 + o, 0.24, 1.5), P(1.4 + o * 1.15, 0.17, 1.82), 0.17, 0.13, dark, k=0.05, plate=0.5)
            c.horn('hand' + n, [P(1.4 + o * 1.15, 0.2, 1.84), P(1.4 + o * 1.2, 0.19, 2.02), P(1.4 + o * 1.2, 0.03, 2.18)], 0.115, 0.012, base=0x2b2520, tip=0xa8967a, rings=4, depth=0.04, sides=8, segs=6, rough=0.6)
        m('leg' + n, P(0.92, 1.85, -1.0), r=0.56, col=hide, k=0.12)
        m('leg' + n, P(1.02, 1.7, -0.86), P(1.12, 1.02, -0.66), 0.38, 0.24, hide, k=0.08)
        m('leg' + n, P(0.98, 1.65, -1.2), P(1.1, 1.0, -0.98), 0.36, 0.22, hide, k=0.08)
        m('shin' + n, P(1.12, 0.98, -0.6), r=0.25, col=stone, plate=1, k=0.07)
        m('shin' + n, P(1.1, 0.95, -0.82), P(1.1, 0.36, -1.0), 0.32, 0.28, dark, plate=0.8, k=0.08)
        m('foot' + n, P(1.1, 0.24, -0.88), r=0.33, col=dark, sq=(1.05, 0.65, 1.25), plate=0.6)
        for o in (-0.2, 0.0, 0.2):
            m('foot' + n, P(1.1 + o, 0.18, -0.6), P(1.1 + o * 1.1, 0.14, -0.44), 0.13, 0.11, dark, k=0.04, plate=0.4)
        m('head', P(0.31, 2.13, 2.49), r=0.095, col=0x0c0806, cut=True, k=0.04)
        m('head', P(0.10, 1.99, 2.98), r=0.045, col=0x0c0806, cut=True, k=0.02)
        m('jaw', P(0, 1.70, 2.3), P(0, 1.70, 2.95), 0.05, col=0x3a1408, cut=True, k=0.03, glow=0.3)
        c.ball('head', P(0.30, 2.13, 2.48), 0.07, 0xffcf7a)
        c.horn('jaw', [P(0.24, 1.58, 2.66), P(0.4, 1.68, 2.9), P(0.42, 2.0, 3.02), P(0.36, 2.26, 2.98)], 0.105, 0.012, base=0x3c342c, tip=0xd0bf9c, rings=12, sides=9, segs=10, rough=0.55)
        c.horn('jaw', [P(0.34, 1.62, 2.42), P(0.46, 1.74, 2.54), P(0.46, 1.94, 2.6)], 0.062, 0.008, base=0x3c342c, tip=0xd0bf9c, rings=7, sides=8, segs=6, rough=0.55)
        for i in range(5):
            z, w = 2.84 - i * 0.13, 0.10 + i * 0.05
            c.horn('head', [P(w, 1.74, z), P(w * 1.03, 1.69, z + 0.01), P(w, 1.62, z)], 0.045, 0.012, base=0x6e5f48, tip=0xd0bf9c, rings=2, depth=0.04, sides=6, segs=3, rough=0.6, seed=i)

    greys = (0x6b6359, 0x5a534b, 0x777064, 0x4f4942)

    def rock_skin(v, n, col, mask):
        moss = smooth(0.35, 0.75, n[:, 1] + 0.5 * fbm(v * 4, 3, 30)) * smooth(-0.15, 0.25, fbm(v * 1.6 + 3, 3, 31))
        col = mix(col, hexcol(0x4a5c26) * 0.9, moss * 0.85)
        col = mix(col, hexcol(0x8d8a72), smooth(0.28, 0.42, fbm(v * 9, 3, 33)) * 0.4)            # lichen
        mask = mask.copy()
        mask[:, 1] = 0.9
        return np.clip(col, 0, 1), mask

    rng = np.random.default_rng(12)
    seed = 1
    for row, (a0, count, size) in enumerate(((0.0, 5, 0.74), (0.56, 5, 0.66), (1.05, 5, 0.52), (1.45, 4, 0.40))):      # slabs in overlapping rows
        for i in range(count):
            z = -1.55 + (i + (0.5 if row % 2 else 0)) * 2.75 / count + rng.uniform(-0.05, 0.05)
            R = 1.30 - 0.13 * (z + 0.05) ** 2
            for x in ((1,) if row == 0 else (1, -1)):
                r_ = size * rng.uniform(0.88, 1.15)
                bone = 'hips' if z < -0.75 else 'chest' if z > 0.55 else 'spine'
                c.rock(bone, (np.sin(a0) * R * x, 2.42 + np.cos(a0) * R, z), r_, seed, greys, squash=(1.0, 0.5 if row else 0.72, 1.05), detail=300, skin=rock_skin, up=(np.sin(a0) * x, np.cos(a0), -0.32))
                seed += 1
    for x, n in SIDES:
        for bone, pos, r_ in (('arm' + n, (1.5, 2.5, 1.0), 0.46), ('arm' + n, (1.68, 2.05, 1.08), 0.33), ('arm' + n, (1.42, 2.75, 0.66), 0.33), ('fore' + n, (1.74, 0.92, 1.14), 0.32), ('fore' + n, (1.62, 1.3, 0.92), 0.22), ('leg' + n, (1.4, 1.9, -1.1), 0.4), ('leg' + n, (1.36, 1.5, -0.84), 0.26)):
            c.rock(bone, (pos[0] * x, pos[1], pos[2]), r_, seed, greys, detail=200, skin=rock_skin)
            seed += 1
    c.rock('tail2', (0, 1.44, -3.2), 0.5, seed, greys, squash=(1.15, 0.9, 1), detail=320, skin=rock_skin)
    c.rock('head', (0, 2.52, 2.0), 0.36, seed + 1, greys, squash=(1.2, 0.7, 1), detail=220, skin=rock_skin)

    def skin(p, n, a):
        pl = smooth(0.25, 0.65, a['plate'] + 0.2 * fbm(p * 1.8, 3, 4))
        q = p + 0.08 * np.stack([noise(p * 4, i) for i in (31, 32, 33)], 1)
        _, gap, cid = cells(q * 2.7, 3)
        slab = smooth(0.03, 0.16, gap)
        _, g2, _ = cells(p * 9.5, 8)
        scale = smooth(0.0, 0.22, g2)
        crag = fbm(p * 7, 4, 7)
        fold = np.abs(noise(p * np.array([2.5, 8, 2.5]), 6))
        d = pl * (0.07 * slab + 0.04 * (cid - 0.5) * slab + 0.035 * crag) + (1 - pl) * (0.014 * scale + 0.022 * crag - 0.026 * (1 - smooth(0, 0.14, fold)))
        d *= 1 - 0.75 * a['carve']
        col = a['col'] * (1.0 + 0.7 * fbm(p * 2.2, 4, 9))[:, None] * (0.62 + 0.38 * mix(scale, slab, pl))[:, None]
        up = smooth(0.2, 0.75, n[:, 1] + 0.5 * fbm(p * 3, 3, 30)) * smooth(-0.2, 0.2, fbm(p * 1.3 + 3, 3, 31)) * smooth(0.6, 1.3, p[:, 1])
        col = mix(col, hexcol(0x46582a), up * 0.8)
        col = mix(col, hexcol(0x8a8474), pl * slab * smooth(0.05, 0.3, crag) * 0.35)
        heat = smooth(-0.1, 0.25, fbm(p * 0.9 + 7, 3, 12))
        glow = smooth(0.4, 0.9, pl) * (1 - smooth(0.02, 0.10, gap)) * heat * 0.65 * (1 - up)
        glow = np.maximum(glow, smooth(0.2, 0.7, a['glow'] * a['carve']) * 0.8)
        rough = np.clip(0.82 + 0.15 * crag + 0.08 * up, 0.4, 1)
        return d, col, rough, np.clip(glow, 0, 1)
    return c, skin


BUILDERS = {'cindermaw': cindermaw, 'stormveil': stormveil, 'duskreaver': duskreaver, 'cragback': cragback}

if __name__ == '__main__':
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'models')
    os.makedirs(root, exist_ok=True)
    for name in sys.argv[1:] or BUILDERS:
        t = time.time()
        c, skin = BUILDERS[name]()
        c.build(skin, os.path.abspath(os.path.join(root, name + '.glb')))
        print(f'{name}: {time.time() - t:.0f}s', flush=True)
