"""Procedural 3D models for every monster in the bestiary.

Builds low-poly meshes from primitives, exports Wavefront .obj + .mtl files,
and renders preview PNGs with a small software renderer (Pillow).

Run:  python3 models3d.py
Outputs: /workspace/dnd_game/models/*.obj, previews/*.png, previews/contact_sheet.png
"""

import math
import os

from PIL import Image, ImageDraw

OUT_MODELS = "/workspace/dnd_game/models"
OUT_PREVIEWS = "/workspace/dnd_game/previews"

# ---------------------------------------------------------------------------
# Mesh primitives
# ---------------------------------------------------------------------------

def box(sx, sy, sz):
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
         (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
    return v, f


def uv_sphere(r, seg=10, rings=7):
    v = []
    for i in range(rings + 1):
        phi = math.pi * i / rings
        for j in range(seg):
            theta = 2 * math.pi * j / seg
            v.append((r * math.sin(phi) * math.cos(theta),
                      r * math.cos(phi),
                      r * math.sin(phi) * math.sin(theta)))
    f = []
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j
            b = i * seg + (j + 1) % seg
            c = (i + 1) * seg + (j + 1) % seg
            d = (i + 1) * seg + j
            if i == 0:
                f.append((a, c, b))
            elif i == rings - 1:
                f.append((a, d, c))
            else:
                f.append((a, d, c, b))
    return v, f


def cone(r, h, seg=8, cap=True):
    v = [(0, h / 2, 0)] + [(r * math.cos(2 * math.pi * j / seg), -h / 2,
                           r * math.sin(2 * math.pi * j / seg)) for j in range(seg)]
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    if cap:
        base = len(v)
        v.append((0, -h / 2, 0))
        f += [(base, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    return v, f


def cylinder(r, h, seg=8):
    v = []
    for y in (h / 2, -h / 2):
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v.append((r * math.cos(a), y, r * math.sin(a)))
    f = []
    for j in range(seg):
        f.append((j, (j + 1) % seg, seg + (j + 1) % seg, seg + j))
    f.append(tuple(range(seg - 1, -1, -1)))
    f.append(tuple(range(seg, 2 * seg)))
    return v, f


def prism(poly, h):
    """Extrude a 2D polygon (list of (x,z)) vertically by h, centered at y=0."""
    n = len(poly)
    v = [(p[0], -h / 2, p[1]) for p in poly] + [(p[0], h / 2, p[1]) for p in poly]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    return v, f


# ---------------------------------------------------------------------------
# Transforms and assembly
# ---------------------------------------------------------------------------

def rot_verts(verts, rot, scale, trans):
    rx, ry, rz = rot
    out = []
    for x, y, z in verts:
        x, y, z = x * scale[0], y * scale[1], z * scale[2]
        if rx:
            y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
        if ry:
            x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
        if rz:
            x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
        out.append((x + trans[0], y + trans[1], z + trans[2]))
    return out


class Model:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []  # (indices, color)
        self.mats = {}

    def add(self, prim, color, scale=(1, 1, 1), rot=(0, 0, 0), trans=(0, 0, 0)):
        v, f = prim
        base = len(self.verts)
        self.verts += rot_verts(v, rot, scale, trans)
        key = tuple(color)
        self.mats.setdefault(key, f"mat_{len(self.mats)}")
        for face in f:
            self.faces.append(([base + i for i in face], key))

    def export_obj(self, path):
        mtl_name = self.name + ".mtl"
        with open(path, "w") as fh:
            fh.write(f"mtllib {mtl_name}\n")
            for v in self.verts:
                fh.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
            for key, mname in self.mats.items():
                fh.write(f"usemtl {mname}\n")
                for face, ckey in self.faces:
                    if ckey == key:
                        fh.write("f " + " ".join(str(i + 1) for i in face) + "\n")
        with open(path.replace(".obj", ".mtl"), "w") as fh:
            for key, mname in self.mats.items():
                r, g, b = key
                fh.write(f"newmtl {mname}\nKd {r/255:.3f} {g/255:.3f} {b/255:.3f}\n\n")


# ---------------------------------------------------------------------------
# Monster builders — shared humanoid/quadruped helpers
# ---------------------------------------------------------------------------

def humanoid(m, skin, cloth, pants, opts=None):
    opts = opts or {}
    m.add(box(0.55, 0.7, 0.32), cloth, trans=(0, 1.05, 0))                    # torso
    m.add(uv_sphere(0.26, 8, 6), skin, trans=(0, 1.62, 0))                    # head
    for sx in (-1, 1):
        m.add(box(0.16, 0.6, 0.16), pants, trans=(sx * 0.16, 0.62, 0))        # legs
        m.add(box(0.15, 0.6, 0.15), cloth, trans=(sx * 0.42, 1.02, 0))       # arms
    if opts.get("hood"):
        m.add(cone(0.3, 0.35, 8), cloth, trans=(0, 1.78, -0.05))
    if opts.get("cape"):
        m.add(box(0.6, 1.1, 0.06), opts["cape"], trans=(0, 1.05, -0.2))
    if opts.get("tusks"):
        for sx in (-1, 1):
            m.add(cone(0.04, 0.12, 5), (240, 240, 220), rot=(math.pi, 0, 0),
                  trans=(sx * 0.08, 1.5, 0.22))
    if opts.get("horns"):
        for sx in (-1, 1):
            m.add(cone(0.06, 0.3, 6), opts["horns"], rot=(0, 0, sx * 0.5),
                  trans=(sx * 0.2, 1.85, 0))


def quadruped(m, body_c, head_c, leg_c, body=(1.6, 0.7, 0.6), head_pos=(0.95, 0.55, 0)):
    bx, by, bz = body
    m.add(box(bx, by, bz), body_c, trans=(0, 0.95, 0))
    m.add(box(0.5, 0.45, 0.45), head_c, trans=(head_pos[0], head_pos[1] + 0.5, 0))
    m.add(box(0.28, 0.2, 0.2), head_c, trans=(head_pos[0] + 0.35, head_pos[1] + 0.43, 0))  # snout
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.add(box(0.18, 1.0, 0.18), leg_c, trans=(sx * (bx / 2 - 0.15), 0.5, sz * (bz / 2 - 0.08)))


# ---------------------------------------------------------------------------
# The bestiary in 3D
# ---------------------------------------------------------------------------

def build_goblin():
    m = Model("goblin")
    humanoid(m, (90, 160, 70), (70, 90, 50), (60, 60, 40))
    for sx in (-1, 1):  # big ears
        m.add(prism([(0, 0), (0.35, 0.08), (0.05, 0.22)], 0.04), (90, 160, 70),
              rot=(0, 0, sx * 0.15), trans=(sx * 0.3, 1.62, 0))
    m.add(box(0.06, 0.5, 0.1), (150, 150, 160), rot=(0, 0, 0.2), trans=(0.35, 0.75, 0.15))  # shiv
    return m


def build_kobold():
    m = Model("kobold")
    scale_c = (150, 110, 40)
    m.add(uv_sphere(0.32, 9, 7), scale_c, trans=(0, 0.42, 0))                # body
    m.add(uv_sphere(0.22, 8, 6), (175, 135, 55), trans=(0.28, 0.68, 0))      # head
    m.add(box(0.24, 0.14, 0.14), (175, 135, 55), trans=(0.5, 0.64, 0))        # snout
    for sx in (-1, 1):
        m.add(uv_sphere(0.05, 5, 4), (255, 230, 80), trans=(0.42, 0.74, sx * 0.1))  # eyes
        m.add(box(0.1, 0.3, 0.1), scale_c, trans=(sx * 0.14, 0.15, 0))       # legs
        m.add(prism([(0, 0), (0.34, 0.06), (0.04, 0.28)], 0.03), (120, 90, 30),
              rot=(sx * 0.5, 0, 0), trans=(-0.05, 0.55, sx * 0.28))          # wings
    m.add(cone(0.14, 0.8, 6), scale_c, rot=(0, 0, math.pi / 2), trans=(-0.55, 0.35, 0))  # tail
    m.add(cone(0.1, 0.25, 6), (200, 160, 70), rot=(0, 0, math.pi / 2), trans=(-0.95, 0.35, 0))  # tail tip
    return m


def build_skeleton():
    m = Model("skeleton")
    bone = (225, 225, 210)
    humanoid(m, bone, bone, bone)
    for i in range(4):  # ribs
        m.add(box(0.5 - i * 0.05, 0.05, 0.34 - i * 0.04), (200, 200, 185), trans=(0, 1.28 - i * 0.12, 0))
    m.add(uv_sphere(0.24, 8, 6), bone, trans=(0, 1.62, 0))
    for sx in (-1, 1):  # eye sockets
        m.add(uv_sphere(0.06, 6, 4), (20, 20, 20), trans=(sx * 0.11, 1.65, 0.22))
    m.add(box(0.08, 0.7, 0.12), (140, 120, 80), rot=(0, 0, 0.15), trans=(0.4, 0.8, 0.1))  # club
    return m


def build_giant_spider():
    m = Model("giant_spider")
    dark = (70, 55, 65)
    m.add(uv_sphere(0.55, 10, 7), dark, trans=(-0.35, 0.55, 0))               # abdomen
    m.add(uv_sphere(0.32, 8, 6), (95, 75, 85), trans=(0.35, 0.55, 0))         # cephalothorax
    for i in range(4):  # eyes
        m.add(uv_sphere(0.055, 5, 4), (220, 50, 50), trans=(0.66 + (i % 2) * 0.1, 0.63 + (i // 2) * 0.09, -0.1 + (i % 2) * 0.2))
    for side in (-1, 1):
        for i in range(4):
            z = -0.3 + i * 0.2
            m.add(cylinder(0.05, 0.6, 6), dark, rot=(0, 0, side * (0.9 - i * 0.15)),
                  trans=(0.15 + i * 0.12, 0.85, side * z))                     # upper leg
            m.add(cylinder(0.04, 0.7, 6), dark, rot=(math.pi / 2.2, 0, side * 0.4),
                  trans=(0.1 + i * 0.1, 0.25, side * (z + 0.25)))             # lower leg
    return m


def build_dire_wolf():
    m = Model("dire_wolf")
    gray = (110, 110, 120)
    quadruped(m, gray, (90, 90, 100), (80, 80, 90), body=(1.9, 0.85, 0.7))
    for sx in (-1, 1):
        m.add(prism([(0, 0), (0.1, 0.12), (-0.02, 0.14)], 0.05), gray, trans=(0.75, 0.95, sx * 0.12))  # ears
    m.add(cone(0.4, 0.5, 6), gray, rot=(0, 0, -math.pi / 2), trans=(-1.05, 0.85, 0))  # tail
    for sx in (-1, 1):  # fangs
        m.add(cone(0.03, 0.1, 5), (240, 240, 235), rot=(math.pi, 0, 0), trans=(1.44, 0.68, sx * 0.06))
    return m


def build_ghoul():
    m = Model("ghoul")
    skin = (120, 140, 110)
    humanoid(m, skin, (60, 55, 50), (50, 45, 40), opts={"hood": True})
    for sx in (-1, 1):  # long clawed arms
        m.add(box(0.13, 0.85, 0.13), skin, rot=(0, 0, sx * 0.35), trans=(sx * 0.48, 0.75, 0.1))
        for f in range(3):
            m.add(cone(0.025, 0.16, 4), (230, 230, 210), rot=(math.pi / 2, 0, 0),
                  trans=(sx * 0.56, 0.36, -0.05 + f * 0.05))
    return m


def build_orc():
    m = Model("orc")
    green = (70, 120, 60)
    humanoid(m, green, (50, 60, 40), (45, 40, 30), opts={"tusks": True})
    m.add(box(0.7, 0.5, 0.4), green, trans=(0, 1.42, 0))                    # shoulders
    m.add(box(0.09, 0.9, 0.14), (120, 100, 80), rot=(0, 0, -0.25), trans=(-0.45, 0.7, 0.1))  # axe haft
    m.add(prism([(-0.25, 0), (0.25, 0), (0, 0.3)], 0.06), (160, 160, 170),
              trans=(-0.62, 1.05, 0.1))                                       # axe head
    return m


def build_giant_rat():
    m = Model("giant_rat")
    fur = (120, 100, 85)
    quadruped(m, fur, (105, 88, 75), fur, body=(1.0, 0.45, 0.4), head_pos=(0.6, 0.3, 0))
    m.add(cylinder(0.03, 1.0, 5), (150, 110, 110), rot=(0, 0, math.pi / 2), trans=(-0.85, 0.25, 0))  # tail
    for sx in (-1, 1):
        m.add(uv_sphere(0.09, 6, 5), fur, trans=(0.55, 0.62, sx * 0.12))        # ears
    return m


def build_cultist():
    m = Model("cultist")
    robe = (50, 30, 60)
    m.add(cone(0.55, 1.7, 8), robe, trans=(0, 0.85, 0))                      # robe
    m.add(uv_sphere(0.22, 8, 6), (200, 170, 140), trans=(0, 1.68, 0))       # face
    m.add(cone(0.3, 0.4, 8), robe, trans=(0, 1.82, -0.04))                   # hood
    m.add(cylinder(0.03, 1.6, 6), (90, 70, 40), trans=(0.35, 0.9, 0))         # staff
    m.add(uv_sphere(0.09, 6, 5), (150, 60, 200), trans=(0.35, 1.75, 0))      # dark orb
    return m


def build_dragon():
    m = Model("ancient_red_dragon")
    red = (170, 40, 30)
    dark_red = (120, 25, 20)
    quadruped(m, red, dark_red, (150, 50, 40), body=(2.6, 1.3, 1.1), head_pos=(1.6, 0.9, 0))
    m.add(cylinder(0.28, 1.1, 8), red, rot=(math.pi / 2.4, 0, 0), trans=(1.45, 1.5, 0))   # neck
    m.add(box(0.6, 0.5, 0.5), dark_red, trans=(1.85, 2.0, 0))                            # head
    m.add(box(0.3, 0.18, 0.2), dark_red, trans=(2.2, 1.92, 0))                           # snout
    for sx in (-1, 1):  # horns
        m.add(cone(0.07, 0.5, 6), (230, 220, 190), rot=(0, 0, sx * -0.4), trans=(1.8, 2.3, sx * 0.15))
    for sx in (-1, 1):  # wings, swept up and back
        wing = [(-0.3, 0, 0), (1.4, 0, sx * 2.2), (0.2, 0, sx * 2.0)]
        m.add(prism([(p[0], p[2]) for p in wing], 0.06), (140, 30, 25),
              rot=(-sx * 0.5, 0, 0), trans=(0.1, 1.55, sx * 0.4))
    m.add(cone(0.55, 1.8, 8), dark_red, rot=(0, 0, math.pi / 2), trans=(-1.9, 1.0, 0))   # tail
    m.add(cone(0.25, 0.4, 8), (230, 220, 190), rot=(0, 0, math.pi / 2), trans=(-2.75, 1.0, 0))  # tail tip
    for sx in (-1, 1):  # back spikes
        for i in range(3):
            m.add(cone(0.08, 0.35, 5), (230, 220, 190), trans=(-0.4 + i * 0.5, 1.55, sx * 0.2))
    return m


def build_lich():
    m = Model("lich")
    bone = (215, 210, 190)
    robe = (40, 35, 55)
    m.add(cone(0.6, 1.8, 8), robe, trans=(0, 0.9, 0))
    m.add(uv_sphere(0.24, 8, 6), bone, trans=(0, 1.85, 0))                    # skull
    for sx in (-1, 1):
        m.add(uv_sphere(0.06, 6, 4), (80, 255, 120), trans=(sx * 0.1, 1.89, 0.22))  # glowing eyes
    m.add(cylinder(0.035, 1.9, 6), (100, 80, 50), trans=(0.4, 1.0, 0))
    m.add(uv_sphere(0.11, 8, 6), (120, 255, 160), trans=(0.4, 2.0, 0))       # phylactery orb
    return m


def build_beholder():
    m = Model("beholder")
    flesh = (150, 120, 160)
    m.add(uv_sphere(0.85, 12, 9), flesh, trans=(0, 1.4, 0))                  # body
    m.add(cone(0.3, 0.35, 8), (60, 40, 70), rot=(math.pi / 2, 0, 0), trans=(0.85, 1.3, 0))  # maw
    for sx in (-1, 1):
        m.add(uv_sphere(0.07, 6, 5), (240, 240, 230), trans=(0.98, 1.3, sx * 0.08))  # teeth
    import random
    random.seed(7)
    for i in range(10):  # eyestalks
        ang = 2 * math.pi * i / 10
        tilt = 0.5 + random.random() * 0.5
        ex, ez = math.cos(ang) * 0.8, math.sin(ang) * 0.8
        m.add(cylinder(0.05, 0.7, 6), flesh, rot=(math.sin(ang) * tilt, 0, -math.cos(ang) * tilt),
              trans=(ex * 0.7, 1.4 + 0.45, ez * 0.7))
        m.add(uv_sphere(0.13, 7, 5), (240, 240, 240), trans=(ex, 1.4 + 0.85, ez))     # eye white
        m.add(uv_sphere(0.06, 6, 4), (30, 30, 200), trans=(ex * 1.12, 1.4 + 0.85, ez * 1.12))  # iris
    return m


def build_vampire():
    m = Model("vampire_lord")
    pale = (225, 215, 210)
    suit = (35, 30, 45)
    humanoid(m, pale, suit, suit, opts={"cape": (20, 15, 30)})
    m.add(box(0.6, 0.25, 0.05), (200, 200, 210), trans=(0, 1.45, 0.19))       # collar
    for sx in (-1, 1):  # fangs
        m.add(cone(0.03, 0.1, 5), (245, 245, 240), rot=(math.pi, 0, 0), trans=(sx * 0.06, 1.5, 0.24))
    for sx in (-1, 1):  # eyes
        m.add(uv_sphere(0.05, 6, 4), (200, 30, 30), trans=(sx * 0.1, 1.65, 0.24))
    return m


def build_balor():
    m = Model("balor")
    skin = (150, 40, 30)
    humanoid(m, skin, skin, skin, opts={"horns": (240, 230, 200)})
    m.add(box(0.8, 0.5, 0.45), (110, 25, 20), trans=(0, 1.45, 0))            # shoulders
    m.add(uv_sphere(0.14, 8, 6), (255, 240, 200), trans=(0, 1.68, 0.22))     # the evil eye
    m.add(uv_sphere(0.06, 6, 4), (255, 80, 20), trans=(0, 1.68, 0.3))
    m.add(box(0.1, 1.1, 0.16), (90, 90, 95), rot=(0, 0, 0.3), trans=(-0.5, 0.8, 0.1))   # sword
    seg = 6  # flame whip: curved segments
    x, y = 0.55, 1.6
    for i in range(seg):
        m.add(uv_sphere(0.09 - i * 0.008, 6, 5), (255, 160 + i * 10, 30),
              trans=(x + i * 0.12, y + math.sin(i * 0.9) * 0.25, 0))
    return m


def build_hydra():
    m = Model("hydra")
    green = (60, 120, 60)
    dark = (40, 90, 45)
    pts = [(0, 0.6, 0), (-0.5, 0.5, 0.3), (-1.0, 0.45, -0.2), (-1.5, 0.5, 0.25), (-2.0, 0.6, -0.1)]
    for i, (x, y, z) in enumerate(pts):  # serpentine body
        m.add(uv_sphere(0.55 - i * 0.05, 9, 7), green if i % 2 == 0 else dark, trans=(x, y, z))
    heads = 5
    for i in range(heads):
        ang = -1.25 + i * 0.62
        hx, hz = -2.4 + math.cos(ang) * 1.1, -0.1 + math.sin(ang) * 1.4
        hy = 1.7 + (0.3 if i % 2 else 0)
        m.add(cylinder(0.18, 1.1, 7), green, trans=(hx, hy - 0.45, hz))       # neck
        m.add(uv_sphere(0.34, 9, 7), dark, trans=(hx, hy, hz))                # head
        m.add(box(0.4, 0.18, 0.2), dark, trans=(hx, hy - 0.04, hz + 0.34))    # snout
        for sx in (-1, 1):
            m.add(uv_sphere(0.085, 5, 4), (255, 230, 60), trans=(hx + sx * 0.15, hy + 0.13, hz + 0.33))  # eyes
            m.add(cone(0.035, 0.14, 4), (240, 240, 230), rot=(math.pi, 0, 0),
                  trans=(hx + sx * 0.1, hy - 0.12, hz + 0.44))               # fangs
    return m


BUILDERS = {
    "goblin": build_goblin, "kobold": build_kobold, "skeleton": build_skeleton,
    "giant_spider": build_giant_spider, "dire_wolf": build_dire_wolf, "ghoul": build_ghoul,
    "orc": build_orc, "giant_rat": build_giant_rat, "cultist": build_cultist,
    "ancient_red_dragon": build_dragon, "lich": build_lich, "beholder": build_beholder,
    "vampire_lord": build_vampire, "balor": build_balor, "hydra": build_hydra,
}

# ---------------------------------------------------------------------------
# Software renderer
# ---------------------------------------------------------------------------

def normalize(v):
    n = math.sqrt(sum(c * c for c in v))
    if n < 1e-9:
        return (0.0, 1.0, 0.0)
    return tuple(c / n for c in v)


def render(model, path, size=520, bg_top=(18, 14, 28), bg_bottom=(40, 30, 55)):
    img = Image.new("RGB", (size, size))
    dr = ImageDraw.Draw(img)
    for y in range(size):  # vertical gradient background
        t = y / size
        dr.line([(0, y), (size, y)], fill=tuple(int(bg_top[i] + (bg_bottom[i] - bg_top[i]) * t) for i in range(3)))

    yaw = 0.55  # 3/4 view so wings, heads and tails read clearly
    cy_ = math.cos(yaw); sy_ = math.sin(yaw)
    verts = [(v[0] * cy_ + v[2] * sy_, v[1], -v[0] * sy_ + v[2] * cy_) for v in model.verts]
    xs = [v[0] for v in verts]; ys = [v[1] for v in verts]; zs = [v[2] for v in verts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    cz = (min(zs) + max(zs)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs), 0.1)
    cam_dist = span * 2.6
    fov = size / (2 * math.tan(math.radians(22)))
    light = normalize((-0.5, -0.8, -0.6))

    def project(v):
        x, y, z = v[0] - cx, v[1] - cy, v[2] - cz + cam_dist
        s = fov / z
        return (size / 2 + x * s, size / 2 - y * s, z)

    pverts = [project(v) for v in verts]

    # ground shadow
    shadow_r = span * 0.55
    dr.ellipse([size / 2 - shadow_r * fov / cam_dist, size * 0.82 - 12,
                size / 2 + shadow_r * fov / cam_dist, size * 0.82 + 12],
               fill=(10, 8, 16))

    faces = []
    for idx, color in model.faces:
        pts = [pverts[i] for i in idx]
        depth = sum(p[2] for p in pts) / len(pts)
        p0, p1, p2 = (verts[idx[0]][0] - cx, verts[idx[0]][1] - cy, verts[idx[0]][2] - cz), \
                     (verts[idx[1]][0] - cx, verts[idx[1]][1] - cy, verts[idx[1]][2] - cz), \
                     (verts[idx[2]][0] - cx, verts[idx[2]][1] - cy, verts[idx[2]][2] - cz)
        u = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        w = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        n = normalize(n)
        view = normalize((-p0[0], -p0[1], cam_dist - p0[2]))
        if sum(n[i] * view[i] for i in range(3)) < 0:
            n = tuple(-c for c in n)
        shade = 0.45 + 0.55 * max(0.0, sum(n[i] * light[i] for i in range(3)))
        faces.append((depth, [(p[0], p[1]) for p in pts],
                      tuple(min(255, int(c * shade)) for c in color)))
    faces.sort(key=lambda t: -t[0])
    for _, pts, color in faces:
        dr.polygon(pts, fill=color, outline=tuple(max(0, c - 40) for c in color))
    dr.text((10, 10), model.name.replace("_", " ").title(), fill=(230, 220, 240))
    img.save(path)


def contact_sheet(models, path, cols=4, cell=300):
    rows = (len(models) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), (12, 10, 20))
    for i, m in enumerate(models):
        tmp = f"/tmp/_sheet_{i}.png"
        render(m, tmp, size=cell)
        sheet.paste(Image.open(tmp), ((i % cols) * cell, (i // cols) * cell))
    sheet.save(path)


def main():
    os.makedirs(OUT_MODELS, exist_ok=True)
    os.makedirs(OUT_PREVIEWS, exist_ok=True)
    models = []
    for mid, builder in BUILDERS.items():
        m = builder()
        m.export_obj(os.path.join(OUT_MODELS, mid + ".obj"))
        render(m, os.path.join(OUT_PREVIEWS, mid + ".png"))
        models.append(m)
        print(f"built {mid}: {len(m.verts)} verts, {len(m.faces)} faces")
    contact_sheet(models, os.path.join(OUT_PREVIEWS, "contact_sheet.png"))
    print("contact sheet:", os.path.join(OUT_PREVIEWS, "contact_sheet.png"))


if __name__ == "__main__":
    main()
