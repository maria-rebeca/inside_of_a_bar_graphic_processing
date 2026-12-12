# =====================================================================
#  make_pool_room.py - Sala de biliard (camera din dreapta, prin arcada)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_pool_room.py
#
#  Camera (din bar.blend): x 16 .. 24, y 6 .. 16; arcada spre sala mare pe peretele
#  din stanga (x = 16, y 7 .. 10), usa spre lounge pe peretele din fata (y = 6, x 19.5 .. 20.5).
#
#  Ce face:
#   - 2 mese de biliard (postav verde, mante, buzunare, 6 picioare strunjite), cu cate
#     o lampa cu 3 abajururi deasupra; pe masa B un joc inceput (bile imprastiate, tac)
#   - bilele mesei A sunt exportate SEPARAT (ball_0 .. ball_15), ca sa le miste fizica
#     din main.cpp; texturile lor (culoare, dunga, numar) sunt desenate de script
#   - suport de tacuri pe perete, cu tacuri; triunghiul si creta
#   - darts mare pe peretele din dreapta, vechi si tocit, pe o placa de placaj plina de
#     gauri, cu sageti infipte; linia de aruncare pe jos
#   - 3 mese inalte, rotunde, pe un singur picior
#   - automatul Pac-Man (ecran si firma luminoase, maneta, butoane)
#   - o planta cataratoare mare in colt, care urca pe pereti pana la tavan
#
#  Export in proiect/objects/pool/:
#    pool_room.obj  - tot ce e static
#    pool_glow.obj  - ce lumineaza singur (abajururile, ecranul, firma automatului)
#    ball_0..15.obj - bilele mesei A, cu centrul in origine
#    cue.obj        - tacul care loveste (varful in origine, tacul pe +X)
#    dart.obj       - sageata aruncata (varful in origine, zboara spre +X)
# =====================================================================
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.append(os.path.dirname(__file__))
import pg_tools
from pg_tools import *

random.seed(31)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "pool")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")
F_BOLD, F_IMPACT = font("arialbd.ttf"), font("impact.ttf")

# =====================================================================
# 1. TEXTURI DESENATE
# =====================================================================
BALL_COLORS = {1: (0.95, 0.75, 0.05), 2: (0.05, 0.15, 0.60), 3: (0.75, 0.05, 0.05),
               4: (0.30, 0.08, 0.45), 5: (0.95, 0.40, 0.05), 6: (0.05, 0.40, 0.15),
               7: (0.45, 0.08, 0.05), 8: (0.02, 0.02, 0.02)}
IVORY = (0.92, 0.90, 0.82)
m_ball = {}
for n in range(16):
    # textura "echirectangulara": latimea = in jurul bilei, inaltimea = de la pol la pol
    if n == 0:
        c = Card(0.5, IVORY)
    elif n <= 8:
        c = Card(0.5, BALL_COLORS[n])
    else:
        c = Card(0.5, IVORY)
        c.rect((0, 0), (1.3, 0.17), BALL_COLORS[n - 8])          # dunga de la ecuator
    if n:
        for x in (-0.25, 0.25):                                  # numarul, pe ambele parti
            c.disc((x, 0), 0.045, IVORY)
            c.text(str(n), (x, -0.002), 0.055 if n < 10 else 0.045, (0.02, 0.02, 0.02), F_BOLD)
    m_ball[n] = c.render(P("ball_%d" % n), 256, grime=0.05, scratches=False)

# --- ecranul automatului: labirint, puncte, personajul galben si doua fantome
c = Card(1.14, (0.0, 0.0, 0.02))
BLUE = (0.10, 0.15, 0.85)
H = 1.14 / 2
for x in (-0.45, 0.45):
    c.line((x, -H + 0.08), (x, H - 0.12), 0.015, BLUE)
for y in (-H + 0.08, H - 0.12):
    c.line((-0.45, y), (0.45, y), 0.015, BLUE)
for (x0, y0, x1, y1) in [(-0.30, 0.30, -0.10, 0.30), (0.10, 0.30, 0.30, 0.30), (-0.30, 0.10, -0.30, -0.10),
                         (0.30, 0.10, 0.30, -0.10), (-0.12, 0.08, 0.12, 0.08), (-0.12, -0.08, 0.12, -0.08),
                         (-0.12, -0.08, -0.12, 0.08), (0.12, -0.08, 0.12, 0.08), (-0.30, -0.30, -0.05, -0.30),
                         (0.05, -0.30, 0.30, -0.30), (0.0, -0.30, 0.0, -0.18), (-0.20, 0.42, 0.20, 0.42)]:
    c.line((x0, y0), (x1, y1), 0.012, BLUE)
for gx in np.arange(-0.38, 0.39, 0.076):
    for gy in (-0.40, -0.20, 0.0, 0.20, 0.36):
        if abs(gx) > 0.15 or abs(gy) > 0.12:
            c.disc((gx, gy), 0.008, (0.95, 0.80, 0.70))
c.disc((-0.20, -0.20), 0.04, (0.98, 0.90, 0.05))                 # personajul, cu gura deschisa
c.poly([(-0.20, -0.20), (-0.14, -0.17), (-0.14, -0.23)], (0.0, 0.0, 0.02))
for gx, col in ((0.18, (0.95, 0.10, 0.10)), (0.26, (0.98, 0.65, 0.80))):
    c.disc((gx, 0.20), 0.035, col)
    c.rect((gx, 0.18), (0.07, 0.04), col)
    for ex in (-0.012, 0.012):
        c.disc((gx + ex, 0.205), 0.009, (1, 1, 1))
c.text("1UP   2450", (-0.18, H - 0.06), 0.045, (0.95, 0.95, 0.95), F_BOLD)
c.text("HIGH SCORE  10000", (0.15, H - 0.06), 0.040, (0.95, 0.95, 0.95), F_BOLD)
m_screen = c.render(P("arcade_screen"), 256, grime=0.05, scratches=False)

c = Card(0.36, (0.02, 0.02, 0.02))                               # firma de sus
c.text("PAC-MAN", (0.0, -0.01), 0.22, (0.98, 0.82, 0.05), F_IMPACT)
c.disc((-0.40, 0.0), 0.06, (0.98, 0.82, 0.05))
c.poly([(-0.40, 0.0), (-0.33, 0.04), (-0.33, -0.04)], (0.02, 0.02, 0.02))
m_marquee = c.render(P("arcade_marquee"), 512, grime=0.08, scratches=False)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# --- tinta de darts: calculata pixel cu pixel, in coordonate polare
def dartboard_texture(size=512):
    y, x = np.mgrid[0:size, 0:size]
    u = (x + 0.5) / size * 2 - 1
    v = 1 - (y + 0.5) / size * 2                         # randul 0 al imaginii = sus
    r = np.sqrt(u * u + v * v)
    th = (np.degrees(np.arctan2(v, u)) + 360 + 9) % 360
    seg = (th // 18).astype(int) % 2
    # proportiile unei tinte reale (mm / 170), cu un inel negru subtire pe margine
    k = 0.88
    B, OB, T0, T1, D0, D1 = [k * v / 170 for v in (6.35, 15.9, 99, 107, 162, 170)]
    black, cream = np.array([0.04, 0.04, 0.04]), np.array([0.85, 0.80, 0.62])
    red, green = np.array([0.65, 0.06, 0.05]), np.array([0.05, 0.40, 0.15])
    rgb = np.where(seg[..., None] == 0, black, cream)
    ring = ((r > T0) & (r < T1)) | ((r > D0) & (r < D1))
    rgb = np.where((ring & (seg == 0))[..., None], red, rgb)
    rgb = np.where((ring & (seg == 1))[..., None], green, rgb)
    rgb = np.where((r < OB)[..., None], green, rgb)
    rgb = np.where((r < B)[..., None], red, rgb)
    rgb = np.where((r >= D1)[..., None], black, rgb)
    # sarma: cercurile si razele dintre sectoare
    wire = np.zeros_like(r, dtype=bool)
    for rr in (B, OB, T0, T1, D0, D1):
        wire |= np.abs(r - rr) < 0.004
    edge = np.abs(((th % 18) + 9) % 18 - 9) * np.pi / 180 * r < 0.004
    wire |= edge & (r > OB) & (r < D1)
    rgb = np.where(wire[..., None], np.array([0.65, 0.65, 0.62]), rgb)
    # sisalul: putin zgomot si urme de sageti
    rgb = rgb * (0.85 + 0.15 * noise(size, base=40))[..., None]
    # tinta veche: culori spalacite, pete, mii de gauri (mai multe in zonele "bune": 20, 19, centru)
    rgb = rgb * 0.75 + 0.25 * rgb.mean(axis=2, keepdims=True)
    rgb = dirt(rgb, 0.45, scale=6)
    busy = np.exp(-((r - 0.5) ** 2) / 0.08) + 1.5 * np.exp(-(r ** 2) / 0.01)
    holes = rng.random((size, size)) > 0.993 - 0.006 * busy
    rgb = np.where(holes[..., None], rgb * 0.35, rgb)
    return rgb

m_board = material("dartboard", save_png(dartboard_texture(), P("dartboard")))

def backboard_texture(size=256):
    """Placa de placaj din spatele tintei: lemn patat, plin de gauri de la sagetile ratate."""
    y, x = np.mgrid[0:size, 0:size]
    u, v = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    r = np.sqrt(u * u + v * v)
    grain = 0.5 + 0.5 * np.sin(v * 60 + 6 * noise(size, base=6))
    rgb = mix((0.30, 0.22, 0.13), (0.42, 0.32, 0.20), grain * 0.6 + 0.4 * noise(size, base=20))
    rgb = dirt(rgb, 0.6, scale=4)
    ring = np.exp(-((r - 0.78) ** 2) / 0.02)                # ratarile cad chiar langa tinta
    holes = rng.random((size, size)) > 0.995 - 0.03 * ring
    rgb = np.where(holes[..., None], rgb * 0.25, rgb)
    rgb = rgb * (1 - 0.35 * ring)[..., None]                 # lemnul e mai tocit si mai inchis acolo
    return rgb

m_backboard = material("dart_backboard", save_png(backboard_texture(), P("dart_backboard")))

# =====================================================================
# 2. MATERIALE
# =====================================================================
m_cloth = solid("pool_cloth", OUT, (0.02, 0.20, 0.10), (0.04, 0.28, 0.14), base=40, grime=0.2)
m_mahog = solid("mahogany", OUT, (0.14, 0.05, 0.02), (0.24, 0.09, 0.04), base=14, grime=0.15)
m_pocket = solid("pocket_leather", OUT, (0.01, 0.01, 0.01), (0.05, 0.04, 0.03), base=20)
m_pearl = solid("pearl", OUT, (0.75, 0.72, 0.62), (0.90, 0.88, 0.80), base=8)
m_brass = solid("pool_brass", OUT, (0.40, 0.30, 0.10), (0.65, 0.52, 0.22), base=16, grime=0.2)
m_shade = solid("shade_green", OUT, (0.02, 0.16, 0.06), (0.05, 0.25, 0.10), base=10)
m_lampglow = solid("lamp_glow", OUT, (0.95, 0.82, 0.55), (1.0, 0.90, 0.65), base=4)
m_chain = solid("chain_black", OUT, (0.03, 0.03, 0.03), (0.09, 0.09, 0.09), base=8)
m_maple = solid("cue_maple", OUT, (0.62, 0.48, 0.30), (0.75, 0.60, 0.40), base=30)
m_ebony = solid("cue_ebony", OUT, (0.03, 0.02, 0.02), (0.09, 0.06, 0.05), base=30)
m_ferrule = solid("cue_ferrule", OUT, (0.85, 0.84, 0.80), (0.95, 0.94, 0.90), base=6)
m_tip = solid("cue_tip", OUT, (0.05, 0.12, 0.30), (0.10, 0.18, 0.40), base=6)
m_chalk = solid("chalk_blue", OUT, (0.05, 0.20, 0.55), (0.10, 0.30, 0.70), base=8)
m_wood = solid("rack_wood", OUT, (0.16, 0.09, 0.04), (0.26, 0.15, 0.07), base=14, grime=0.2)
m_iron = solid("table_iron", OUT, (0.03, 0.03, 0.03), (0.10, 0.10, 0.10), base=16, grime=0.3)
m_steel = solid("dart_steel", OUT, (0.45, 0.46, 0.48), (0.75, 0.76, 0.78), base=20)
m_flight = solid("dart_flight", OUT, (0.03, 0.03, 0.03), (0.10, 0.10, 0.11), base=10)
m_cab_wood = solid("cabinet_wood", OUT, (0.08, 0.04, 0.02), (0.15, 0.08, 0.04), base=14, grime=0.2)
m_arcade = solid("arcade_black", OUT, (0.02, 0.02, 0.02), (0.07, 0.07, 0.07), base=24, grime=0.2)
m_bezel = solid("arcade_bezel", OUT, (0.01, 0.01, 0.01), (0.03, 0.03, 0.03), base=8)
m_btn_red = solid("button_red", OUT, (0.55, 0.04, 0.04), (0.75, 0.08, 0.06), base=8)
m_coin = solid("coin_glow", OUT, (0.95, 0.45, 0.05), (1.0, 0.60, 0.15), base=4)
m_pot = solid("pot_concrete", OUT, (0.12, 0.12, 0.12), (0.22, 0.22, 0.21), base=24, grime=0.3)
m_soil = solid("soil", OUT, (0.05, 0.03, 0.02), (0.10, 0.07, 0.04), base=30)
m_vine = solid("vine", OUT, (0.10, 0.08, 0.04), (0.18, 0.15, 0.08), base=20)
m_leaf1 = solid("leaf_dark", OUT, (0.02, 0.12, 0.03), (0.05, 0.22, 0.06), base=16)
m_leaf2 = solid("leaf_light", OUT, (0.04, 0.18, 0.05), (0.09, 0.30, 0.09), base=16)

G = {}
def g(name, mat, keep_uv=False):
    key = name
    if key not in G:
        G[key] = Group(name, mat, keep_uv)
    return G[key]

def _mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def lathe(group, prof, n=24):
    """Profil [(raza, z), ...] rotit in jurul axei Z locale (strung); de jos in sus."""
    verts, faces = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((max(r, 0.0003) * math.cos(a), max(r, 0.0003) * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return group._finish(_mesh("lathe", verts, faces))

class mframe:
    """Ca frame din pg_tools, dar cu o matrice oarecare."""
    def __init__(self, m):
        self.m = m
    def __enter__(self):
        self.old = pg_tools.FRAME
        pg_tools.FRAME = self.old @ self.m
    def __exit__(self, *a):
        pg_tools.FRAME = self.old

def export(groups, name):
    objs = [grp.join() for grp in groups]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

# Geometrie multa si marunta (frunze, vite) -> o adunam in liste si facem un singur mesh
BUF = {}
def add_piece(name, verts, faces):
    vs, fs = BUF.setdefault(name, ([], []))
    off = len(vs)
    vs.extend(tuple(v) for v in verts)
    fs.extend(tuple(i + off for i in f) for f in faces)

def tube(name, a, b, r, n=5):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s1 = d.orthogonal().normalized()
    s2 = d.cross(s1)
    verts = [p + (s1 * math.cos(2 * math.pi * i / n) + s2 * math.sin(2 * math.pi * i / n)) * r
             for p in (a, b) for i in range(n)]
    add_piece(name, verts, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

def flush(name, mat):
    vs, fs = BUF.pop(name)
    g(name, mat)._finish(_mesh(name, vs, fs))

# =====================================================================
# 3. MESELE DE BILIARD
# =====================================================================
BALL_R = 0.0286
W, L = 1.27, 2.54            # suprafata de joc (masa de 9 picioare)
CUSH, RAIL = 0.05, 0.15
TABLE_Z = 0.80               # inaltimea postavului
TABLE_A = (18.40, 9.00)
TABLE_B = (21.60, 9.00)
POCKETS = [(sx * W / 2, sy * L / 2) for sx in (-1, 1) for sy in (-1, 1)] + [(-W / 2, 0), (W / 2, 0)]

def ball_mesh(n, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=BALL_R, location=loc, rotation=rot)
    return g("ball_%d" % n, m_ball[n], keep_uv=True)._finish(bpy.context.active_object)

def pool_table():
    """O masa intreaga, in coordonatele ei: centrul in origine, lungimea pe Y."""
    cl, wd = g("cloth", m_cloth), g("mahogany", m_mahog)
    hw, hl = W / 2, L / 2
    cl.box((W + 2 * CUSH, L + 2 * CUSH, 0.06), (0, 0, TABLE_Z - 0.03))          # postavul (pe ardezie)
    # mantele (bordurile cu postav), intrerupte la buzunare
    gap_c, gap_m = 0.085, 0.065
    for sx in (-1, 1):
        for y0, y1 in ((-hl + gap_c, -gap_m), (gap_m, hl - gap_c)):
            cl.box((CUSH, y1 - y0, 0.04), (sx * (hw + CUSH / 2), (y0 + y1) / 2, TABLE_Z + 0.02))
    for sy in (-1, 1):
        cl.box((W - 2 * gap_c, CUSH, 0.04), (0, sy * (hl + CUSH / 2), TABLE_Z + 0.02))
    # rama de lemn (rails) si "cutia" de dedesubt
    ow, ol = hw + CUSH + RAIL, hl + CUSH + RAIL
    for sx in (-1, 1):
        wd.box((RAIL, 2 * ol, 0.07), (sx * (ow - RAIL / 2), 0, TABLE_Z + 0.01))
    for sy in (-1, 1):
        wd.box((2 * ow - 2 * RAIL, RAIL, 0.07), (0, sy * (ol - RAIL / 2), TABLE_Z + 0.01))
    wd.box((2 * ow - 0.06, 2 * ol - 0.06, 0.22), (0, 0, TABLE_Z - 0.14))
    wd.box((2 * ow - 0.02, 2 * ol - 0.02, 0.03), (0, 0, TABLE_Z - 0.26))        # brau
    # picioarele strunjite: 4 la colturi + 2 la mijloc
    for lx in (-1, 1):
        for ly in (-1, 0, 1):
            with frame((lx * (ow - 0.16), ly * (ol - 0.18), 0)):
                lathe(wd, [(0, 0), (0.09, 0.0), (0.09, 0.06), (0.06, 0.10), (0.05, 0.20), (0.075, 0.30),
                           (0.06, 0.38), (0.045, 0.46), (0.07, 0.52), (0.07, 0.55), (0, 0.55)])
    # buzunarele: gaura neagra pe postav + "cupa" de piele peste rama
    for px, py in POCKETS:
        d = Vector((px, py, 0)).normalized() if py == 0 else Vector((math.copysign(1, px), math.copysign(1, py), 0)).normalized()
        g("pocket", m_pocket).cyl(0.062, 0.004, (px + d.x * 0.02, py + d.y * 0.02, TABLE_Z + 0.001))
        g("pocket", m_pocket).cyl(0.075, 0.08, (px + d.x * 0.09, py + d.y * 0.09, TABLE_Z + 0.005))
    # diamantele (semnele de pe rama)
    for k in (1, 2, 3, 5, 6, 7):
        y = -hl + L * k / 8
        for sx in (-1, 1):
            g("pearl", m_pearl).cyl(0.009, 0.004, (sx * (ow - RAIL / 2), y, TABLE_Z + 0.046), verts=8)
    for k in (1, 2, 3):
        x = -hw + W * k / 4
        for sy in (-1, 1):
            g("pearl", m_pearl).cyl(0.009, 0.004, (x, sy * (ol - RAIL / 2), TABLE_Z + 0.046), verts=8)

def pool_lamp():
    """Lampa cu 3 abajururi verzi, atarnata de tavan deasupra mesei (in coordonatele mesei)."""
    lz = 1.70
    g("mahogany", m_mahog).box((0.10, 1.90, 0.06), (0, 0, lz + 0.10))
    for y in (-0.80, 0.0, 0.80):
        g("shade", m_shade).cone(0.19, 0.06, 0.20, (0, y, lz - 0.02), verts=24)
        g("brass_pool", m_brass).cyl(0.03, 0.06, (0, y, lz + 0.10))
        g("glow_lamp", m_lampglow).cyl(0.175, 0.01, (0, y, lz - 0.115), verts=24)
    for y in (-0.85, 0.85):
        g("chain", m_chain).segment((0, y, lz + 0.13), (0, y * 0.9, 3.60), 0.006, verts=6)

def cue(M, wrap=m_ebony):
    """Un tac, cu varful in originea matricei M si axa pe +Z local (lungime 1.47)."""
    with mframe(M):
        lathe(g("cue_tip", m_tip), [(0, 0), (0.0062, 0.0), (0.0062, 0.010)], n=12)
        lathe(g("cue_ferrule", m_ferrule), [(0.0062, 0.010), (0.0064, 0.035)], n=12)
        lathe(g("cue_maple", m_maple), [(0.0064, 0.035), (0.0068, 0.30), (0.0105, 0.74)], n=12)
        lathe(g("pool_brass", m_brass), [(0.0105, 0.74), (0.011, 0.75)], n=12)
        lathe(g(wrap.name, wrap), [(0.011, 0.75), (0.0135, 1.10), (0.0145, 1.45), (0.0145, 1.465), (0, 1.47)], n=12)

def chalk(x, y, z):
    g("chalk", m_chalk).box((0.022, 0.022, 0.02), (x, y, z + 0.01), rot=(0, 0, random.uniform(0, 1)))

# --- piesele miscate din cod, exportate INAINTE de restul scenei (fiecare in fisierul lui)
for n in range(16):                       # bilele mesei A, cu centrul in origine
    ball_mesh(n, (0, 0, 0))
    export([G.pop("ball_%d" % n)], "ball_%d" % n)
cue(Matrix.Rotation(math.radians(90), 4, "Y"))     # tacul care loveste: varful in origine, pe +X
export([G.pop(k) for k in ("cue_tip", "cue_ferrule", "cue_maple", "pool_brass", "cue_ebony")], "cue")

# --- masa A: goala (bilele vin separat, le misca main.cpp), lampa deasupra
with frame((TABLE_A[0], TABLE_A[1], 0)):
    pool_table()
    pool_lamp()
    chalk(W / 2 + CUSH + 0.07, 0.60, TABLE_Z + 0.045)
# --- masa B: un joc inceput (bile imprastiate), un tac lasat pe masa, triunghiul
with frame((TABLE_B[0], TABLE_B[1], 0)):
    pool_table()
    pool_lamp()
    placed = []
    for n in [0, 1, 3, 4, 6, 8, 9, 10, 12, 13, 15]:
        while True:
            p = (random.uniform(-W / 2 + 0.06, W / 2 - 0.06), random.uniform(-L / 2 + 0.06, L / 2 - 0.06))
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (2.4 * BALL_R) ** 2 for q in placed):
                break
        placed.append(p)
        ball_mesh(n, (p[0], p[1], TABLE_Z + BALL_R),
                  rot=(random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28)))
    cue(Matrix.Translation((-0.25, -0.70, TABLE_Z + 0.015)) @ Matrix.Rotation(math.radians(-25), 4, "Z")
        @ Matrix.Rotation(math.radians(90), 4, "Y"))
    tri = g("rack_wood", m_wood)                                 # triunghiul, intr-un colt
    for k in range(3):
        a0, a1 = math.radians(90 + 120 * k), math.radians(90 + 120 * (k + 1))
        r = 0.19
        tri.segment((0.40 + r * math.cos(a0), 1.05 + r * math.sin(a0), TABLE_Z + 0.025),
                    (0.40 + r * math.cos(a1), 1.05 + r * math.sin(a1), TABLE_Z + 0.025), 0.018, verts=8)
    chalk(-(W / 2 + CUSH + 0.07), -0.40, TABLE_Z + 0.045)

# --- suportul de tacuri, pe peretele din stanga (x = 16.08), intre arcada si colt
RACK_X, RACK_Y0 = 16.08, 11.70
rw = g("rack_wood", m_wood)
rw.box((0.04, 1.00, 0.12), (RACK_X + 0.02, RACK_Y0 + 0.50, 1.30))        # sus: clemele
rw.box((0.14, 1.00, 0.05), (RACK_X + 0.07, RACK_Y0 + 0.50, 0.03))        # jos: suportul
rw.box((0.04, 1.00, 0.05), (RACK_X + 0.02, RACK_Y0 + 0.50, 1.55))
for k in range(6):
    y = RACK_Y0 + 0.10 + k * 0.16
    rw.box((0.06, 0.02, 0.03), (RACK_X + 0.06, y - 0.03, 1.30))
    rw.box((0.06, 0.02, 0.03), (RACK_X + 0.06, y + 0.03, 1.30))
    if k != 2:                                                # un loc gol (tacul e pe masa B)
        cue(Matrix.Translation((RACK_X + 0.07, y, 1.52)) @ Matrix.Rotation(math.radians(180), 4, "X")
            @ Matrix.Rotation(math.radians(-1.5), 4, "Y"), wrap=m_ebony if k % 2 else m_mahog)

# =====================================================================
# 4. DARTS (peretele din dreapta, x = 23.85)
# =====================================================================
BOARD_C = (23.85, 13.50, 1.73)
BR = 0.45                                   # raza tintei (mare: de 2 ori una normala)
DEPTH = 0.07                                # fata tintei e la 7 cm de perete

def dart(M, s=1.8):
    """O sageata cu varful in originea lui M si corpul pe -Y local."""
    with mframe(M @ Matrix.Scale(s, 4)):
        st = g("dart_steel", m_steel)
        st.cone(0.0015, 0.0002, 0.030, (0, -0.015, 0), rot=(-R90, 0, 0), verts=8)   # varful
        st.scaled_cyl(0.0042, 0.05, (0, -0.055, 0), (1, 1, 1), rot=(R90, 0, 0), verts=12)   # corpul
        g("dart_flight", m_flight).cyl(0.0022, 0.04, (0, -0.10, 0), rot=(R90, 0, 0), verts=8)
        for k in range(3):                                                   # aripioarele
            a = math.radians(90 + 120 * k)
            g("dart_flight", m_flight).box((0.0005, 0.035, 0.014),
                                           (0.008 * math.cos(a), -0.128, 0.008 * math.sin(a)),
                                           rot=(0, -a + R90, 0))

# sageata aruncata din cod: varful in origine, corpul pe -X (zboara spre +X)
dart(Matrix.Rotation(math.radians(-90), 4, "Z"))
export([G.pop("dart_steel"), G.pop("dart_flight")], "dart")

with frame((BOARD_C[0], BOARD_C[1], BOARD_C[2]), -90):     # -Y local -> -X lume (spre camera)
    # placa de placaj prinsa direct pe perete (fara dulapior), plina de gauri, un pic stramba
    CB = 1.25
    g("cabinet_wood", m_cab_wood).box((CB, 0.028, CB), (0, -0.014, 0), rot=(0, math.radians(-2.5), 0))
    g("backboard", m_backboard, keep_uv=True).plane((CB, CB), (0, -0.0285, 0), rot=(R90, math.radians(-2.5), 0))
    for sx in (-1, 1):                                                        # suruburile
        for sz in (-1, 1):
            g("dart_steel", m_steel).cyl(0.012, 0.006, (sx * 0.56, -0.03, sz * 0.56), rot=(R90, 0, 0), verts=10)
    with mframe(Matrix.Rotation(math.radians(4), 4, "Y")):                  # tinta atarna putin strimb
        g("dart_flight", m_flight).cyl(BR + 0.02, 0.012, (0, -0.036, 0), rot=(R90, 0, 0), verts=48)  # inel negru
        # tinta: disc cu UV "plan" (toata imaginea pe disc)
        n = 64
        verts, faces, uvs = [(0, -DEPTH, 0)], [], [(0.5, 0.5)]
        for k in range(n):
            a = 2 * math.pi * k / n
            verts.append((BR * math.cos(a), -DEPTH, BR * math.sin(a)))
            uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
        for k in range(n):
            faces.append((0, 1 + k, 1 + (k + 1) % n))
        o = _mesh("board", verts, faces)
        lay = o.data.uv_layers.new()
        for poly in o.data.polygons:
            for li in poly.loop_indices:
                lay.data[li].uv = uvs[o.data.loops[li].vertex_index]
        g("board", m_board, keep_uv=True)._finish(o, smooth=False)
        g("dart_flight", m_flight).cyl(BR, 0.035, (0, -0.052, 0), rot=(R90, 0, 0), verts=48)   # grosimea
        # 3 sageti infipte (varful in tinta, putin inclinate)
        for (px, pz, ax, az) in ((0.03, 0.31 * BR, 0.10, -0.05), (-0.20 * BR, -0.10 * BR, -0.06, 0.08),
                                 (0.45 * BR, 0.47 * BR, 0.04, 0.12)):
            dart(Matrix.Translation((px, -DEPTH + 0.01, pz)) @ Matrix.Rotation(ax, 4, "X") @ Matrix.Rotation(az, 4, "Z"))

# linia de aruncare (2.37 m de tinta), alama pe podea
OCHE_X = BOARD_C[0] - DEPTH - 2.37
g("brass_pool", m_brass).box((0.04, 0.70, 0.006), (OCHE_X, BOARD_C[1], 0.003))

# =====================================================================
# 5. MESELE INALTE (rotunde, un picior)
# =====================================================================
HIGH_TABLES = [(17.25, 12.60), (18.75, 14.30), (20.10, 12.35)]
for hx, hy in HIGH_TABLES:
    with frame((hx, hy, 0)):
        ir = g("table_iron", m_iron)
        lathe(ir, [(0, 0), (0.26, 0.0), (0.26, 0.02), (0.20, 0.04), (0.05, 0.06), (0, 0.06)], n=32)
        ir.cyl(0.035, 1.00, (0, 0, 0.55), verts=16)
        ir.cyl(0.10, 0.03, (0, 0, 1.06), verts=24)
        lathe(g("mahogany", m_mahog), [(0, 1.07), (0.34, 1.07), (0.35, 1.085), (0.34, 1.10), (0, 1.10)], n=40)
        ir.torus(0.20, 0.012, (0, 0, 0.32))                                  # inelul pentru picioare
        for k in range(3):
            a = math.radians(30 + 120 * k)
            ir.segment((0, 0, 0.32), (0.19 * math.cos(a), 0.19 * math.sin(a), 0.32), 0.008, verts=6)
    # doua scaune inalte langa fiecare masa (picior de fonta, sezut rotund de piele neagra)
    for a in (random.uniform(0, 1) + k * math.pi * random.uniform(0.75, 1.0) for k in range(2)):
        with frame((hx + 0.58 * math.cos(a), hy + 0.58 * math.sin(a), 0)):
            ir = g("table_iron", m_iron)
            lathe(ir, [(0, 0), (0.21, 0.0), (0.21, 0.02), (0.15, 0.04), (0.04, 0.05), (0, 0.05)], n=24)
            ir.cyl(0.025, 0.72, (0, 0, 0.40), verts=12)
            ir.torus(0.17, 0.01, (0, 0, 0.28))
            for k in range(4):
                b = k * R90
                ir.segment((0, 0, 0.28), (0.17 * math.cos(b), 0.17 * math.sin(b), 0.28), 0.007, verts=6)
            lathe(g("pocket", m_pocket), [(0, 0.76), (0.17, 0.76), (0.18, 0.78), (0.17, 0.82), (0.12, 0.835), (0, 0.84)], n=24)

# =====================================================================
# 6. AUTOMATUL PAC-MAN (peretele din spate, y = 15.85, cu fata spre camera)
# =====================================================================
ARC = (17.30, 15.32)      # automatul e scalat cu 1.2 (spatele ajunge la y = 15.82)
PROFILE = [(-0.36, 0.00), (0.42, 0.00), (0.42, 1.98), (-0.42, 1.98), (-0.42, 1.66), (-0.28, 1.62),
           (-0.40, 1.10), (-0.58, 1.02), (-0.58, 0.92), (-0.38, 0.90)]      # (y, z) - silueta laterala

def side_panel(x0, x1):
    """Panoul lateral: silueta PROFILE extrudata pe X (de la x0 la x1)."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in PROFILE]
    b = [bm.verts.new((x1, y, z)) for y, z in PROFILE]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    n = len(PROFILE)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("side")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("side", me)
    bpy.context.scene.collection.objects.link(o)
    g("arcade", m_arcade)._finish(o, smooth=False)

with frame((ARC[0], ARC[1], 0), 0, 1.2):
    ar = g("arcade", m_arcade)
    for sx in (-1, 1):
        side_panel(sx * 0.36, sx * 0.385)
    ar.box((0.72, 0.69, 1.98), (0, 0.075, 0.99))                    # corpul (spatele)
    ar.box((0.72, 0.03, 0.93), (0, -0.345, 0.465))                  # fata de jos
    ar.box((0.72, 0.15, 0.32), (0, -0.345, 1.82))                   # cutia firmei
    ar.box((0.72, 0.20, 0.04), (0, -0.48, 0.91))                    # sub panoul de comanda
    ar.box((0.72, 0.02, 0.10), (0, -0.57, 0.97))                    # fata panoului
    g("bezel", m_bezel).box((0.72, 0.20, 0.02), (0, -0.49, 1.06), rot=(math.radians(24), 0, 0))  # panoul
    g("bezel", m_bezel).plane((0.70, 0.55), (0, -0.338, 1.36), rot=(math.radians(77), 0, 0))     # rama ecranului
    g("glow_screen", m_screen, keep_uv=True).plane((0.44, 0.50), (0, -0.342, 1.36), rot=(math.radians(77), 0, 0))
    g("glow_marquee", m_marquee, keep_uv=True).plane((0.68, 0.25), (0, -0.4215, 1.82), rot=(R90, 0, 0))
    # maneta si butoanele (pe panoul inclinat)
    pz = lambda y: 1.02 + (y + 0.58) * (0.08 / 0.18) + 0.012
    g("chain", m_chain).segment((-0.12, -0.49, pz(-0.49)), (-0.12, -0.50, pz(-0.49) + 0.09), 0.006, verts=8)
    g("button_red", m_btn_red).sphere(0.022, (-0.12, -0.50, pz(-0.49) + 0.10))
    g("bezel", m_bezel).cyl(0.035, 0.008, (-0.12, -0.49, pz(-0.49)), rot=(math.radians(24), 0, 0))
    for bx in (0.06, 0.14):
        g("button_red", m_btn_red).cyl(0.016, 0.014, (bx, -0.49, pz(-0.49) + 0.002), rot=(math.radians(24), 0, 0))
    # usa de monede: placa metalica + doua fante care lumineaza portocaliu
    g("table_iron", m_iron).box((0.30, 0.01, 0.36), (0, -0.365, 0.50))
    for cx in (-0.06, 0.06):
        g("glow_coin", m_coin).box((0.025, 0.006, 0.05), (cx, -0.372, 0.60))

# =====================================================================
# 7. PLANTA CATARATOARE (coltul din spate-dreapta)
# =====================================================================
POT = (23.30, 15.30)
with frame((POT[0], POT[1], 0), 0, 1.25):
    lathe(g("pot", m_pot), [(0, 0), (0.20, 0.0), (0.24, 0.05), (0.30, 0.55), (0.32, 0.58), (0.27, 0.58), (0, 0.52)], n=32)
    g("soil", m_soil).cyl(0.27, 0.02, (0, 0, 0.53), verts=32)

def leaf(pos, normal, size, name):
    """Frunza in forma de inima (5 varfuri), cu ambele fete (se vede din orice parte)."""
    n = Vector(normal).normalized()
    up = Vector((random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), 1.0))
    up = (up - n * up.dot(n)).normalized()
    side = up.cross(n)
    p = Vector(pos)
    pts = [p, p + up * (0.45 * size) + side * (0.45 * size), p + up * size,
           p + up * (0.45 * size) - side * (0.45 * size)]
    pts = [q + n * (0.15 * size * (k % 2)) for k, q in enumerate(pts)]   # usor indoita
    add_piece(name, pts, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)])

def vine(start, wall_normal, drift, z_max, y_min=-1e9):
    """O vita care urca pe perete: pasi mici, mai mult in sus, cu o deriva laterala.
    y_min: nu trece sub acest y (ca sa nu acopere tinta de darts)."""
    p = Vector(start)
    n = Vector(wall_normal)
    while p.z < z_max:
        step = Vector((drift[0] + random.uniform(-0.6, 0.6), drift[1] + random.uniform(-0.6, 0.6), 1.0))
        if p.y < y_min:
            step.y = abs(step.y)
        step = step - n * step.dot(n)                                  # ramane lipita de perete
        q = p + step.normalized() * 0.06
        tube("vine", p, q, 0.007)
        for _ in range(2 if random.random() < 0.6 else 1):
            leaf(q + n * 0.015 + Vector([random.uniform(-0.02, 0.02) for _ in range(3)]),
                 n + Vector([random.uniform(-0.5, 0.5) for _ in range(3)]),
                 random.uniform(0.06, 0.11), random.choice(("leaf_dark", "leaf_light")))
        p = q
    # la tavan: mai merge putin pe sub el
    for _ in range(random.randint(8, 18)):
        step = Vector((drift[0] * 2 + random.uniform(-0.5, 0.5), drift[1] * 2 + random.uniform(-0.5, 0.5), 0))
        step = step - n * step.dot(n)
        if step.length < 1e-3:
            break
        q = p + step.normalized() * 0.06
        tube("vine", p, q, 0.006)
        leaf(q + Vector((0, 0, -0.02)), Vector((0, 0, -1)) + n * 0.3, random.uniform(0.05, 0.08),
             random.choice(("leaf_dark", "leaf_light")))
        p = q

BACK_Y, RIGHT_X = 15.84, 23.84
for k in range(14):                                   # pe peretele din spate, spre stanga
    vine((POT[0] - 0.30 + random.uniform(-0.15, 0.25), BACK_Y - 0.02, 0.70), (0, -1, 0),
         (-0.15 - 0.09 * k, 0), 3.52)
for k in range(9):                                    # pe peretele din dreapta, spre fata (dar nu pana la darts)
    vine((RIGHT_X - 0.02, POT[1] - 0.25 + random.uniform(-0.1, 0.15), 0.70), (-1, 0, 0),
         (0, -0.10 - 0.05 * k), 3.52, y_min=14.45)
for _ in range(650):                                   # tufa de deasupra ghiveciului
    a, e = random.uniform(0, 6.28), random.uniform(0.05, 1.3)
    r = random.uniform(0.10, 0.55)
    c = Vector((POT[0] + r * math.cos(a) * math.cos(e), POT[1] + r * math.sin(a) * math.cos(e),
                0.72 + r * math.sin(e) * 1.5))
    if c.x > RIGHT_X - 0.03 or c.y > BACK_Y - 0.03:
        continue
    leaf(c, c - Vector((POT[0], POT[1], 0.6)), random.uniform(0.07, 0.13), random.choice(("leaf_dark", "leaf_light")))
for name, mat in (("vine", m_vine), ("leaf_dark", m_leaf1), ("leaf_light", m_leaf2)):
    flush(name, mat)

# =====================================================================
# 8. EXPORT
# =====================================================================
glow = [G.pop(k) for k in ("glow_lamp", "glow_screen", "glow_marquee", "glow_coin")]
export(glow, "pool_glow")
export(list(G.values()), "pool_room")

def gl(x, y, z):
    return "(%.3f, %.3f, %.3f)" % (x, z, -y)
print("TABLE_A_GL  =", gl(TABLE_A[0], TABLE_A[1], TABLE_Z))
print("BOARD_FACE_GL =", gl(BOARD_C[0] - DEPTH, BOARD_C[1], BOARD_C[2]))
print("OCHE_X =", OCHE_X)
for t in (TABLE_A, TABLE_B):
    for y in (-0.80, 0.0, 0.80):
        print("SPOT_GL", gl(t[0], t[1] + y, 1.58))
print("DONE")
