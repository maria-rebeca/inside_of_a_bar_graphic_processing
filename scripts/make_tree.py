# =====================================================================
#  make_tree.py - Bradul de Craciun din sala mare (dreapta tejghelei)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_tree.py
#
#  Ce face:
#   - un brad mare (~3.2 m) din 7 "etaje" de crengi; fiecare creanga e un smoc
#     alungit, generat vertex cu vertex, care iese din trunchi si se lasa in jos
#   - globuri (rosu inchis, auriu, argintiu), agatate in varful crengilor
#   - beteala aurie, in spirala, cu "franjuri"
#   - beculete colorate in spirala, in DOUA seturi care clipesc alternativ (din cod)
#   - steaua din varf si suportul de fonta
#
#  Export in proiect/objects/tree/:
#    tree.obj        - bradul, globurile, beteala, steaua, suportul (static)
#    tree_lights_a.obj, tree_lights_b.obj - cele doua seturi de beculete (EMISIVE,
#                      main.cpp le aprinde/stinge alternativ)
# =====================================================================
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

random.seed(25)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "tree")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------- materiale
m_needles = solid("tree_needles", OUT, (0.02, 0.09, 0.04), (0.05, 0.20, 0.09), base=64, grime=0.25)
m_needles2 = solid("tree_needles2", OUT, (0.03, 0.13, 0.06), (0.08, 0.27, 0.12), base=64, grime=0.2)
m_bark = solid("tree_bark", OUT, (0.14, 0.08, 0.04), (0.24, 0.15, 0.08), base=20)
m_iron = solid("stand_iron", OUT, (0.04, 0.04, 0.04), (0.11, 0.10, 0.10), base=16, grime=0.3)
m_red = solid("ball_red", OUT, (0.35, 0.02, 0.03), (0.55, 0.05, 0.06), base=8)
m_gold = solid("ball_gold", OUT, (0.55, 0.40, 0.10), (0.85, 0.68, 0.25), base=8)
m_silver = solid("ball_silver", OUT, (0.50, 0.52, 0.55), (0.80, 0.82, 0.85), base=8)
m_tinsel = solid("tinsel_gold", OUT, (0.45, 0.32, 0.06), (0.95, 0.80, 0.35), base=64)
m_wire = solid("light_wire", OUT, (0.02, 0.05, 0.02), (0.05, 0.09, 0.05), base=8)
BULB_COLORS = [(0.95, 0.15, 0.10), (0.98, 0.75, 0.20), (0.15, 0.75, 0.25), (0.20, 0.40, 0.95)]
m_bulbs = [solid("bulb_%d" % i, OUT, c, tuple(min(1, v * 1.15) for v in c), base=4)
           for i, c in enumerate(BULB_COLORS)]

G = {}
def g(name, mat, keep_uv=False):
    if name not in G:
        G[name] = Group(name, mat, keep_uv)
    return G[name]

def _mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def export(groups, name):
    objs = [grp.join() for grp in groups]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

# --------------------------------------------------------------- dimensiuni
TX, TY = 11.30, 9.95          # unde sta bradul (Blender); peretele din spate e la y = 10.93
Z_START = 0.45                # unde incep crengile (sub ele: trunchiul si suportul)
TIERS, STEP, TIER_H = 7, 0.33, 0.75
R0 = 0.80                     # raza etajului de jos

def tier_radius(i):
    return R0 * (1 - i / 7.6)

TOP = 2.95                   # unde se termina crengile

# Crengile si beteala sunt mii de piese mici. Daca am face fiecare piesa cu operatorii
# Blender (ca in Group), scriptul ar dura zeci de minute. Asa ca le adunam pe toate
# intr-o lista mare de vertecsi si fete (cate una pe material) si facem UN singur mesh.
BUF = {}
def buf(name):
    return BUF.setdefault(name, ([], []))

def add_piece(name, verts, faces):
    vs, fs = buf(name)
    off = len(vs)
    vs.extend(tuple(v) for v in verts)
    fs.extend(tuple(i + off for i in f) for f in faces)

def tube(name, a, b, r, n=4):
    """Cilindru subtire de la a la b (fara capace), adaugat in buffer."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s1 = d.orthogonal().normalized()
    s2 = d.cross(s1)
    verts = []
    for p in (a, b):
        for i in range(n):
            ph = 2 * math.pi * i / n
            verts.append(p + (s1 * math.cos(ph) + s2 * math.sin(ph)) * r)
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    add_piece(name, verts, faces)

def branch(name, base, a, L, w, h, droop):
    """O creanga: un 'smoc' alungit (sectiune eliptica, lata pe orizontala, subtire pe
    verticala), care pleaca din trunchi spre exterior si se lasa in jos spre varf.
    Generata inel cu inel; fetele ies spre exterior (vezi documentatia)."""
    d = Vector((math.cos(a), math.sin(a), -0.22)).normalized()
    sdir = Vector((-math.sin(a), math.cos(a), 0))
    u = d.cross(sdir).normalized()
    rings, n = 6, 8
    verts, faces = [], []
    for k in range(rings):
        t = k / rings
        c = base + d * (L * t) + Vector((0, 0, -droop * t * t))
        wid = w * (1 - t) * (0.55 + 0.9 * t)
        for i in range(n):
            ph = 2 * math.pi * i / n
            jit = 1 + random.uniform(-0.12, 0.12)
            verts.append(c + sdir * (math.cos(ph) * wid * jit) + u * (math.sin(ph) * h * (1 - 0.6 * t)))
    for k in range(rings - 1):
        for i in range(n):
            faces.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    tip = base + d * L + Vector((0, 0, -droop))
    verts.append(tip)
    last = (rings - 1) * n
    for i in range(n):
        faces.append((last + i, last + (i + 1) % n, len(verts) - 1))
    add_piece(name, verts, faces)
    return tip

def envelope(z):
    """Raza aproximativa a bradului la inaltimea z (un con de la R0 jos la 0 sus)."""
    return max(0.0, R0 * (TOP - z) / (TOP - Z_START))

# ------------------------------------------------------------- bradul
tips = []                                    # varfurile crengilor (aici agatam globurile)
needles = ["needles", "needles2"]
for i in range(TIERS):
    zb, R = Z_START + i * STEP, tier_radius(i)
    for sub, (dz, lf) in enumerate(((0.04, 1.0), (0.19, 0.78))):    # 2 randuri de crengi pe etaj
        count = int(10 + 16 * R / R0)
        ph = random.uniform(0, 6.28)
        for k in range(count):
            a = ph + 2 * math.pi * k / count + random.uniform(-0.12, 0.12)
            L = R * lf * random.uniform(0.92, 1.08)
            base = Vector((TX, TY, zb + dz + 0.22 * L))
            w, h, dr = 0.05 + 0.10 * R / R0, 0.03 + 0.02 * R / R0, 0.06 + 0.06 * R / R0
            tip = branch(needles[(k + sub) % 2], base, a, L, w=w, h=h, droop=dr)
            # doua ramificatii laterale, de la jumatatea crengii (bradul pare mai stufos)
            d = Vector((math.cos(a), math.sin(a), -0.22)).normalized()
            mid = base + d * (0.45 * L) + Vector((0, 0, -dr * 0.2))
            for side in (-1, 1):
                branch(needles[(k + sub + 1) % 2], mid, a + side * random.uniform(0.45, 0.65),
                       0.48 * L, w=0.6 * w, h=0.7 * h, droop=0.5 * dr)
            if sub == 0:
                tips.append(tip)
for name, mat in (("needles", m_needles), ("needles2", m_needles2)):
    vs, fs = BUF[name]
    g(name, mat)._finish(_mesh(name, vs, fs))
# miezul (umple golurile dintre crengi, sa nu se vada prin brad) si varful
g("needles", m_needles).cone(0.42, 0.02, TOP - Z_START, (TX, TY, (TOP + Z_START) / 2), verts=16)
g("needles2", m_needles2).cone(0.05, 0.005, 0.30, (TX, TY, TOP + 0.10), verts=8)
g("bark", m_bark).cyl(0.06, 0.40, (TX, TY, 0.30))                       # trunchiul

# suportul de fonta: bol + 3 picioare
ir = g("iron", m_iron)
ir.cyl(0.20, 0.16, (TX, TY, 0.16), verts=24)
ir.torus(0.20, 0.018, (TX, TY, 0.24))
for k in range(3):
    a = math.radians(90 + 120 * k)
    ir.segment((TX + 0.15 * math.cos(a), TY + 0.15 * math.sin(a), 0.12),
               (TX + 0.36 * math.cos(a), TY + 0.36 * math.sin(a), 0.015), 0.022)
    ir.sphere(0.03, (TX + 0.36 * math.cos(a), TY + 0.36 * math.sin(a), 0.02), scale=(1, 1, 0.6))

# ------------------------------------------------------------- globurile (in varful crengilor)
balls = [m_red, m_gold, m_silver]
random.shuffle(tips)
for k, top in enumerate(tips[: int(len(tips) * 0.45)]):
    zf = (top.z - Z_START) / (TOP - Z_START)                     # mai mici spre varf
    rb = 0.050 - 0.022 * zf
    c = top + Vector((0, 0, -0.035 - rb))
    mat = balls[k % 3]
    g(mat.name, mat).sphere(rb, c)
    g("gold_caps", m_gold).cyl(rb * 0.3, 0.014, c + Vector((0, 0, rb + 0.005)), verts=10)
    g("wire", m_wire).segment(c + Vector((0, 0, rb + 0.01)), top + Vector((0, 0, 0.005)), 0.0015, verts=4)

# ------------------------------------------------------------- beteala (spirala aurie)
TURNS, N = 5.0, 260
prev = None
for k in range(N + 1):
    t = k / N
    z = Z_START + 0.10 + t * (TOP - Z_START - 0.45)
    a = t * 2 * math.pi * TURNS + 1.0
    r = envelope(z) * 0.95 + 0.03
    z_s = z - 0.06 * abs(math.sin(a * 4))                    # se lasa intre crengi
    p = Vector((TX + r * math.cos(a), TY + r * math.sin(a), z_s))
    if prev is not None:
        tube("tinsel", prev, p, 0.007, n=6)
        for _ in range(6):                                    # franjurile (firele betelei)
            d = Vector([random.uniform(-1, 1) for _ in range(3)]).normalized() * random.uniform(0.02, 0.04)
            tube("tinsel", p, p + d, 0.0022, n=3)
    prev = p
vs, fs = BUF["tinsel"]
g("tinsel", m_tinsel)._finish(_mesh("tinsel", vs, fs))

# ------------------------------------------------------------- beculetele (2 seturi)
TURNS_L, NB = 8.0, 150
for k in range(NB):
    t = (k + 0.5) / NB
    z = Z_START + 0.05 + t * (TOP - Z_START - 0.30)
    a = t * 2 * math.pi * TURNS_L
    r = envelope(z) * 0.88 + 0.01
    p = Vector((TX + r * math.cos(a), TY + r * math.sin(a), z))
    col = k % 4                                               # rosu, galben, verde, albastru
    bset = "a" if col in (0, 1) else "b"                      # rosu+galben / verde+albastru
    g("bulbs_%s_%d" % (bset, col), m_bulbs[col]).sphere(0.018, p, scale=(1, 1, 1.3))
    g("wire", m_wire).cyl(0.008, 0.015, p - Vector((0, 0, 0.025)), verts=6)

# ------------------------------------------------------------- steaua din varf (spre sala, -Y)
pts = []
for k in range(10):
    a = math.pi / 2 + k * math.pi / 5
    r = 0.15 if k % 2 == 0 else 0.065
    pts.append((r * math.cos(a), r * math.sin(a)))
SZ = TOP + 0.38
verts = [(TX, TY - 0.02, SZ), (TX, TY + 0.02, SZ)]
for x, z in pts:
    verts.append((TX + x, TY, SZ + z))
faces = []
for k in range(10):
    a, b = 2 + k, 2 + (k + 1) % 10
    faces.append((0, a, b))           # fata (spre -Y)
    faces.append((1, b, a))           # spatele
g("gold_caps", m_gold)._finish(_mesh("star", verts, faces), smooth=False)
g("gold_caps", m_gold).cyl(0.02, 0.14, (TX, TY, TOP + 0.20))

# ------------------------------------------------------------- export
static = ["needles", "needles2", "bark", "iron", m_red.name, m_gold.name, m_silver.name, "gold_caps", "wire", "tinsel"]
export([G[k] for k in static], "tree")
export([G[k] for k in G if k.startswith("bulbs_a")], "tree_lights_a")
export([G[k] for k in G if k.startswith("bulbs_b")], "tree_lights_b")

for fn in ("tree", "tree_lights_a", "tree_lights_b"):
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, fn + ".obj"), forward_axis="NEGATIVE_Z", up_axis="Y")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "tree.blend"))
print("TREE_GL = (%.3f, %.3f, %.3f)  top z = %.2f" % (TX, 1.6, -TY, TOP))
print("DONE")
