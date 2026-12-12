# =====================================================================
#  make_lounge.py - Lounge-ul (camera cu mocheta rosie, langa intrare)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_lounge.py
#
#  Camera (din bar.blend): x 16 .. 24, y 0 .. 6, mocheta rosie. Fereastra spre strada pe
#  peretele din fata (y = 0, x 17.5 .. 22.5, z 0.9 .. 2.2), usa spre sala de biliard pe
#  peretele din spate (y = 6, x 19.5 .. 20.5), perete scund (1 m) spre sala mare (x = 16).
#
#  Ce face (totul vechi si tocit, in stilul barului):
#   - canapea Chesterfield din piele crapata (cu un petic de banda adeziva) si doua
#     fotolii desperecheate, pe un covor persan decolorat, cu o masuta de cafea zgariata
#     (scrumiera, sticle goale, lumanare intr-o sticla)
#   - tonomat (jukebox): discul se invarte si luminile pulseaza cand e pornit (din cod)
#   - raft cu carti si viniluri, pian vechi cu scaun, lampa de podea cu abajur stramb
#   - doua mese de bistro langa fereastra, cu scaune nepotrivite si lumanari
#   - trei fotografii vechi, sepia, inramate, deasupra canapelei
#
#  Export in proiect/objects/lounge/:
#    lounge.obj        - tot ce e static
#    lounge_glow.obj   - abajurul aprins, flacarile lumanarilor (emisive, constant)
#    juke_glow_a.obj, juke_glow_b.obj - tuburile luminoase ale tonomatului (pulseaza din cod)
#    juke_record.obj   - discul (centrul in origine, fata spre -Z in OpenGL; se roteste din cod)
#    juke_glass.obj    - geamul tonomatului (TRANSPARENT)
# =====================================================================
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.append(os.path.dirname(__file__))
import pg_tools
from pg_tools import *

random.seed(41)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "lounge")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

def tex(name, rgb):
    return material(name, save_png(rgb, P(name)))

def uvgrid(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (x + 0.5) / w, 1 - (y + 0.5) / h            # u spre dreapta, v in sus

# =====================================================================
# 1. TEXTURI CALCULATE (numpy)
# =====================================================================
def rug_texture(size=512):
    """Covor persan vechi: chenar, medalion in mijloc, motive mici, decolorat si patat."""
    u, v = uvgrid(size, size)
    red, navy = np.array([0.36, 0.06, 0.05]), np.array([0.07, 0.09, 0.20])
    cream, gold = np.array([0.70, 0.62, 0.45]), np.array([0.55, 0.38, 0.12])
    rgb = np.ones((size, size, 3)) * red
    e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    rgb = np.where((e < 0.10)[..., None], navy, rgb)
    rgb = np.where((np.abs(e - 0.03) < 0.006)[..., None] | (np.abs(e - 0.085) < 0.006)[..., None], cream, rgb)
    m = np.abs(u - 0.5) / 0.22 + np.abs(v - 0.5) / 0.30
    rgb = np.where((m < 1.0)[..., None], navy, rgb)
    rgb = np.where((np.abs(m - 0.8) < 0.04)[..., None], gold, rgb)
    rgb = np.where((m < 0.35)[..., None], cream * 0.8, rgb)
    dots = (((u * 14) % 1 - 0.5) ** 2 + ((v * 10) % 1 - 0.5) ** 2 < 0.03) & (m > 1.1) & (e > 0.12)
    rgb = np.where(dots[..., None], gold, rgb)
    rgb = rgb * 0.8 + 0.2 * rgb.mean(axis=2, keepdims=True)          # spalacit
    wear = np.exp(-((u - 0.5) ** 2 + (v - 0.45) ** 2) / 0.05)        # tocit pe mijloc
    rgb = rgb * (1 + 0.35 * wear * noise(size, base=30))[..., None]
    return dirt(rgb, 0.55, scale=5)

def photo_texture(kind, size=256):
    """Fotografie veche, sepia: peisaj, padure sau mare; cu vignieta si zgarieturi."""
    u, v = uvgrid(size, size)
    n = noise(size, base=6)
    if kind == 0:     # munti
        ridge = 0.45 + 0.18 * np.sin(u * 7 + 1) * np.sin(u * 3) + 0.06 * n
        lum = np.where(v > ridge, 0.75 - 0.3 * v, 0.25 + 0.15 * n)
    elif kind == 1:   # padure
        trees = 0.35 + 0.25 * np.abs(np.sin(u * 40)) ** 3 + 0.05 * n
        lum = np.where(v > trees, 0.80 - 0.25 * v, 0.18 + 0.12 * n)
    else:             # mare, cu orizontul la mijloc
        lum = np.where(v > 0.5, 0.78 - 0.2 * (v - 0.5), 0.35 + 0.15 * np.sin(v * 90 + 3 * n) * v)
    vign = 1 - 0.8 * ((u - 0.5) ** 2 + (v - 0.5) ** 2)
    lum = np.clip(lum * vign, 0, 1)
    rgb = lum[..., None] * np.array([0.95, 0.80, 0.58])               # sepia
    scratch = rng.random((size, size)) > 0.997
    rgb = np.where(scratch[..., None], 0.9, rgb)
    return dirt(rgb, 0.3, scale=3)

def grille_texture(size=128):
    """Grila difuzorului: plasa in romburi, cromata, pe fundal inchis."""
    y, x = np.mgrid[0:size, 0:size]
    lines = (((x + y) % 16) < 2) | (((x - y) % 16) < 2)
    return np.where(lines[..., None], np.array([0.65, 0.62, 0.55]), np.array([0.08, 0.05, 0.04]))

def selection_texture(h=256, w=256):
    """Panoul de selectie: doua coloane de bilete cu titluri (doar linii, fara text)."""
    u, v = uvgrid(h, w)
    rgb = np.ones((h, w, 3)) * np.array([0.78, 0.72, 0.55])
    for col in (0.06, 0.53):
        inside_u = (u > col) & (u < col + 0.41)
        row = (v * 8) % 1
        card = inside_u & (row > 0.12) & (row < 0.88)
        rgb = np.where(card[..., None], np.array([0.88, 0.84, 0.70]), rgb)
        title = inside_u & (np.abs(row - 0.5) < 0.08) & ((u * 90) % 1 > 0.25)
        rgb = np.where(title[..., None], np.array([0.20, 0.10, 0.08]), rgb)
        rule = inside_u & (np.abs(row - 0.2) < 0.02)
        rgb = np.where(rule[..., None], np.array([0.55, 0.10, 0.08]), rgb)
    return dirt(rgb, 0.4, scale=4)

def keys_texture(h=512, w=512):
    """Clapele pianului (52 albe, cu cele negre intre ele), ingalbenite de vreme."""
    u, v = uvgrid(h, w)
    k = u * 52
    rgb = np.ones((h, w, 3)) * np.array([0.82, 0.76, 0.60])
    rgb = np.where(((k % 1) < 0.06)[..., None], np.array([0.30, 0.28, 0.24]), rgb)
    idx = np.floor(k).astype(int) % 7          # pozitia in octava: 0 = do
    frac = k % 1
    has_black = np.isin(idx, (0, 1, 3, 4, 5))  # dupa do, re, fa, sol, la urmeaza o clapa neagra
    black = has_black & (frac > 0.70) & (v > 0.38)
    black |= np.isin((idx - 1) % 7, (0, 1, 3, 4, 5)) & (frac < 0.30) & (v > 0.38)
    rgb = np.where(black[..., None], np.array([0.04, 0.03, 0.03]), rgb)
    return dirt(rgb, 0.35, scale=4)

def record_texture(size=256):
    """Disc de vinil: santuri (cercuri fine), eticheta rosu-inchis, gaura in mijloc."""
    u, v = uvgrid(size, size)
    r = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2) * 2
    g = 0.06 + 0.04 * (np.sin(r * 300) > 0.6)
    rgb = np.ones((size, size, 3)) * g[..., None]
    rgb = np.where((r < 0.36)[..., None], np.array([0.45, 0.06, 0.05]), rgb)
    rgb = np.where((np.abs(r - 0.28) < 0.01)[..., None], np.array([0.75, 0.65, 0.40]), rgb)
    rgb = np.where((r < 0.04)[..., None], np.array([0.02, 0.02, 0.02]), rgb)
    return rgb

def leather_texture(name, c1, c2, size=256):
    """Piele veche: culoare cu pete, crapaturi deschise la culoare, tocita."""
    rgb = mix(c1, c2, noise(size, base=12))
    cracks = np.abs(noise(size, base=48) - 0.5) < 0.012
    rgb = np.where(cracks[..., None], rgb * 1.7 + 0.05, rgb)
    return tex(name, dirt(rgb, 0.4, scale=6))

m_rug = tex("rug_persian", rug_texture())
m_photos = [tex("photo_%d" % k, photo_texture(k)) for k in range(3)]
m_grille = tex("juke_grille", grille_texture())
m_select = tex("juke_selection", selection_texture())
m_keys = tex("piano_keys", keys_texture())
m_record = tex("juke_record", record_texture())
m_leather = leather_texture("leather_brown", (0.16, 0.08, 0.04), (0.28, 0.15, 0.08))
m_oxblood = leather_texture("leather_oxblood", (0.18, 0.03, 0.03), (0.30, 0.07, 0.05))
m_velvet = solid("velvet_green", OUT, (0.05, 0.10, 0.06), (0.10, 0.17, 0.10), base=40, grime=0.45)

# =====================================================================
# 2. MATERIALE SIMPLE
# =====================================================================
m_wood = solid("old_wood", OUT, (0.14, 0.08, 0.04), (0.25, 0.15, 0.08), base=14, grime=0.4)
m_wood_dark = solid("dark_wood", OUT, (0.05, 0.03, 0.02), (0.12, 0.07, 0.04), base=14, grime=0.35)
m_piano = solid("piano_black", OUT, (0.03, 0.02, 0.02), (0.10, 0.07, 0.05), base=20, grime=0.45)
m_brass = solid("old_brass", OUT, (0.30, 0.22, 0.08), (0.50, 0.38, 0.15), base=16, grime=0.45)
m_chrome = solid("juke_chrome", OUT, (0.45, 0.45, 0.46), (0.72, 0.72, 0.72), base=20, grime=0.3)
m_iron = solid("cast_iron", OUT, (0.03, 0.03, 0.03), (0.10, 0.09, 0.09), base=16, grime=0.3)
m_tape = solid("duct_tape", OUT, (0.35, 0.36, 0.37), (0.50, 0.50, 0.50), base=12)
m_button = solid("sofa_button", OUT, (0.05, 0.03, 0.02), (0.10, 0.06, 0.04), base=6)
m_bottle = solid("bottle_brown", OUT, (0.14, 0.06, 0.01), (0.28, 0.13, 0.03), base=6)
m_bottle_g = solid("bottle_green", OUT, (0.02, 0.12, 0.05), (0.05, 0.22, 0.09), base=6)
m_wax = solid("candle_wax", OUT, (0.78, 0.74, 0.62), (0.90, 0.86, 0.75), base=8, grime=0.3)
m_flame = solid("flame", OUT, (1.0, 0.70, 0.25), (1.0, 0.85, 0.45), base=4)
m_ash = solid("ashtray_glass", OUT, (0.20, 0.22, 0.20), (0.32, 0.34, 0.30), base=6, grime=0.4)
m_butt = solid("cig_butt", OUT, (0.70, 0.55, 0.30), (0.88, 0.80, 0.62), base=12, grime=0.3)
m_shade = solid("lamp_shade", OUT, (0.55, 0.45, 0.30), (0.68, 0.58, 0.40), base=20, grime=0.5)
m_glass = solid("juke_glass", OUT, (0.60, 0.62, 0.60), (0.80, 0.82, 0.80), base=6)
m_glow_a = solid("juke_glow_orange", OUT, (0.95, 0.50, 0.10), (1.0, 0.65, 0.20), base=6)
m_glow_b = solid("juke_glow_red", OUT, (0.85, 0.12, 0.08), (0.95, 0.25, 0.12), base=6)
m_body_juke = solid("juke_wood", OUT, (0.22, 0.10, 0.04), (0.35, 0.18, 0.08), base=14, grime=0.35)
m_back = solid("juke_inside", OUT, (0.04, 0.03, 0.03), (0.09, 0.07, 0.06), base=8)
m_paper = solid("magazine", OUT, (0.40, 0.36, 0.30), (0.55, 0.50, 0.42), base=16, grime=0.4)
BOOK_COLS = [((0.28, 0.05, 0.04), (0.38, 0.09, 0.06)), ((0.06, 0.08, 0.18), (0.10, 0.13, 0.26)),
             ((0.05, 0.15, 0.08), (0.09, 0.22, 0.12)), ((0.22, 0.13, 0.06), (0.32, 0.20, 0.10)),
             ((0.18, 0.18, 0.17), (0.28, 0.27, 0.25)), ((0.40, 0.30, 0.10), (0.50, 0.38, 0.15))]
m_books = [solid("book_%d" % i, OUT, a, b, base=10, grime=0.4) for i, (a, b) in enumerate(BOOK_COLS)]

class mframe:
    """Ca frame din pg_tools, dar cu o matrice oarecare."""
    def __init__(self, m):
        self.m = m
    def __enter__(self):
        self.old = pg_tools.FRAME
        pg_tools.FRAME = self.old @ self.m
    def __exit__(self, *a):
        pg_tools.FRAME = self.old

G = {}
def g(name, mat, keep_uv=False):
    if name not in G:
        G[name] = Group(name, mat, keep_uv)
    return G[name]

def _mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def lathe(group, prof, n=24):
    """Profil [(raza, z), ...] rotit in jurul axei Z locale; de jos in sus."""
    verts, faces = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((max(r, 0.0003) * math.cos(a), max(r, 0.0003) * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return group._finish(_mesh("lathe", verts, faces))

def disc_uv(group, r, y, n=48, z=0.0):
    """Disc in planul XZ, cu fata spre -Y, si toata imaginea pe el (UV plan)."""
    verts, uvs = [(0, y, z)], [(0.5, 0.5)]
    for k in range(n):
        a = 2 * math.pi * k / n
        verts.append((r * math.cos(a), y, z + r * math.sin(a)))
        uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    o = _mesh("disc", verts, faces)
    lay = o.data.uv_layers.new()
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            lay.data[li].uv = uvs[o.data.loops[li].vertex_index]
    return group._finish(o, smooth=False)

def export(groups, name):
    objs = [grp.join() for grp in groups]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

# Multe cutii mici (carti, viniluri) -> le adunam in liste si facem cate un mesh pe material
BUF = {}
def add_box(name, size, loc, rz=0.0):
    sx, sy, sz = (s / 2 for s in size)
    c, s_ = math.cos(rz), math.sin(rz)
    corners = []
    for dz in (-sz, sz):
        for dx, dy in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
            x, y = dx * c - dy * s_, dx * s_ + dy * c
            corners.append(pg_tools.FRAME @ Vector((loc[0] + x, loc[1] + y, loc[2] + dz)))
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    vs, fs = BUF.setdefault(name, ([], []))
    off = len(vs)
    vs.extend(tuple(v) for v in corners)
    fs.extend(tuple(i + off for i in f) for f in faces)

def flush_boxes():
    old = pg_tools.FRAME
    pg_tools.FRAME = Matrix.Identity(4)                 # varfurile sunt deja in coordonatele lumii
    for name, (vs, fs) in BUF.items():
        mat = m_books[int(name.split("_")[1])]
        g(name, mat)._finish(_mesh(name, vs, fs), smooth=False)
    BUF.clear()
    pg_tools.FRAME = old

def half_cyl(group, r, depth, zc, n=24):
    """Semicilindru (arc) cu axa pe Y, deasupra lui z = zc."""
    verts = []
    for y in (-depth / 2, depth / 2):
        for k in range(n + 1):
            a = math.pi * k / n
            verts.append((r * math.cos(a), y, zc + r * math.sin(a)))
    m = n + 1
    faces = [(k, k + 1, m + k + 1, m + k) for k in range(n)]
    faces.append(tuple(range(m - 1, -1, -1)))            # fata din fata (-Y)
    faces.append(tuple(range(m, 2 * m)))                 # fata din spate
    faces.append((0, m, 2 * m - 1, m - 1))               # baza
    o = _mesh("arc", verts, faces)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return group._finish(o, smooth=False)

def bottle(group, x, y, z, h=0.24):
    with frame((x, y, z)):
        lathe(group, [(0, 0), (0.032, 0.0), (0.033, 0.01), (0.032, h * 0.62), (0.012, h * 0.82),
                      (0.011, h), (0.0, h)], n=16)

# =====================================================================
# 3. CANAPEAUA SI FOTOLIILE (construite cu fata spre -Y, apoi rotite)
# =====================================================================
def sofa(mat, length, seats, tape=False):
    """Chesterfield: baza, perne, spatar capitonat (nasturi), brate rulate, picioare."""
    lt = g(mat.name, mat)
    hl = length / 2
    lt.box((length, 0.86, 0.26), (0, 0, 0.25))                                # baza
    sw = (length - 0.44) / seats
    for k in range(seats):                                                    # pernele sezutului
        x = -hl + 0.22 + sw * (k + 0.5)
        lt.box((sw - 0.02, 0.62, 0.13), (x + random.uniform(-0.01, 0.01), -0.08, 0.445),
               rot=(random.uniform(-0.03, 0.0), 0, random.uniform(-0.02, 0.02)))
    lt.box((length - 0.06, 0.22, 0.48), (0, 0.32, 0.62), rot=(-0.10, 0, 0))   # spatarul
    lt.cyl(0.11, length - 0.06, (0, 0.32, 0.87), rot=(0, R90, 0), verts=16)   # rulou de sus
    for row, z in enumerate((0.52, 0.66, 0.80)):                              # capitonajul
        for k in range(int((length - 0.3) / 0.16) + 1):
            x = -hl + 0.15 + k * 0.16 + (0.08 if row % 2 else 0)
            if x < hl - 0.12:
                g("button", m_button).sphere(0.012, (x, 0.205 + (z - 0.52) * 0.10, z))
    for sx in (-1, 1):                                                        # bratele
        lt.box((0.22, 0.86, 0.38), (sx * (hl - 0.11), 0, 0.50))
        lt.cyl(0.13, 0.90, (sx * (hl - 0.11), -0.01, 0.70), rot=(R90, 0, 0), verts=16)
    for sx in (-1, 1):                                                        # picioarele
        for sy in (-1, 1):
            g("dark_wood", m_wood_dark).sphere(0.05, (sx * (hl - 0.08), sy * 0.36, 0.06), scale=(1, 1, 1.2))
    if tape:                                                                  # petic de banda adeziva
        g("duct_tape", m_tape).box((0.20, 0.10, 0.004), (-hl + 0.22 + sw * 0.6, -0.12, 0.513), rot=(0, 0, 0.3))
        g("duct_tape", m_tape).box((0.16, 0.06, 0.004), (-hl + 0.22 + sw * 0.6, -0.10, 0.514), rot=(0, 0, -0.5))

SOFA = (23.38, 3.00)
with frame((SOFA[0], SOFA[1], 0), -90):                    # spatele la perete, fata spre -X
    sofa(m_leather, 2.30, 3, tape=True)
with frame((20.90, 2.30, 0), 90 - 12):                     # fotoliile, fata spre canapea (+X)
    sofa(m_oxblood, 1.00, 1)
with frame((20.95, 3.75, 0), 90 + 10):
    sofa(m_velvet, 0.98, 1)

# --- covorul (putin rotit, cum se misca in timp)
g("rug", m_rug, keep_uv=True).plane((2.6, 2.0), (22.0, 3.0, 0.006), rot=(0, 0, math.radians(3)))

# --- masuta de cafea, zgariata, cu raft jos
CT = (22.15, 3.00)
with frame((CT[0], CT[1], 0), 90):
    wd = g("old_wood", m_wood)
    wd.box((1.10, 0.60, 0.045), (0, 0, 0.42))
    wd.box((1.00, 0.50, 0.02), (0, 0, 0.12))
    for sx in (-1, 1):
        for sy in (-1, 1):
            wd.box((0.05, 0.05, 0.40), (sx * 0.50, sy * 0.25, 0.22))
    for k in range(4):                                                         # reviste pe raftul de jos
        g("magazine", m_paper).box((0.30, 0.22, 0.008), (-0.20 + random.uniform(-0.03, 0.03), 0.0, 0.135 + k * 0.009),
                                   rot=(0, 0, random.uniform(-0.3, 0.3)))
    # pe masa: scrumiera cu chistoace, doua sticle goale (una culcata), lumanare intr-o sticla
    with frame((0.25, -0.05, 0.4425)):
        lathe(g("ashtray", m_ash), [(0, 0), (0.07, 0.0), (0.075, 0.03), (0.06, 0.03), (0.055, 0.012), (0, 0.012)], n=20)
        for _ in range(6):
            a = random.uniform(0, 6.28)
            d = Vector((math.cos(a), math.sin(a), 0.15)) * 0.025
            p = Vector((random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02), 0.02))
            g("cig_butt", m_butt).segment(p - d, p + d, 0.0045, verts=6)
    bottle(g("bottle_brown", m_bottle), -0.30, 0.12, 0.4425)
    g("bottle_brown", m_bottle).segment((-0.18, 0.15, 0.475), (0.02, 0.08, 0.475), 0.033, verts=16)   # culcata
    g("bottle_brown", m_bottle).segment((0.02, 0.08, 0.475), (0.09, 0.055, 0.475), 0.012, verts=10)

def candle_bottle(x, y, z):
    """Lumanare intr-o sticla de vin, cu ceara scursa pe gat; flacara e emisiva."""
    bottle(g("bottle_green", m_bottle_g), x, y, z, h=0.28)
    wx = g("candle_wax", m_wax)
    wx.cyl(0.011, 0.07, (x, y, z + 0.31), verts=12)
    for k in range(5):                                                         # scurgeri de ceara
        a = random.uniform(0, 6.28)
        l = random.uniform(0.04, 0.12)
        wx.segment((x + 0.012 * math.cos(a), y + 0.012 * math.sin(a), z + 0.28),
                   (x + (0.013 + l * 0.12) * math.cos(a), y + (0.013 + l * 0.12) * math.sin(a), z + 0.28 - l), 0.005, verts=6)
    g("glow", m_flame).sphere(0.009, (x, y, z + 0.36), scale=(1, 1, 2.2))
    return (x, y, z + 0.36)

FLAME_COFFEE = candle_bottle(CT[0] + 0.05, CT[1] + 0.30, 0.4425)

# =====================================================================
# 4. TONOMATUL (jukebox), pe peretele din spate (y = 5.93), cu fata spre camera (-Y)
# =====================================================================
JUKE = (22.55, 5.58)
REC_Z = 1.02                       # centrul discului
REC_Y = -0.12                      # (local) cat de in fata e discul
with frame((JUKE[0], JUKE[1], 0)):
    jb, ch = g("juke_wood", m_body_juke), g("juke_chrome", m_chrome)
    jb.box((0.96, 0.66, 0.08), (0, 0, 0.04))                                  # soclul
    jb.box((0.90, 0.60, 0.76), (0, 0, 0.46))                                  # partea de jos
    jb.box((0.90, 0.32, 0.42), (0, 0.14, 1.05))                               # spatele "nisei"
    for sx in (-1, 1):
        jb.box((0.06, 0.60, 0.42), (sx * 0.42, 0, 1.05))                      # peretii nisei
    half_cyl(jb, 0.45, 0.60, 1.26)                                            # arcul de sus
    g("juke_inside", m_back).box((0.78, 0.01, 0.40), (0, -0.015, 1.05))       # fundul nisei
    g("juke_inside", m_back).box((0.78, 0.30, 0.01), (0, -0.16, 0.845))       # podeaua nisei
    # fata: grila difuzorului, panoul de selectie, ornamente cromate
    g("grille", m_grille, keep_uv=True).plane((0.70, 0.42), (0, -0.301, 0.36), rot=(R90, 0, 0))
    g("selection", m_select, keep_uv=True).plane((0.70, 0.17), (0, -0.301, 0.72), rot=(R90, 0, 0))
    for z in (0.14, 0.58, 0.63, 0.81):
        ch.box((0.80, 0.02, 0.015), (0, -0.305, z))
    for k in range(10):                                                       # butoanele de selectie
        ch.box((0.05, 0.02, 0.022), (-0.32 + k * 0.071, -0.31, 0.605))
    # platanul si bratul pickup-ului (discul e separat - se roteste)
    ch.cyl(0.02, 0.05, (0, REC_Y + 0.03, REC_Z), rot=(R90, 0, 0), verts=12)
    ch.segment((0.28, -0.03, 1.20), (0.30, -0.06, 1.16), 0.007)
    ch.segment((0.30, -0.06, 1.16), (0.12, REC_Y - 0.01, 1.08), 0.006)
    # tuburile luminoase: verticale pe colturi (A, portocaliu) si arcul de sus (B, rosu)
    for sx in (-1, 1):
        g("glow_a", m_glow_a).cyl(0.025, 1.10, (sx * 0.46, -0.29, 0.66), verts=12)
    pts = [(0.43 * math.cos(a), -0.305, 1.26 + 0.43 * math.sin(a))
           for a in np.linspace(0, math.pi, 25)]
    for p0, p1 in zip(pts, pts[1:]):
        g("glow_b", m_glow_b).segment(p0, p1, 0.022, verts=10)
    # geamul din fata nisei (transparent)
    g("juke_glass", m_glass).box((0.80, 0.008, 0.40), (0, -0.30, 1.05))

# discul: centrul in origine, fata spre -Y Blender (= +Z OpenGL... vezi main.cpp)
disc_uv(g("record", m_record, keep_uv=True), 0.17, -0.002)
disc_uv(g("record", m_record, keep_uv=True), 0.17, 0.002)
for o in G["record"].parts[-1:]:                                              # al doilea, cu fata spre +Y
    o.data.flip_normals()
export([G.pop("record")], "juke_record")
export([G.pop("juke_glass")], "juke_glass")
export([G.pop("glow_a")], "juke_glow_a")
export([G.pop("glow_b")], "juke_glow_b")

# =====================================================================
# 5. RAFTUL CU CARTI SI VINILURI (peretele din spate, stanga usii)
# =====================================================================
SHELF = (17.75, 5.76)
with frame((SHELF[0], SHELF[1], 0)):
    wd = g("old_wood", m_wood)
    W2, D, H = 1.60, 0.32, 2.10
    for sx in (-1, 1):
        wd.box((0.03, D, H), (sx * (W2 / 2 - 0.015), 0, H / 2))
    wd.box((W2, 0.02, H), (0, D / 2 - 0.01, H / 2))
    levels = [0.05, 0.47, 0.89, 1.31, 1.73, 2.09]
    for z in levels:
        wd.box((W2 - 0.04, D, 0.025), (0, 0, z))
    for li, z0 in enumerate(levels[:-1]):
        top = levels[li + 1] - 0.03
        x = -W2 / 2 + 0.05
        if li in (0, 1):                                    # vinilurile, inghesuite
            while x < W2 / 2 - 0.06:
                t = random.uniform(0.004, 0.007)
                add_box("book_%d" % random.randrange(6), (t, 0.31, 0.31), (x + t / 2, 0.0, z0 + 0.0125 + 0.155))
                x += t + 0.0005
                if random.random() < 0.02:
                    x += 0.05                               # un gol
        else:                                               # carti, unele culcate, unele aplecate
            while x < W2 / 2 - 0.08:
                if random.random() < 0.12:                  # teanc culcat
                    hgt = 0
                    for _ in range(random.randint(2, 4)):
                        th = random.uniform(0.025, 0.05)
                        add_box("book_%d" % random.randrange(6), (0.22, 0.17, th),
                                (x + 0.11, -0.02, z0 + 0.0125 + hgt + th / 2), random.uniform(-0.1, 0.1))
                        hgt += th
                    x += 0.25
                    continue
                t = random.uniform(0.022, 0.06)
                h = min(random.uniform(0.18, 0.30), top - z0 - 0.02)
                d = random.uniform(0.15, 0.22)
                add_box("book_%d" % random.randrange(6), (t, d, h), (x + t / 2, -D / 2 + d / 2 + 0.03, z0 + 0.0125 + h / 2))
                x += t + 0.002
                if random.random() < 0.05:
                    x += random.uniform(0.04, 0.12)
    flush_boxes()

# =====================================================================
# 6. PIANUL, lipit de peretele scund dinspre sala mare, cu fata spre +X
# =====================================================================
with frame((16.40, 2.10, 0), 90):
    pb = g("piano_black", m_piano)
    pb.box((1.46, 0.36, 1.25), (0, 0.10, 0.625))                              # corpul
    pb.box((1.46, 0.60, 0.04), (0, 0.0, 1.25))                                # capacul de sus
    for sx in (-1, 1):
        pb.box((0.05, 0.60, 0.80), (sx * 0.705, -0.05, 0.40))                 # obrajii
        pb.box((0.06, 0.08, 0.30), (sx * 0.70, -0.30, 0.18))                  # picioarele din fata
    pb.box((1.36, 0.25, 0.10), (0, -0.20, 0.66))                              # patul clapelor
    g("keys", m_keys, keep_uv=True).plane((1.30, 0.16), (0, -0.24, 0.712), rot=(0, 0, 0))
    pb.box((1.36, 0.03, 0.18), (0, -0.09, 0.80), rot=(-0.25, 0, 0))           # capacul clapelor (deschis)
    pb.box((0.60, 0.02, 0.22), (0, -0.07, 1.00), rot=(-0.20, 0, 0))           # pupitrul
    for px in (-0.10, 0.0, 0.10):                                             # pedalele
        g("old_brass", m_brass).box((0.04, 0.10, 0.015), (px, -0.10, 0.06))
    # scaunul pianului
    sb = g("dark_wood", m_wood_dark)
    sb.box((0.80, 0.36, 0.06), (0, -0.70, 0.50))
    for sx in (-1, 1):
        for sy in (-1, 1):
            sb.box((0.045, 0.045, 0.47), (sx * 0.35, -0.70 + sy * 0.14, 0.235))
    # pe pian: o sticla goala si un teanc de partituri
    bottle(g("bottle_green", m_bottle_g), 0.55, 0.05, 1.27)
    g("magazine", m_paper).box((0.30, 0.22, 0.02), (-0.35, 0.05, 1.28), rot=(0, 0, 0.1))

# =====================================================================
# 7. LAMPA DE PODEA (langa canapea) - abajurul aprins e emisiv
# =====================================================================
LAMP = (23.45, 4.75)
with frame((LAMP[0], LAMP[1], 0)):
    lathe(g("old_brass", m_brass), [(0, 0), (0.17, 0.0), (0.17, 0.02), (0.05, 0.05), (0.015, 0.07), (0, 0.07)], n=24)
    with mframe(Matrix.Rotation(math.radians(4), 4, "X")):                  # usor stramba
        g("old_brass", m_brass).cyl(0.012, 1.55, (0, 0, 0.84), verts=10)
        lathe(g("glow_shade", m_shade), [(0.22, 1.42), (0.21, 1.43), (0.14, 1.70), (0.13, 1.69), (0.20, 1.43), (0.21, 1.42)], n=32)
        g("glow", m_flame).sphere(0.04, (0, 0, 1.58))
LAMP_LIGHT = (LAMP[0], LAMP[1] - 0.08, 1.56)

# =====================================================================
# 8. MESELE DE BISTRO LANGA FEREASTRA, cu scaune nepotrivite si lumanari
# =====================================================================
def chair(x, y, ang, mat, style):
    with frame((x, y, 0), ang):
        c = g(mat.name, mat)
        c.box((0.42, 0.40, 0.035), (0, 0, 0.45))
        for sx in (-1, 1):
            for sy in (-1, 1):
                c.box((0.035, 0.035, 0.45), (sx * 0.18, sy * 0.17, 0.225))
            c.box((0.035, 0.035, 0.48), (sx * 0.18, 0.17, 0.70))
        if style == 0:
            for z in (0.62, 0.76, 0.90):
                c.box((0.36, 0.02, 0.05), (0, 0.17, z))
        else:
            c.box((0.36, 0.02, 0.22), (0, 0.17, 0.82))

FLAMES = [FLAME_COFFEE]
for k, (tx, ty) in enumerate(((18.70, 0.85), (21.55, 0.85))):
    with frame((tx, ty, 0)):
        lathe(g("cast_iron", m_iron), [(0, 0), (0.24, 0.0), (0.24, 0.02), (0.06, 0.05), (0, 0.05)], n=24)
        g("cast_iron", m_iron).cyl(0.03, 0.70, (0, 0, 0.40), verts=12)
        lathe(g("old_wood", m_wood), [(0, 0.74), (0.33, 0.74), (0.34, 0.76), (0.33, 0.775), (0, 0.775)], n=32)
    FLAMES.append(candle_bottle(tx + 0.05, ty - 0.05, 0.775))
    chair(tx - 0.55, ty + random.uniform(-0.05, 0.05), 90 + random.uniform(-15, 15), m_wood, k % 2)
    chair(tx + 0.55, ty + random.uniform(-0.05, 0.05), -90 + random.uniform(-15, 15), m_wood_dark, (k + 1) % 2)

# =====================================================================
# 9. FOTOGRAFIILE INRAMATE, deasupra canapelei (peretele din dreapta, fata spre -X)
# =====================================================================
for k, (py, pz, tilt) in enumerate(((2.30, 1.75, 2.0), (3.00, 1.85, -1.0), (3.70, 1.72, 4.0))):
    with frame((23.84, py, pz), -90):
        with mframe(Matrix.Rotation(math.radians(tilt), 4, "Y")):
            fr = g("dark_wood", m_wood_dark)
            fw = 0.42
            for sz in (-1, 1):
                fr.box((fw + 0.06, 0.03, 0.04), (0, -0.02, sz * (fw / 2 + 0.01)))
                fr.box((0.04, 0.03, fw + 0.06), (sz * (fw / 2 + 0.01), -0.02, 0))
            g("photo_%d" % k, m_photos[k], keep_uv=True).plane((fw, fw), (0, -0.012, 0), rot=(R90, 0, 0))

# =====================================================================
# 10. EXPORT
# =====================================================================
export([G.pop("glow"), G.pop("glow_shade")], "lounge_glow")
export(list(G.values()), "lounge")

def gl(p):
    return "glm::vec3(%.3ff, %.3ff, %.3ff)" % (p[0], p[2], -p[1])
print("RECORD_GL =", gl((JUKE[0], JUKE[1] + REC_Y, REC_Z)))
print("JUKE_LIGHT_GL =", gl((JUKE[0], JUKE[1] - 0.45, 1.1)))
print("LAMP_LIGHT_GL =", gl(LAMP_LIGHT))
for f in FLAMES:
    print("FLAME_GL =", gl(f))
print("DONE")
