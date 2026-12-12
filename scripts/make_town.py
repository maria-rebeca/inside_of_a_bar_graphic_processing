# =====================================================================
#  make_town.py - Acoperisul barului si orasul din jur (noapte de iarna)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_town.py
#
#  Barul (din bar.blend) e o cutie de caramida: x 0 .. 24, y 0 .. 16, inalta de 3.6 m, cu
#  fata spre strada (y < 0). Strada: trotuar y -2 .. 0, carosabil y -6 .. -2 (doar x -8 .. 32).
#
#  Un orasel mic si sarac, in iarna: blocuri cu balcoane inchise, o alimentara non-stop,
#  o farmacie cu crucea verde aprinsa, un amanet cu obloanele trase, un hotel vechi cu
#  firma de neon, garaje ruginite, o statie de autobuz, Dacii vechi acoperite de zapada,
#  stalpi de beton cu felinare portocalii, stalpi de lemn cu fire, copaci goi si brazi.
#
#  Export in proiect/objects/town/:
#    roof.obj             - acoperisul barului (tabla ondulata, zapada, turturi, cos, antena)
#    roof_lights_a/b.obj  - instalatia de Craciun de pe streasina (clipeste ca bradul)
#    town.obj             - tot orasul static (cladiri, strazi, masini, stalpi, copaci)
#    town_glow.obj        - ce lumineaza singur: ferestre aprinse, vitrine, felinare, firma BAR
#    town_hotel.obj       - neonul "HOTEL" (palpaie din cod)
#    town_cross.obj       - crucea verde a farmaciei (clipeste din cod)
#    snow.obj             - fulgii de zapada (un "nor" de fulgi care cade, din cod)
#    sky_*.png            - cele 6 fete ale cerului (skybox): stele, luna, nori, lumina orasului
# =====================================================================
import bpy, math, os, sys, random, shutil
import numpy as np
from mathutils import Vector, Matrix
sys.path.append(os.path.dirname(__file__))
import pg_tools
from pg_tools import *

random.seed(2024)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "town")
os.makedirs(OUT, exist_ok=True)
BAR_DIR = os.path.join(ROOT, "proiect", "objects", "bar")
P = lambda name: os.path.join(OUT, name + ".png")

def tex(name, rgb):
    return material(name, save_png(np.clip(rgb, 0, 1), P(name)))

def copy_tex(name, src):
    """Refolosim o textura a barului (caramida, asfalt), ca sa se potriveasca perfect."""
    dst = P(name)
    shutil.copy(os.path.join(BAR_DIR, src), dst)
    img = bpy.data.images.load(dst)
    return material(name, img)

def S(name, a, b=None, base=8, grime=0.3, size=128):
    return solid(name, OUT, a, b, base=base, grime=grime, size=size)

def uvgrid(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (x + 0.5) / w, 1 - (y + 0.5) / h

# =====================================================================
# 1. TEXTURI
# =====================================================================
def snow_tex(size=512):
    n = noise(size, base=6)
    rgb = mix((0.70, 0.74, 0.82), (0.92, 0.94, 0.98), n)
    sparkle = rng.random((size, size)) > 0.995
    rgb = np.where(sparkle[..., None], 1.0, rgb)
    ruts = np.clip((noise(size, base=3) - 0.62) * 3, 0, 1)            # zapada calcata, mai cenusie
    return rgb * (1 - 0.25 * ruts[..., None])

def plaster_tex(c1, c2, stains=0.5, size=512):
    """Tencuiala veche: culoare spalacita, pete de umezeala jos, scurgeri, bucati cazute."""
    u, v = uvgrid(size, size)
    rgb = mix(c1, c2, noise(size, base=8))
    damp = np.clip(1.4 - v * 3.0 + 0.4 * noise(size, base=10), 0, 1) * stains
    rgb = rgb * (1 - 0.45 * damp[..., None])
    streak = (np.abs(np.sin(u * 37 + 3 * noise(size, base=4))) > 0.996) & (v < 0.9)
    rgb = np.where(streak[..., None], rgb * 0.88, rgb)
    chip = np.clip((noise(size, base=14) - 0.70) * 6, 0, 1)            # tencuiala cazuta: se vede caramida
    rgb = rgb * (1 - chip[..., None]) + np.array([0.35, 0.18, 0.12]) * chip[..., None]
    return dirt(rgb, 0.35, scale=5)

def panel_tex(size=512):
    """Bloc din panouri prefabricate: placi gri cu rosturi inchise, pete de rugina."""
    u, v = uvgrid(size, size)
    rgb = mix((0.42, 0.42, 0.40), (0.55, 0.55, 0.52), noise(size, base=10))
    joint = ((u * 2) % 1 < 0.012) | ((v * 2) % 1 < 0.012)
    rgb = np.where(joint[..., None], rgb * 0.45, rgb)
    rust = np.clip((noise(size, base=20) - 0.66) * 5, 0, 1) * (((v * 2) % 1) > 0.6)
    rgb = rgb * (1 - rust[..., None]) + np.array([0.35, 0.20, 0.10]) * rust[..., None]
    return dirt(rgb, 0.45, scale=4)

def window_tex(lit, kind=0, size=128):
    """Fereastra: rama, cruce, geam. Aprinsa = galbui cu perdea / albastrui (televizor)."""
    u, v = uvgrid(size, size)
    frame_ = (u < 0.07) | (u > 0.93) | (v < 0.07) | (v > 0.93) | (np.abs(u - 0.5) < 0.03) | (np.abs(v - 0.68) < 0.03)
    if not lit:
        glass = mix((0.02, 0.03, 0.05), (0.10, 0.12, 0.16), noise(size, base=3) * 0.6 + 0.4 * v)
    elif kind == 0:   # bec cald + perdea cu falduri
        folds = 0.75 + 0.25 * np.sin(u * 40) ** 2
        glass = np.array([1.0, 0.72, 0.38]) * folds[..., None] * (0.75 + 0.25 * v)[..., None]
    elif kind == 1:   # televizor: lumina rece
        glass = np.array([0.45, 0.60, 1.0]) * (0.6 + 0.4 * noise(size, base=3))[..., None]
    else:             # neon de bucatarie
        glass = np.array([0.85, 0.95, 0.85]) * (0.8 + 0.2 * v)[..., None]
    fc = np.array([0.55, 0.53, 0.48]) if kind != 3 else np.array([0.25, 0.15, 0.08])
    return np.where(frame_[..., None], fc * (0.6 if not lit else 0.35), glass)

def shutter_tex(size=256):
    """Oblon rulant de tabla: lamele orizontale, rugina, putin graffiti sters."""
    u, v = uvgrid(size, size)
    slat = 0.7 + 0.3 * np.abs(np.sin(v * math.pi * 24))
    rgb = mix((0.32, 0.33, 0.33), (0.45, 0.46, 0.45), noise(size, base=12)) * slat[..., None]
    rust = np.clip((noise(size, base=9) - 0.6) * 4, 0, 1)
    rgb = rgb * (1 - rust[..., None]) + np.array([0.33, 0.17, 0.07]) * rust[..., None]
    tag = (np.abs(np.sin(u * 9 + 4 * noise(size, base=3)) - 0.3 - v) < 0.04) & (v > 0.3) & (v < 0.6) & (u > 0.2) & (u < 0.8)
    rgb = np.where(tag[..., None], np.array([0.12, 0.12, 0.20]), rgb)
    return dirt(rgb, 0.4)

def garage_tex(size=256):
    u, v = uvgrid(size, size)
    rib = 0.75 + 0.25 * (np.sin(u * math.pi * 30) > 0)
    rgb = mix((0.18, 0.25, 0.22), (0.26, 0.33, 0.28), noise(size, base=8)) * rib[..., None]   # vopsea verde veche
    rust = np.clip((noise(size, base=6) - 0.5) * 3 + (0.25 - v) * 2, 0, 1)
    rgb = rgb * (1 - rust[..., None]) + mix((0.30, 0.13, 0.05), (0.45, 0.22, 0.08), noise(size, base=30)) * rust[..., None]
    return dirt(rgb, 0.4)

def corrugated_tex(size=256):
    """Tabla zincata veche, cu rugina pe dungi si pete."""
    u, v = uvgrid(size, size)
    rgb = mix((0.38, 0.39, 0.40), (0.52, 0.52, 0.52), noise(size, base=8))
    rust = np.clip((noise(size, base=5) - 0.45) * 3, 0, 1) * (0.6 + 0.4 * np.abs(np.sin(u * 60)))
    rgb = rgb * (1 - rust[..., None]) + mix((0.30, 0.12, 0.04), (0.50, 0.24, 0.08), noise(size, base=24)) * rust[..., None]
    return dirt(rgb, 0.3)

def planks_tex(size=256):
    u, v = uvgrid(size, size)
    board = np.floor(u * 6)
    shade = 0.8 + 0.4 * ((board * 0.37) % 1)
    gap = (u * 6) % 1 < 0.06
    rgb = mix((0.20, 0.15, 0.10), (0.32, 0.24, 0.16), noise(size, base=12)) * shade[..., None]
    rgb = np.where(gap[..., None], 0.03, rgb)
    return dirt(rgb, 0.45)

def tar_tex(size=256):
    return dirt(mix((0.08, 0.08, 0.08), (0.16, 0.15, 0.14), noise(size, base=12)), 0.3)

m_snow = tex("snow", snow_tex())
m_snow_dirty = tex("snow_dirty", snow_tex() * np.array([0.72, 0.71, 0.70]) * (0.8 + 0.2 * noise(512, base=20))[..., None])
m_brick = copy_tex("brick", "brick.png")
m_road = copy_tex("road", "road.png")
m_concrete = copy_tex("concrete", "concrete.png")
m_panel = tex("bloc_panel", panel_tex())
m_plast_ochre = tex("plaster_ochre", plaster_tex((0.55, 0.45, 0.28), (0.66, 0.56, 0.36)))
m_plast_green = tex("plaster_green", plaster_tex((0.35, 0.42, 0.35), (0.45, 0.52, 0.44)))
m_plast_pink = tex("plaster_pink", plaster_tex((0.55, 0.40, 0.38), (0.64, 0.50, 0.46)))
m_plast_grey = tex("plaster_grey", plaster_tex((0.45, 0.44, 0.42), (0.56, 0.55, 0.52)))
m_win_dark = tex("window_dark", window_tex(False))
m_win_warm = tex("window_warm", window_tex(True, 0))
m_win_tv = tex("window_tv", window_tex(True, 1))
m_win_neon = tex("window_neon", window_tex(True, 2))
m_shutter = tex("shutter", shutter_tex())
m_garage = tex("garage_door", garage_tex())
m_tin = tex("corrugated", corrugated_tex())
m_planks = tex("fence_planks", planks_tex())
m_tar = tex("roof_tar", tar_tex())
m_tiles_roof = S("roof_tiles", (0.25, 0.10, 0.06), (0.36, 0.16, 0.09), 30, 0.4, 256)
m_wood_dark = S("wood_dark", (0.10, 0.07, 0.05), (0.18, 0.12, 0.08), 14, 0.4)
m_iron = S("iron_dark", (0.06, 0.06, 0.06), (0.14, 0.13, 0.12), 12, 0.4)
m_rust = S("rust", (0.28, 0.13, 0.05), (0.42, 0.22, 0.09), 20, 0.3)
m_galv = S("galvanized", (0.40, 0.41, 0.42), (0.55, 0.55, 0.55), 12, 0.35)
m_pole_conc = S("pole_concrete", (0.45, 0.44, 0.40), (0.58, 0.57, 0.53), 16, 0.45)
m_pole_wood = S("pole_wood", (0.18, 0.13, 0.09), (0.28, 0.20, 0.13), 16, 0.4)
m_bark = S("bark", (0.10, 0.08, 0.06), (0.18, 0.14, 0.10), 20, 0.3)
m_pine = S("pine", (0.04, 0.10, 0.06), (0.08, 0.16, 0.09), 20, 0.3)
m_ice = S("ice", (0.70, 0.78, 0.88), (0.85, 0.90, 0.96), 6)
m_wire = S("wire", (0.02, 0.02, 0.02), (0.05, 0.05, 0.05), 4)
m_glass_car = S("car_glass", (0.03, 0.04, 0.05), (0.10, 0.12, 0.14), 6)
m_tyre = S("tyre", (0.03, 0.03, 0.03), (0.07, 0.07, 0.07), 8)
m_car = [S("car_red", (0.30, 0.06, 0.05), (0.40, 0.10, 0.08), 14, 0.4),
         S("car_beige", (0.55, 0.50, 0.38), (0.65, 0.60, 0.46), 14, 0.4),
         S("car_blue", (0.12, 0.18, 0.28), (0.18, 0.25, 0.36), 14, 0.4),
         S("car_white", (0.62, 0.62, 0.60), (0.72, 0.72, 0.70), 14, 0.45)]
m_dumpster = S("dumpster", (0.10, 0.20, 0.14), (0.16, 0.28, 0.20), 12, 0.5)
m_bag = S("trash_bag", (0.02, 0.02, 0.02), (0.06, 0.06, 0.07), 10)
m_lamp = S("lamp_sodium", (1.0, 0.62, 0.22), (1.0, 0.72, 0.32), 4)
m_bulb_w = S("bulb_warm", (1.0, 0.85, 0.55), (1.0, 0.92, 0.70), 4)
m_neon_red = S("neon_red", (1.0, 0.12, 0.10), (1.0, 0.25, 0.18), 4)
m_neon_green = S("neon_green", (0.15, 1.0, 0.35), (0.30, 1.0, 0.45), 4)
m_neon_pink = S("neon_pink", (1.0, 0.30, 0.55), (1.0, 0.45, 0.65), 4)
m_xmas = [S("xmas_red", (1.0, 0.15, 0.10), base=4), S("xmas_yellow", (1.0, 0.80, 0.25), base=4),
          S("xmas_green", (0.20, 1.0, 0.30), base=4), S("xmas_blue", (0.25, 0.45, 1.0), base=4)]
m_flake = S("snowflake", (0.92, 0.94, 1.0), base=4)
m_sign_back = S("sign_back", (0.05, 0.05, 0.06), (0.10, 0.10, 0.11), 8, 0.4)

F_IMPACT, F_BOLD = font("impact.ttf"), font("arialbd.ttf")

def sign(name, text, bg, fg, aspect=0.25, fnt=None, size=0.17, border=None):
    c = Card(aspect, bg)
    if border:
        c.rect((0, 0), (0.97, aspect * 0.92), border)
        c.rect((0, 0), (0.94, aspect * 0.86), bg)
    c.text(text, (0, 0), size, fg, fnt or F_BOLD)
    return c.render(P(name), 512, grime=0.4)

m_sg_alim = sign("sign_alimentara", "GROCERY  24/7", (0.75, 0.72, 0.62), (0.55, 0.08, 0.06), 0.16, F_IMPACT, 0.11)
m_sg_amanet = sign("sign_amanet", "PAWN SHOP  -  JEWELRY", (0.08, 0.10, 0.25), (0.85, 0.70, 0.30), 0.16, F_IMPACT, 0.11)
m_sg_farm = sign("sign_farmacie", "PHARMACY", (0.88, 0.90, 0.88), (0.05, 0.45, 0.20), 0.20, F_BOLD, 0.15)
m_sg_statie = sign("sign_statie", "BUS STOP", (0.15, 0.30, 0.60), (0.95, 0.95, 0.95), 0.5, F_BOLD, 0.24, border=(0.9, 0.9, 0.9))
m_sg_second = sign("sign_second", "SECOND HAND CLOTHES", (0.55, 0.50, 0.42), (0.15, 0.12, 0.10), 0.16, F_IMPACT, 0.10)

# =====================================================================
# 2. "BUF": geometrie adunata direct in coordonatele lumii (rapid, cu UV in metri)
# =====================================================================
class Buf:
    """Un mesh = un material. tile = cati metri are o repetare a texturii (UV dupa pozitie);
    tile None = fiecare fata primeste toata imaginea (0..1) - pentru ferestre, semne."""
    def __init__(self, name, mat, tile=2.0):
        self.name, self.mat, self.tile = name, mat, tile
        self.v, self.f, self.uv = [], [], []

    def _w(self, p):
        return pg_tools.FRAME @ Vector(p)

    def face(self, pts, uvs=None, world=False):
        pts = [Vector(p) if world else self._w(p) for p in pts]
        if uvs is None:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            ax = max(range(3), key=lambda i: abs(n[i]))
            a, b = [(1, 2), (0, 2), (0, 1)][ax]
            t = self.tile or 1.0
            uvs = [(p[a] / t, p[b] / t) for p in pts]
        off = len(self.v)
        self.v.extend(tuple(p) for p in pts)
        self.f.append(tuple(range(off, off + len(pts))))
        self.uv.append(uvs)

    def quad(self, c, n, w, h, up=(0, 0, 1), full_uv=False):
        """Dreptunghi cu centrul c, normala n (spre privitor), latime w, inaltime h."""
        c, n, up = Vector(c), Vector(n).normalized(), Vector(up).normalized()
        r = up.cross(n).normalized()
        u = n.cross(r)
        p = [c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2]
        self.face(p, [(0, 0), (1, 0), (1, 1), (0, 1)] if full_uv else None)

    def hexa(self, c, full_uv=False):
        """8 colturi: 0..3 jos (in sens trigonometric privit de sus), 4..7 sus."""
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.face([c[i] for i in f], [(0, 0), (1, 0), (1, 1), (0, 1)] if full_uv else None)

    def box(self, size, loc, rz=0.0, full_uv=False):
        sx, sy, sz = (s / 2 for s in size)
        cs, sn = math.cos(rz), math.sin(rz)
        c = []
        for dz in (-sz, sz):
            for dx, dy in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
                c.append((loc[0] + dx * cs - dy * sn, loc[1] + dx * sn + dy * cs, loc[2] + dz))
        self.hexa(c, full_uv)

    def tube(self, a, b, r0, r1=None, n=6, caps=False):
        a, b = Vector(a), Vector(b)
        r1 = r0 if r1 is None else r1
        d = (b - a).normalized()
        t = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        e1 = d.cross(t).normalized()
        e2 = d.cross(e1)
        ring = lambda p, r: [p + (e1 * math.cos(2 * math.pi * k / n) + e2 * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
        A, B = ring(a, r0), ring(b, r1)
        for k in range(n):
            k2 = (k + 1) % n
            self.face([A[k], A[k2], B[k2], B[k]], [(k / n, 0), ((k + 1) / n, 0), ((k + 1) / n, 1), (k / n, 1)])
        if caps:
            self.face(list(reversed(A)), [(0.5, 0.5)] * n)
            self.face(B, [(0.5, 0.5)] * n)

    def lathe(self, c, prof, n=12):
        """Profil [(raza, z)] de jos in sus, rotit in jurul axei verticale prin c."""
        c = Vector(c)
        rings = [[c + Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for r, z in prof]
        for j in range(len(prof) - 1):
            for k in range(n):
                k2 = (k + 1) % n
                self.face([rings[j][k], rings[j][k2], rings[j + 1][k2], rings[j + 1][k]],
                          [(k / n, j / len(prof)), ((k + 1) / n, j / len(prof)), ((k + 1) / n, (j + 1) / len(prof)), (k / n, (j + 1) / len(prof))])

    def blob(self, c, r, sq=(1, 1, 0.5), n=8, m=5, jitter=0.15):
        """Sfera turtita si neregulata (gramezi de zapada, saci)."""
        c = Vector(c)
        rows = []
        for j in range(m + 1):
            phi = -math.pi / 2 + math.pi * j / m
            row = []
            for k in range(n):
                th = 2 * math.pi * k / n
                f = 1 + random.uniform(-jitter, jitter) if 0 < j < m else 1
                row.append(c + Vector((math.cos(phi) * math.cos(th) * r * sq[0] * f,
                                       math.cos(phi) * math.sin(th) * r * sq[1] * f, math.sin(phi) * r * sq[2])))
            rows.append(row)
        for j in range(m):
            for k in range(n):
                k2 = (k + 1) % n
                self.face([rows[j][k], rows[j][k2], rows[j + 1][k2], rows[j + 1][k]])

    def obj(self, smooth=False):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        lay = me.uv_layers.new()
        i = 0
        for poly, uvs in zip(me.polygons, self.uv):
            for li, uv in zip(poly.loop_indices, uvs):
                lay.data[li].uv = uv
        me.materials.append(self.mat)
        if smooth:                       # varfurile comune -> normale mediate -> umbrire neteda
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
            bm.to_mesh(me); bm.free()
            for poly in me.polygons:
                poly.use_smooth = True
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        return o

class mframe:
    def __init__(self, m):
        self.m = m
    def __enter__(self):
        self.old = pg_tools.FRAME
        pg_tools.FRAME = self.old @ self.m
    def __exit__(self, *a):
        pg_tools.FRAME = self.old

B = {}
SMOOTH = {"snow_piles", "trash_bags", "pines", "pine_snow", "trees", "roof_tin", "roof_ice", "dish", "back_kegs"}
def b(mat, tile=2.0, key=None):
    """Bufferul pentru un material (unul singur per obiect exportat)."""
    key = key or mat.name
    if key not in B:
        B[key] = Buf(key, mat, tile)
    return B[key]

def export(keys, name):
    objs = [B.pop(k).obj(smooth=k in SMOOTH) for k in keys if k in B]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

def text_mesh(body, size, loc, mat, key, rz=0.0, fnt=None, depth=0.03):
    """Litere 3D (neon): le facem cu text3d din pg_tools si le copiem in buffer."""
    grp = Group(key + "_tmp", mat)
    with frame(loc, math.degrees(rz)):
        o = grp.text3d(body, size, (0, 0, 0), font=fnt or F_BOLD, depth=depth)
    me = o.data
    buf = b(mat, None, key)
    for poly in me.polygons:
        buf.face([o.matrix_world @ me.vertices[i].co for i in poly.vertices], [(0.5, 0.5)] * len(poly.vertices), world=True)
    bpy.data.objects.remove(o)

def gl(p):
    return "glm::vec3(%.2ff, %.2ff, %.2ff)" % (p[0], p[2], -p[1])

LIGHTS = []          # (nume, pozitie Blender) - le tiparim pentru main.cpp

# =====================================================================
# 3. ACOPERISUL BARULUI: in doua ape, din tabla ondulata, cu zapada si turturi
# =====================================================================
RX0, RX1 = -0.55, 24.55             # cu streasina de 0.4 m
RY0, RY1, RMID = -0.55, 16.55, 8.0
EAVE, RIDGE = 3.6, 5.6
SLOPE = (RIDGE - EAVE) / (RMID - (-0.15))
def roof_z(y):
    return RIDGE - SLOPE * abs(y - RMID)

def corrugated_slope(y_eave, sign_):
    """O apa a acoperisului: unde mici pe X (tabla ondulata adevarata, nu doar textura)."""
    tin, soffit = b(m_tin, 2.0, "roof_tin"), b(m_wood_dark, 1.0, "roof_soffit")
    nx = 640
    for i in range(nx):
        x0 = RX0 + (RX1 - RX0) * i / nx
        x1 = RX0 + (RX1 - RX0) * (i + 1) / nx
        w0 = 0.018 * math.sin(2 * math.pi * x0 / 0.076)
        w1 = 0.018 * math.sin(2 * math.pi * x1 / 0.076)
        pe0, pe1 = (x0, y_eave, roof_z(y_eave) + w0), (x1, y_eave, roof_z(y_eave) + w1)
        pr0, pr1 = (x0, RMID, RIDGE + w0), (x1, RMID, RIDGE + w1)
        if sign_ < 0:   # apa din fata (y mic): normala spre -Y si in sus
            tin.face([pe0, pe1, pr1, pr0], [(x0 / 2, 0), (x1 / 2, 0), (x1 / 2, 4), (x0 / 2, 4)])
        else:
            tin.face([pe1, pe0, pr0, pr1], [(x1 / 2, 0), (x0 / 2, 0), (x0 / 2, 4), (x1 / 2, 4)])
    # dedesubt: scanduri (se vad de pe strada, sub streasina)
    d = -0.05
    pe0, pe1 = (RX0, y_eave, roof_z(y_eave) + d), (RX1, y_eave, roof_z(y_eave) + d)
    pr0, pr1 = (RX0, RMID, RIDGE + d), (RX1, RMID, RIDGE + d)
    if sign_ < 0:
        soffit.face([pe1, pe0, pr0, pr1])
    else:
        soffit.face([pe0, pe1, pr1, pr0])

corrugated_slope(RY0, -1)
corrugated_slope(RY1, +1)

# zapada pe acoperis: acopera partea de sus, cu marginea de jos neregulata
def roof_snow(y_eave, sign_):
    sn = b(m_snow, 3.0, "roof_snow")
    nx = 90
    xs = [RX0 + 0.1 + (RX1 - RX0 - 0.2) * i / nx for i in range(nx + 1)]
    cover = [0.62 + 0.22 * math.sin(x * 0.7) * math.sin(x * 0.23 + 1) + random.uniform(-0.05, 0.05) for x in xs]
    for i in range(nx):
        x0, x1 = xs[i], xs[i + 1]
        def p(x, c, lift):
            y = RMID + (y_eave - RMID) * c
            return (x, y, roof_z(y) + lift)
        top0, top1 = p(x0, 0.0, 0.06), p(x1, 0.0, 0.06)
        lo0, lo1 = p(x0, cover[i], 0.06), p(x1, cover[i + 1], 0.06)
        lb0, lb1 = p(x0, cover[i], 0.0), p(x1, cover[i + 1], 0.0)
        if sign_ < 0:
            sn.face([lo0, lo1, top1, top0])
            sn.face([lb0, lb1, lo1, lo0])                  # muchia groasa a zapezii
        else:
            sn.face([lo1, lo0, top0, top1])
            sn.face([lb1, lb0, lo0, lo1])

roof_snow(RY0, -1)
roof_snow(RY1, +1)
# coama: o tabla indoita peste varf, si zapada pe ea
cap = b(m_galv, 1.0, "roof_cap")
for s_ in (-1, 1):
    a0, a1 = (RX0, RMID, RIDGE + 0.09), (RX1, RMID, RIDGE + 0.09)
    e0, e1 = (RX0, RMID + s_ * 0.25, RIDGE + 0.09 - 0.25 * SLOPE), (RX1, RMID + s_ * 0.25, RIDGE + 0.09 - 0.25 * SLOPE)
    if s_ < 0:
        cap.face([e0, e1, a1, a0])
    else:
        cap.face([e1, e0, a0, a1])

# frontoanele (triunghiurile de caramida de la capete), cu UV ca peretii barului (4 m x 2 m)
br = b(m_brick, None, "roof_gable")
for x, s_ in ((-0.15, -1), (24.15, 1)):
    pts = [(x, -0.15, EAVE), (x, 16.15, EAVE), (x, RMID, RIDGE)]
    uvs = [((p[1]) / 4.0 * -s_, p[2] / 2.0 - 0.4) for p in pts]
    if s_ > 0:
        br.face(pts, uvs)
    else:
        br.face(list(reversed(pts)), list(reversed(uvs)))
    # un mic geam de pod (rotund) in fronton, intunecat
    b(m_win_dark, None, "roof_attic").quad((x + s_ * 0.02, RMID, 4.45), (s_, 0, 0), 0.6, 0.6, full_uv=True)
# scandurile de la capetele acoperisului (bordura) si streasina
fas = b(m_wood_dark, 1.0, "roof_fascia")
for y_e in (RY0, RY1):
    fas.box((RX1 - RX0, 0.04, 0.18), ((RX0 + RX1) / 2, y_e, roof_z(y_e) - 0.04))
for x in (RX0, RX1):
    for s_ in (-1, 1):
        y_e = RY0 if s_ < 0 else RY1
        L = math.hypot(RMID - y_e, RIDGE - roof_z(y_e))
        ang = math.atan2(RIDGE - roof_z(y_e), abs(RMID - y_e))
        with mframe(Matrix.Translation((x, (y_e + RMID) / 2, (roof_z(y_e) + RIDGE) / 2 - 0.04)) @ Matrix.Rotation(-s_ * ang, 4, "X")):
            fas.box((0.05, L, 0.18), (0, 0, 0))
# jgheaburi si burlane
gut = b(m_galv, 1.0, "roof_gutter")
for y_e in (RY0 - 0.06, RY1 + 0.06):
    gut.tube((RX0, y_e, EAVE - 0.18), (RX1, y_e, EAVE - 0.18), 0.06, n=8)
    for x in (RX0 + 0.3, RX1 - 0.3):
        gut.tube((x, y_e, EAVE - 0.2), (x, y_e, 0.15), 0.045, n=8)
        gut.tube((x, y_e, 0.15), (x, y_e - 0.25 * (1 if y_e < 8 else -1), 0.05), 0.045, n=8)

# turturi de gheata pe streasina din fata si din spate
ice = b(m_ice, None, "roof_ice")
for y_e in (RY0 - 0.06, RY1 + 0.06):
    x = RX0 + 0.2
    while x < RX1 - 0.2:
        L = random.uniform(0.05, 0.40) if random.random() < 0.7 else random.uniform(0.02, 0.08)
        ice.lathe((x, y_e, EAVE - 0.24 - L), [(0.0, 0.0), (0.018, L * 0.85), (0.03, L)], n=5)
        x += random.uniform(0.15, 0.45)

# cosul de fum (deasupra hotei din bucatarie) si fumul (din cod)
CH = (2.70, 15.00)
z_base = roof_z(CH[1]) - 0.2
b(m_brick, None, "chimney").face([(CH[0] - 0.35, CH[1] - 0.35, z_base), (CH[0] + 0.35, CH[1] - 0.35, z_base), (CH[0] + 0.35, CH[1] - 0.35, 5.2), (CH[0] - 0.35, CH[1] - 0.35, 5.2)],
                                  [(0, 0), (0.35, 0), (0.35, (5.2 - z_base) / 2), (0, (5.2 - z_base) / 2)])
chb = b(m_brick, None, "chimney")
for (p0, p1) in (((CH[0] + 0.35, CH[1] - 0.35), (CH[0] + 0.35, CH[1] + 0.35)), ((CH[0] + 0.35, CH[1] + 0.35), (CH[0] - 0.35, CH[1] + 0.35)),
                 ((CH[0] - 0.35, CH[1] + 0.35), (CH[0] - 0.35, CH[1] - 0.35))):
    chb.face([(p0[0], p0[1], z_base), (p1[0], p1[1], z_base), (p1[0], p1[1], 5.2), (p0[0], p0[1], 5.2)],
             [(0, 0), (0.35, 0), (0.35, (5.2 - z_base) / 2), (0, (5.2 - z_base) / 2)])
b(m_concrete, 1.0, "chimney_cap").box((0.85, 0.85, 0.08), (CH[0], CH[1], 5.24))
b(m_snow, 1.0, "roof_snow").box((0.80, 0.80, 0.06), (CH[0], CH[1], 5.31))
b(m_iron, 1.0, "chimney_pipe").tube((CH[0], CH[1], 5.28), (CH[0], CH[1], 5.55), 0.12, n=10)
SMOKE = (CH[0], CH[1], 5.6)

# antena TV veche pe coama si o antena de satelit ruginita
ant = b(m_iron, 1.0, "antenna")
AX = 12.0
ant.tube((AX, RMID, RIDGE), (AX, RMID, RIDGE + 2.6), 0.025, n=6)
for k, z in enumerate((RIDGE + 1.6, RIDGE + 2.0, RIDGE + 2.4)):
    w = 1.0 - 0.18 * k
    ant.tube((AX, RMID - w / 2, z), (AX, RMID + w / 2, z), 0.01, n=4)
    for j in range(5):
        yy = RMID - w / 2 + w * j / 4
        ant.tube((AX - 0.25, yy, z), (AX + 0.25, yy, z), 0.006, n=4)
for s_ in (-1, 1):                                              # firele de ancorare
    ant.tube((AX, RMID, RIDGE + 1.4), (AX + s_ * 1.5, RMID + s_ * 1.2, roof_z(RMID + s_ * 1.2) + 0.05), 0.004, n=3)
with frame((18.5, 12.5, roof_z(12.5))):
    dish = b(m_rust, None, "dish")
    dish.tube((0, 0, 0), (0, 0, 0.6), 0.03, n=6)
    with mframe(Matrix.Translation((0, 0.05, 0.75)) @ Matrix.Rotation(math.radians(-55), 4, "X")):
        dish.lathe((0, 0, 0), [(0.0, 0.0), (0.2, 0.02), (0.38, 0.09), (0.36, 0.10), (0.19, 0.035), (0.0, 0.015)], n=16)
        dish.tube((0, 0, 0.05), (0, -0.05, 0.45), 0.01, n=4)

# instalatia de Craciun pe streasina din fata (doua seturi: A = rosu+galben, B = verde+albastru)
xs = np.linspace(RX0 + 0.3, RX1 - 0.3, 110)
prev = None
for i, x in enumerate(xs):
    sag = 0.12 * abs(math.sin(i * math.pi / 6))                # ghirlanda: atarna intre carlige
    p = (x, RY0 - 0.08, EAVE - 0.28 - sag)
    if prev:
        b(m_wire, None, "xmas_wire").tube(prev, p, 0.004, n=3)
    prev = p
    col = i % 4
    buf = b(m_xmas[col], None, "xmas_%d" % col)
    buf.lathe((p[0], p[1], p[2] - 0.06), [(0.0, 0.0), (0.016, 0.015), (0.018, 0.04), (0.009, 0.06)], n=6)

# =====================================================================
# 4. FATADA BARULUI: firma mica "BAR" atarnata la colt, "OPEN" cu LED-uri deasupra usii,
#    lampa de deasupra usii, zapada la intrare
# =====================================================================
FY = -0.15                                                       # fata exterioara a peretelui
# --- firma "steag" (perpendiculara pe perete), atarnata de un brat de fier langa colt
BX, BZ = 0.35, 3.0                                               # x-ul bratului, inaltimea lui
br = b(m_iron, 1.0, "bar_sign_box")
br.box((0.06, 0.03, 0.40), (BX, FY - 0.015, BZ - 0.15))          # placa prinsa in perete
br.tube((BX, FY, BZ), (BX, FY - 1.05, BZ), 0.018, n=6)           # bratul
br.tube((BX, FY, BZ - 0.32), (BX, FY - 0.55, BZ), 0.012, n=6)    # proptea in diagonala
for yy in (FY - 0.32, FY - 0.88):                                # cele doua tije de care atarna
    br.tube((BX, yy, BZ), (BX, yy, BZ - 0.10), 0.008, n=4)
SY, SZ = FY - 0.60, BZ - 0.36                                    # centrul panoului
b(m_sign_back, 1.0, "bar_sign_box").box((0.05, 0.72, 0.50), (BX, SY, SZ))
for (sx, sy, sz, cx, cy, cz) in ((0.08, 0.78, 0.03, BX, SY, SZ + 0.265), (0.08, 0.78, 0.03, BX, SY, SZ - 0.265),
                                 (0.08, 0.03, 0.56, BX, SY - 0.375, SZ), (0.08, 0.03, 0.56, BX, SY + 0.375, SZ)):
    br.box((sx, sy, sz), (cx, cy, cz))                           # rama de fier a panoului
for s_ in (-1, 1):                                               # neonul "BAR" pe ambele fete
    text_mesh("BAR", 0.34, (BX + s_ * 0.045, SY, SZ - 0.02), m_neon_red, "glow_bar_neon", rz=s_ * R90, fnt=F_IMPACT, depth=0.015)

# --- "OPEN" din LED-uri (matrice de puncte 5x7, ca la firmele reale), deasupra usii (x 1..2, sus la 2.2)
OX, OZ = 1.5, 2.47
b(m_sign_back, 1.0, "bar_sign_box").box((0.86, 0.04, 0.30), (OX, FY - 0.02, OZ))
FONT5x7 = {
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
}
PITCH, LED = 0.026, 0.016                                        # distanta intre LED-uri, marimea unui LED
LY = FY - 0.045                                                  # LED-urile ies putin din panou
cols = 4 * 5 + 3                                                 # 4 litere + 3 coloane libere
led_r = b(m_neon_red, None, "glow_open")
for li, ch in enumerate("OPEN"):
    for r, row in enumerate(FONT5x7[ch]):
        for c_, bit in enumerate(row):
            if bit == "1":
                x = OX + (li * 6 + c_ - (cols - 1) / 2) * PITCH
                z = OZ + (3 - r) * PITCH
                led_r.box((LED, 0.01, LED), (x, LY, z))
# chenarul de LED-uri albastre: doua seturi care se aprind pe rand (animatie "fuga")
k = 0
W2, H2 = 0.39, 0.125
per = [(OX - W2 + t * 2 * W2 / 19, OZ + H2) for t in range(19)] + [(OX + W2, OZ + H2 - t * 2 * H2 / 6) for t in range(6)] + \
      [(OX + W2 - t * 2 * W2 / 19, OZ - H2) for t in range(19)] + [(OX - W2, OZ - H2 + t * 2 * H2 / 6) for t in range(6)]
for i, (x, z) in enumerate(per):
    b(m_xmas[3], None, "open_border_%s" % ("a" if i % 2 == 0 else "b")).box((LED, 0.01, LED), (x, LY, z))
LIGHTS.append(("open_sign", (OX, FY - 0.30, OZ)))

# lampa de perete deasupra usii (usa e la x 1 .. 2)
lmp = b(m_iron, 1.0, "door_lamp")
lmp.tube((1.5, FY, 3.15), (1.5, FY - 0.35, 3.15), 0.02, n=6)
lmp.lathe((1.5, FY - 0.40, 2.95), [(0.03, 0.18), (0.16, 0.06), (0.17, 0.04), (0.0, 0.05)], n=12)
b(m_bulb_w, None, "glow_door").lathe((1.5, FY - 0.40, 2.95), [(0.0, 0.0), (0.05, 0.03), (0.05, 0.08), (0.0, 0.1)], n=8)
LIGHTS.append(("bar_door", (1.5, FY - 0.45, 2.95)))
LIGHTS.append(("bar_sign", (BX, SY, SZ - 0.40)))
# un pres ud la intrare si zapada maturata in gramezi langa usa
b(m_tyre, 1.0, "door_mat").box((1.0, 0.6, 0.015), (1.5, -0.45, 0.007))
sn = b(m_snow_dirty, 3.0, "snow_piles")
for (x, y, r) in ((0.25, -0.5, 0.45), (2.8, -0.45, 0.4), (-0.6, -0.8, 0.55), (9.6, -0.35, 0.35), (16.2, -0.4, 0.4), (23.6, -0.4, 0.5)):
    sn.blob((x, y, 0.0), r, sq=(1.3, 0.8, 0.55), n=10, m=5, jitter=0.2)

# =====================================================================
# 5. TEREN: zapada, extinderea strazii si a trotuarelor
# =====================================================================
g_snow = b(m_snow, 6.0, "ground_snow")
GX0, GX1 = -90.0, 110.0
for (x0, x1, y0, y1) in ((GX0, GX1, 0.0, 90.0), (GX0, GX1, -90.0, -8.0)):
    g_snow.face([(x0, y0, -0.02), (x1, y0, -0.02), (x1, y1, -0.02), (x0, y1, -0.02)])
# strada: aceeasi textura si aceleasi UV ca bucata din bar.obj (u pe latime, v = 4 m pe x)
rd = b(m_road, None, "road_ext")
for (x0, x1) in ((GX0, -8.0), (32.0, GX1)):
    pts = [(x0, -6.0, -0.15), (x1, -6.0, -0.15), (x1, -2.0, -0.15), (x0, -2.0, -0.15)]
    rd.face(pts, [((p[1] + 6) / 4, -p[0] / 4 + 3.5) for p in pts])
# trotuarul de pe partea barului (extins) si trotuarul de vizavi
sw = b(m_concrete, 2.0, "sidewalks")
for (x0, x1) in ((GX0, -8.0), (32.0, GX1)):
    sw.box((x1 - x0, 2.0, 0.15), ((x0 + x1) / 2, -1.0, -0.075))
sw.box((GX1 - GX0, 2.0, 0.15), ((GX0 + GX1) / 2, -7.0, -0.075))
# zapada stransa pe marginea carosabilului (troiene de la plug)
for yb in (-2.25, -5.75):
    x = GX0 + 1
    while x < GX1 - 1:
        if not (-1.5 < x < 3.5 and yb > -3) and random.random() < 0.85:     # nu in fata usii barului
            sn.blob((x, yb, -0.15), random.uniform(0.35, 0.6), sq=(1.9, 0.75, 0.42), n=10, m=5, jitter=0.15)
        x += random.uniform(0.8, 1.6)
# urme de cauciucuri pe strada (fasii mai inchise de zapada topita) - doar pe extinderi, ca sa nu se suprapuna
slush = b(m_tyre, 4.0, "slush")
for (x0, x1) in ((GX0, -8.0), (32.0, GX1)):
    for yy in (-3.0, -3.6, -4.4, -5.0):
        slush.face([(x0, yy - 0.12, -0.148), (x1, yy - 0.12, -0.148), (x1, yy + 0.12, -0.148), (x0, yy + 0.12, -0.148)])

# =====================================================================
# 6. CLADIRI
# =====================================================================
def window(buf_lit_or_dark, c, n, w=1.1, h=1.4):
    buf_lit_or_dark.quad(c, n, w, h, full_uv=True)

def lit_choice(p):
    r = random.random()
    if r > p:
        return b(m_win_dark, None, "windows_dark")
    r = random.random()
    if r < 0.6:
        return b(m_win_warm, None, "glow_win_warm")
    if r < 0.85:
        return b(m_win_tv, None, "glow_win_tv")
    return b(m_win_neon, None, "glow_win_neon")

def building(x0, x1, floors, wall, front_y=-8.0, depth=10.0, fh=3.0, roof="flat", lit=0.3,
             win_w=1.1, gap=1.4, ground=None, balconies=False, face=+1):
    """Cladire simpla: cutie + ferestre pe fata + acoperis. face=+1: fata spre +Y (spre bar)."""
    H = floors * fh
    y_f = front_y
    y_b = front_y - face * depth
    yc = (y_f + y_b) / 2
    W = x1 - x0
    wl = b(wall, 4.0)
    wl.box((W, depth, H), ((x0 + x1) / 2, yc, H / 2))
    n = (0, face, 0)
    # ferestrele pe fiecare etaj (parterul e tratat separat daca are magazin)
    count = max(1, int((W - 0.6) // (win_w + gap)))
    step = W / count
    for fl in range(floors):
        if fl == 0 and ground:
            continue
        for i in range(count):
            cx = x0 + step * (i + 0.5)
            cz = fl * fh + fh * 0.55
            window(lit_choice(lit), (cx, y_f + face * 0.02, cz), n, win_w, 1.4)
            b(m_concrete, 1.0, "sills").box((win_w + 0.15, 0.12, 0.06), (cx, y_f + face * 0.06, cz - 0.74))
            b(m_snow, 1.0, "sill_snow").box((win_w + 0.1, 0.1, 0.04), (cx, y_f + face * 0.06, cz - 0.69))
            if balconies and fl > 0:
                # balcon inchis "cum a vrut fiecare": fiecare cu alta tamplarie
                bx = b(wall, 4.0)
                bx.box((step * 0.85, 1.1, 0.95), (cx, y_f + face * 0.55, fl * fh + 0.48))
                window(lit_choice(lit * 0.5), (cx, y_f + face * 1.11, fl * fh + 1.6), n, step * 0.8, 1.2)
                b(m_iron, 1.0, "balcony_frames").box((step * 0.85, 1.1, 0.05), (cx, y_f + face * 0.55, fl * fh + 2.2))
                b(m_snow, 1.0, "sill_snow").box((step * 0.85, 1.1, 0.06), (cx, y_f + face * 0.55, fl * fh + 2.25))
                if random.random() < 0.25:                      # antena de satelit pe balcon
                    b(m_galv, None, "dishes").lathe((cx + step * 0.3, y_f + face * 1.25, fl * fh + 1.9),
                                                     [(0.0, 0.0), (0.18, 0.05), (0.3, 0.14)], n=10)
                if random.random() < 0.3:                       # aparat de aer conditionat
                    b(m_galv, 1.0, "ac_units").box((0.8, 0.3, 0.55), (cx - step * 0.25, y_f + face * 1.26, fl * fh + 0.5))
    # acoperisul
    if roof == "flat":
        b(m_tar, 3.0, "roof_tar").box((W, depth, 0.05), ((x0 + x1) / 2, yc, H + 0.02))
        b(wall, 4.0).box((W + 0.1, 0.25, 0.5), ((x0 + x1) / 2, y_f, H + 0.25))       # aticul
        b(m_snow, 4.0, "roof_snow_town").box((W - 0.4, depth - 0.6, 0.12), ((x0 + x1) / 2, yc, H + 0.08))
    else:
        rh = depth * 0.35
        r = b(m_tiles_roof, 2.0, "roof_tiles")
        snw = b(m_snow, 3.0, "roof_snow_town")
        o = 0.4
        ya, yb2 = y_f + face * o, y_b - face * o
        ym = yc
        for (xa, xb) in ((x0 - o, x1 + o),):
            for (ye, lift, buf) in ((ya, 0.0, r), (yb2, 0.0, r), (ya, 0.08, snw), (yb2, 0.08, snw)):
                ze = H - o * rh / (depth / 2)
                pe0, pe1 = (xa, ye, ze + lift), (xb, ye, ze + lift)
                pr0, pr1 = (xa, ym, H + rh + lift), (xb, ym, H + rh + lift)
                if ye < ym:
                    buf.face([pe0, pe1, pr1, pr0])
                else:
                    buf.face([pe1, pe0, pr0, pr1])
        for xg, s_ in ((x0, -1), (x1, 1)):                     # frontoanele
            pts = [(xg, y_f if face > 0 else y_b, H), (xg, y_b if face > 0 else y_f, H), (xg, ym, H + rh)]
            if (pts[1][1] - pts[0][1]) * s_ < 0:
                pts.reverse()
            wl.face(pts)
    # burlan pe colt
    b(m_galv, 1.0, "gutters_town").tube((x1 - 0.2, y_f + face * 0.15, H), (x1 - 0.2, y_f + face * 0.15, 0.1), 0.05, n=6)
    return H

def shop(x0, x1, sign_mat, front_y=-8.0, lit=True, shutter=False, face=+1, glass=None):
    """Parter de magazin: vitrina (luminata sau cu oblonul tras), usa, firma deasupra."""
    W = x1 - x0
    n = (0, face, 0)
    yf = front_y + face * 0.03
    if shutter:
        b(m_shutter, None, "shutters").quad(((x0 + x1) / 2, yf, 1.35), n, W - 1.2, 2.5, full_uv=True)
        b(m_galv, 1.0, "shutter_boxes").box((W - 1.0, 0.25, 0.25), ((x0 + x1) / 2, front_y + face * 0.13, 2.72))
    else:
        mat = glass or (m_win_neon if lit else m_win_dark)
        key = ("glow_shop_" + mat.name) if lit else "windows_dark"
        b(mat, None, key).quad((x0 + W * 0.38, yf, 1.35), n, W * 0.6, 2.1, full_uv=True)
        b(m_iron, 1.0, "shop_doors").box((1.0, 0.08, 2.2), (x0 + W * 0.83, front_y + face * 0.04, 1.1))
        if lit:
            b(mat, None, key).quad((x0 + W * 0.83, front_y + face * 0.09, 1.3), n, 0.8, 1.2, full_uv=True)
    SW = W - 1.6
    b(sign_mat, None, "sign_" + sign_mat.name).quad(((x0 + x1) / 2, front_y + face * 0.12, 3.42), n, SW, SW * 0.16, full_uv=True)
    b(m_iron, 1.0, "sign_frames").box((SW + 0.1, 0.1, SW * 0.16 + 0.1), ((x0 + x1) / 2, front_y + face * 0.06, 3.42))
    # treapta de la intrare, cu zapada
    b(m_concrete, 1.0, "steps").box((1.4, 0.5, 0.15), (x0 + W * 0.83, front_y + face * 0.25, 0.075))

# --- rândul de vizavi (fata spre bar, +Y), de la stanga la dreapta
H_A = building(-36, -20, 4, m_panel, fh=2.8, lit=0.35, balconies=True)          # bloc cu 4 etaje
b(m_iron, 1.0, "shop_doors").box((1.6, 0.1, 2.3), (-28.0, -7.95, 1.15))         # scara blocului
b(m_bulb_w, None, "glow_door").box((0.3, 0.1, 0.12), (-28.0, -7.9, 2.5))
b(m_concrete, 1.0, "steps").box((2.6, 1.2, 0.12), (-28.0, -7.4, 2.4))           # copertina scarii
building(-18, -10, 1, m_plast_grey, fh=3.6, ground=True, lit=0.0)               # alimentara non-stop
shop(-18, -10, m_sg_alim, lit=True)
LIGHTS.append(("alimentara", (-14.0, -6.8, 2.0)))
building(-8, 0, 2, m_plast_green, fh=3.3, ground=True, roof="gable", lit=0.25)  # farmacia
shop(-8, 0, m_sg_farm, lit=False)
# crucea verde de neon, perpendiculara pe fatada (se vede din ambele parti ale strazii)
CROSS = (-0.6, -6.9, 3.6)
cr = b(m_neon_green, None, "cross")
cr.box((0.08, 0.55, 0.18), CROSS)
cr.box((0.08, 0.18, 0.55), CROSS)
b(m_sign_back, 1.0, "sign_frames").box((0.05, 0.62, 0.62), (CROSS[0], CROSS[1], CROSS[2]))
b(m_iron, 1.0, "sign_frames").tube((CROSS[0], -7.98, CROSS[2]), (CROSS[0], CROSS[1] + 0.31, CROSS[2]), 0.02, n=4)
LIGHTS.append(("cross", (CROSS[0], CROSS[1] + 0.5, CROSS[2])))
building(2, 10, 2, m_plast_ochre, fh=3.2, ground=True, roof="gable", lit=0.4)   # amanet + locuinta
shop(2, 10, m_sg_amanet, shutter=True)
# alee intre cladiri: un container de gunoi si saci
dmp = b(m_dumpster, 1.0)
dmp.box((1.9, 1.1, 1.2), (12.0, -10.5, 0.6))
dmp.box((1.95, 1.15, 0.06), (12.0, -10.5, 1.25))
for k in range(5):
    b(m_bag, None, "trash_bags").blob((11.0 + random.uniform(-0.5, 2.5), -9.2 + random.uniform(-0.4, 0.4), 0.0), 0.35, sq=(1, 1, 0.9), n=8, m=5, jitter=0.25)
building(14, 28, 3, m_plast_pink, fh=3.1, lit=0.45)                             # hotelul
b(m_iron, 1.0, "shop_doors").box((2.0, 0.1, 2.4), (21.0, -7.95, 1.2))
b(m_win_warm, None, "glow_win_warm").quad((21.0, -7.89, 1.25), (0, 1, 0), 1.7, 2.0, full_uv=True)
b(m_tin, 1.0, "awning").box((3.2, 1.4, 0.06), (21.0, -7.3, 2.7))
b(m_snow, 1.0, "sill_snow").box((3.1, 1.3, 0.08), (21.0, -7.3, 2.77))
# firma verticala "HOTEL" (neon roz, palpaie), prinsa perpendicular pe fatada
HOT = (15.0, -7.3)
b(m_sign_back, 1.0, "sign_frames").box((0.25, 0.9, 4.2), (HOT[0], HOT[1], 6.2))
for k, ch in enumerate("HOTEL"):
    for s_ in (-1, 1):
        text_mesh(ch, 0.62, (HOT[0] + s_ * 0.14, HOT[1], 7.8 - k * 0.78), m_neon_pink, "hotel", rz=s_ * R90, fnt=F_IMPACT, depth=0.02)
LIGHTS.append(("hotel", (HOT[0], HOT[1] + 0.5, 6.2)))
building(30, 38, 1, m_plast_grey, fh=3.6, ground=True, lit=0.0)                # second hand
shop(30, 38, m_sg_second, lit=False)
building(41, 49, 1, m_plast_ochre, fh=3.0, depth=8, roof="gable", lit=0.5)     # case vechi
building(52, 60, 1, m_plast_green, fh=3.0, depth=8, roof="gable", lit=0.3)
building(-48, -40, 1, m_plast_pink, fh=3.0, depth=8, roof="gable", lit=0.4)
building(-60, -51, 2, m_plast_ochre, fh=3.0, depth=9, roof="gable", lit=0.3)
# al doilea rand, mai departe: blocuri inalte (se vad peste case)
for (x0, x1, fl, y0) in ((-50, -26, 8, -26.0), (-14, 10, 10, -30.0), (24, 50, 8, -27.0), (60, 84, 6, -22.0), (-80, -62, 6, -20.0)):
    building(x0, x1, fl, m_panel, front_y=y0, depth=11, fh=2.8, lit=0.3, win_w=1.2, gap=1.2)

# --- partea barului: garaje la stanga, parcare si statie la dreapta, case in spate
for k in range(6):                                                              # sir de garaje
    gx = -31.0 + k * 3.1
    b(m_plast_grey, 4.0).box((3.0, 6.0, 2.5), (gx, 10.0, 1.25))
    b(m_garage, None, "garage_doors").quad((gx, 6.98, 1.05), (0, -1, 0), 2.5, 2.1, full_uv=True)
    b(m_tar, 3.0, "roof_tar").box((3.1, 6.2, 0.06), (gx, 10.0, 2.52))
    b(m_snow, 4.0, "roof_snow_town").box((2.9, 5.8, 0.15), (gx, 10.0, 2.6))
# gard de scanduri intre garaje si bar
fn = b(m_planks, 1.5, "fence")
for (x0, x1, y) in ((-34.0, -2.0, 0.6), (26.0, 44.0, 14.5), (-2.0, -2.0, 0.6)):
    if x1 - x0 < 1:
        continue
    fn.box((x1 - x0, 0.05, 1.8), ((x0 + x1) / 2, y, 0.9))
    for x in np.arange(x0, x1 + 0.01, 2.5):
        b(m_wood_dark, 1.0, "fence_posts").box((0.1, 0.1, 1.95), (x, y + 0.05, 0.97))
    b(m_snow, 1.0, "sill_snow").box((x1 - x0, 0.08, 0.05), ((x0 + x1) / 2, y, 1.82))
# parcarea din dreapta barului: asfalt si masini
b(m_concrete, 3.0, "parking").box((14.0, 12.0, 0.02), (33.0, 6.5, -0.01))

def car(x, y, rz, mat, snow=True, kind=0):
    """Masina veche, cutie (un fel de Dacie): caroserie, cabina, roti, faruri, zapada pe ea."""
    with frame((x, y, 0), rz):
        bd = b(mat, 1.0)
        L, W = 4.3, 1.65
        bd.box((L, W, 0.62), (0, 0, 0.62))
        cab = 0.0 if kind == 0 else -0.3
        c = [(-1.1 + cab, -W / 2 + 0.05, 0.93), (1.0 + cab, -W / 2 + 0.05, 0.93), (1.0 + cab, W / 2 - 0.05, 0.93), (-1.1 + cab, W / 2 - 0.05, 0.93),
             (-0.75 + cab, -W / 2 + 0.12, 1.42), (0.55 + cab, -W / 2 + 0.12, 1.42), (0.55 + cab, W / 2 - 0.12, 1.42), (-0.75 + cab, W / 2 - 0.12, 1.42)]
        bd.hexa(c)
        gw = b(m_glass_car, 1.0)
        for s_ in (-1, 1):                                                       # geamurile laterale
            gw.quad((-0.1 + cab, s_ * (W / 2 - 0.07), 1.17), (0, s_, 0), 1.5, 0.38)
        gw.quad((1.0 + cab - 0.21, 0, 1.17), (0.86, 0, 0.5), 1.25, 0.52, up=(-0.5, 0, 0.86))
        gw.quad((-1.1 + cab + 0.18, 0, 1.17), (-0.86, 0, 0.5), 1.25, 0.52, up=(0.5, 0, 0.86))
        for sx in (-1.35, 1.35):
            for s_ in (-1, 1):
                b(m_tyre, 1.0).tube((sx, s_ * (W / 2 - 0.12), 0.31), (sx, s_ * (W / 2 + 0.02), 0.31), 0.31, n=10, caps=True)
        b(m_galv, 1.0, "car_chrome").box((0.06, W, 0.12), (L / 2 + 0.02, 0, 0.42))
        b(m_galv, 1.0, "car_chrome").box((0.06, W, 0.12), (-L / 2 - 0.02, 0, 0.42))
        b(m_glass_car, 1.0).box((0.03, 0.3, 0.15), (L / 2 + 0.01, 0.55, 0.72))
        b(m_glass_car, 1.0).box((0.03, 0.3, 0.15), (L / 2 + 0.01, -0.55, 0.72))
        if snow:
            s = b(m_snow, 2.0, "car_snow")
            s.box((1.25, W - 0.3, 0.12), (-0.1 + cab, 0, 1.47))
            s.box((1.0, W - 0.1, 0.08), (1.6, 0, 0.96))
            s.box((0.7, W - 0.1, 0.08), (-1.75, 0, 0.96))

car(-5.5, -3.0, 0, m_car[0])                                                    # pe strada, langa farmacie
car(28.5, 3.5, 90, m_car[1])                                                    # in parcare
car(31.5, 3.8, 87, m_car[2], kind=1)
car(37.0, 9.0, 10, m_car[3])
car(46.0, -5.0, 180, m_car[2], snow=False)                                      # pe strada, a mers de curand

# statia de autobuz pe trotuarul barului
with frame((36.0, -1.2, 0)):
    st = b(m_iron, 1.0, "bus_stop")
    for sx in (-1.4, 1.4):
        for sy in (-0.6, 0.6):
            st.box((0.08, 0.08, 2.4), (sx, sy, 1.2))
    st.box((3.0, 1.4, 0.06), (0, 0, 2.42))
    b(m_snow, 1.0, "sill_snow").box((2.9, 1.3, 0.1), (0, 0, 2.5))
    b(m_glass_car, 1.0).box((2.8, 0.03, 1.8), (0, 0.6, 1.3))
    b(m_wood_dark, 1.0, "bench").box((2.2, 0.4, 0.06), (0, 0.35, 0.45))
    b(m_wood_dark, 1.0, "bench").box((2.2, 0.05, 0.4), (0, 0.55, 0.7))
    st.tube((-2.0, -0.4, 0), (-2.0, -0.4, 2.6), 0.04, n=6)
    b(m_sg_statie, None, "sign_statie").quad((-2.0, -0.45, 2.75), (0, -1, 0), 0.6, 0.3, full_uv=True)
    b(m_sg_statie, None, "sign_statie").quad((-2.0, -0.35, 2.75), (0, 1, 0), 0.6, 0.3, full_uv=True)
    b(m_galv, 1.0, "bins").lathe((2.0, -0.5, 0), [(0.0, 0.0), (0.22, 0.0), (0.25, 0.85), (0.0, 0.85)], n=10)

# =====================================================================
# 7. STALPI: felinare de beton (cu lumina) si stalpi de lemn cu fire
# =====================================================================
def street_lamp(x, y, facing):
    """Stalp de beton cu brat si cap de felinar cu sodiu. facing = +1/-1 (spre strada)."""
    pc = b(m_pole_conc, 1.0, "lamp_poles")
    pc.box((0.22, 0.22, 7.0), (x, y, 3.5))
    pc.box((0.16, 0.16, 0.6), (x, y, 7.3))
    arm = b(m_iron, 1.0, "lamp_arms")
    head = (x, y + facing * 1.6, 7.0)
    arm.tube((x, y, 6.8), (x, y + facing * 0.8, 7.2), 0.04, n=6)
    arm.tube((x, y + facing * 0.8, 7.2), head, 0.04, n=6)
    arm.box((0.35, 0.6, 0.15), (head[0], head[1], head[2] - 0.02))
    b(m_lamp, None, "glow_lamps").box((0.3, 0.5, 0.03), (head[0], head[1], head[2] - 0.11))
    b(m_snow, 1.0, "sill_snow").box((0.33, 0.55, 0.05), (head[0], head[1], head[2] + 0.07))
    return (head[0], head[1], head[2] - 0.3)

for x in (-22.0, 16.25, 30.0, 52.0):
    LIGHTS.append(("lamp", street_lamp(x, -1.75, -1)))
for x in (-6.0, 40.0):
    LIGHTS.append(("lamp", street_lamp(x, -6.3, +1)))

POLES = []
for x in np.arange(-70.0, 100.0, 19.0):
    lean = random.uniform(-0.05, 0.05)
    top = (x + lean * 9, -7.6, 9.0)
    pw = b(m_pole_wood, 1.0, "power_poles")
    pw.tube((x, -7.6, 0), top, 0.14, 0.11, n=8)
    pw.box((2.0, 0.12, 0.12), (top[0], top[1], 8.6))
    for dx in (-0.85, 0.0, 0.85):
        b(m_galv, 1.0, "insulators").lathe((top[0] + dx, top[1], 8.66), [(0.04, 0.0), (0.05, 0.05), (0.03, 0.12)], n=6)
    POLES.append(top)
# firele: lantisoare (catenara aproximata cu o parabola): z = z0 - sag * 4t(1-t)
for p0, p1 in zip(POLES, POLES[1:]):
    for dx in (-0.85, 0.0, 0.85):
        pts = []
        for k in range(13):
            t = k / 12
            pts.append((p0[0] + dx + (p1[0] - p0[0]) * t, -7.6, 8.78 - 0.55 * 4 * t * (1 - t)))
        for a_, b_ in zip(pts, pts[1:]):
            b(m_wire, None, "wires").tube(a_, b_, 0.008, n=3)
# bransamentul barului: un fir peste strada, de la stalp la fatada
pole = min(POLES, key=lambda p: abs(p[0] - 4.0))
pts = [(pole[0] + (4.0 - pole[0]) * t, pole[1] + (-0.2 - pole[1]) * t, (8.6 + (3.3 - 8.6) * t) - 0.9 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)]
for a_, b_ in zip(pts, pts[1:]):
    b(m_wire, None, "wires").tube(a_, b_, 0.008, n=3)

# =====================================================================
# 8. COPACI: goi (ramificare recursiva) si brazi cu zapada
# =====================================================================
def branch(buf, p, d, L, r, depth):
    """Ramura care se imparte in 2-3 ramuri mai mici, rotite si mai scurte (recursiv)."""
    q = p + d * L
    buf.tube(p, q, r, r * 0.7, n=5 if depth > 2 else 4)
    if depth == 0:
        return
    for k in range(random.choice((2, 2, 3))):
        ax = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.2, 0.2))).normalized()
        nd = (Matrix.Rotation(random.uniform(0.35, 0.75), 3, ax) @ d)
        nd.z = max(nd.z, 0.15)
        branch(buf, q, nd.normalized(), L * random.uniform(0.62, 0.78), r * 0.62, depth - 1)

def bare_tree(x, y, h=6.0):
    buf = b(m_bark, 1.0, "trees")
    branch(buf, Vector((x, y, 0)), Vector((random.uniform(-0.05, 0.05), random.uniform(-0.05, 0.05), 1)).normalized(), h * 0.35, 0.18, 5)

def pine(x, y, h=7.0):
    t = b(m_pine, 1.0, "pines")
    sn_ = b(m_snow, 2.0, "pine_snow")
    b(m_bark, 1.0, "trees").tube((x, y, 0), (x, y, h * 0.3), 0.15, 0.12, n=6)
    for k in range(5):
        z0 = h * (0.2 + 0.15 * k)
        r = h * 0.28 * (1 - 0.17 * k)
        t.lathe((x, y, z0), [(r, 0.0), (r * 0.6, h * 0.1), (0.02, h * 0.28)], n=10)
        sn_.lathe((x, y, z0 + 0.03), [(r * 0.75, h * 0.05), (r * 0.5, h * 0.11), (0.02, h * 0.285)], n=10)

for (x, y, h) in ((-6.0, 6.0, 6.5), (-14.0, 3.0, 5.5), (27.5, 13.0, 7.0), (44.0, 2.0, 6.0), (6.0, 22.0, 7.5),
                  (18.0, 26.0, 6.5), (-10.0, -12.5, 6.0), (38.5, -11.0, 5.5), (64.0, 4.0, 6.5)):
    bare_tree(x, y, h)
for (x, y, h) in ((-20.0, 20.0, 9), (-16.0, 25.0, 8), (-10.0, 30.0, 10), (30.0, 24.0, 9), (36.0, 30.0, 11), (50.0, 20.0, 8),
                  (0.0, 34.0, 9), (12.0, 38.0, 10), (24.0, 40.0, 8), (-30.0, 34.0, 10), (60.0, 32.0, 9), (-40.0, 18.0, 8)):
    pine(x, y, h)

# curtea din spatele barului: butoaie de bere goale, lazi, o gramada de lemne
for k in range(4):
    b(m_galv, 1.0, "back_kegs").lathe((6.0 + k * 0.5, 17.2 + (k % 2) * 0.2, 0), [(0.0, 0.0), (0.2, 0.0), (0.21, 0.3), (0.2, 0.6), (0.0, 0.6)], n=12)
for k in range(5):
    for j in range(4 - k % 2):
        b(m_bark, 1.0, "trees").tube((14.0 + j * 0.25 + (k % 2) * 0.12, 16.6, 0.12 + k * 0.22), (14.0 + j * 0.25 + (k % 2) * 0.12, 17.6, 0.12 + k * 0.22), 0.11, n=7, caps=True)
b(m_snow, 1.0, "sill_snow").box((1.1, 1.1, 0.08), (14.4, 17.1, 1.2))
dmp.box((1.9, 1.1, 1.2), (3.0, 17.4, 0.6))
dmp.box((1.95, 1.15, 0.06), (3.0, 17.4, 1.25))
b(m_snow, 1.0, "sill_snow").box((1.8, 1.0, 0.1), (3.0, 17.4, 1.33))

# =====================================================================
# 9. FULGII DE ZAPADA (un nor de fulgi, fara cei care ar cadea in bar)
# =====================================================================
fl = b(m_flake, None, "flakes")
SNOW_H = 14.0
count = 0
while count < 14000:
    x, y, z = random.uniform(-45, 70), random.uniform(-45, 40), random.uniform(0, SNOW_H)
    if -0.9 < x < 24.9 and -0.9 < y < 16.9:
        continue                                                # deasupra barului nu ninge (e acoperis)
    s = random.uniform(0.015, 0.03)
    off = len(fl.v)
    fl.v.extend((x + dx * s, y + dy * s, z + dz * s) for (dx, dy, dz) in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
    for (i, j) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        fl.f.append((off + i, off + j, off + 4)); fl.uv.append([(0.5, 0.5)] * 3)
        fl.f.append((off + j, off + i, off + 5)); fl.uv.append([(0.5, 0.5)] * 3)
    count += 1

# =====================================================================
# 10. CERUL (skybox): 6 imagini calculate din directia fiecarui pixel
# =====================================================================
def sky_color(d, moon_dir):
    """d = directii (N x 3, normalizate). Gradient de noapte + lumina orasului la orizont +
    nori subtiri + stele + luna (in directia luminii directionale din main.cpp)."""
    y = d[:, 1]
    top = np.array([0.005, 0.008, 0.025])
    hor = np.array([0.05, 0.055, 0.08])
    t = np.clip(y, 0, 1) ** 0.5
    col = hor * (1 - t[:, None]) + top * t[:, None]
    glow = np.exp(-np.clip(y, 0, None) * 9) * 0.10                   # lumina portocalie a orasului
    col += glow[:, None] * np.array([0.9, 0.5, 0.25])
    col = np.where((y < 0)[:, None], hor * 0.8, col)                   # sub orizont
    # nori: zgomot din directie (proiectie pe planul cerului)
    px = d[:, 0] / (np.abs(y) + 0.25)
    pz = d[:, 2] / (np.abs(y) + 0.25)
    cl = (np.sin(px * 3.1 + np.sin(pz * 2.3)) * np.sin(pz * 2.7 + 1.3 * np.sin(px * 1.7)) + 1) / 2
    cl = np.clip((cl - 0.55) * 2.5, 0, 1) * (y > 0.02)
    # stele: pixeli aleatori, mai multe sus
    star = (rng.random(len(y)) > 0.9985) & (y > 0.05)
    bright = rng.random(len(y)) ** 3
    col = np.where(star[:, None], col + (0.3 + 0.7 * bright)[:, None] * np.array([0.9, 0.92, 1.0]), col)
    col = col * (1 - 0.7 * cl[:, None]) + cl[:, None] * np.array([0.06, 0.06, 0.08])
    # luna: disc + halou
    cosang = d @ moon_dir
    ang = np.arccos(np.clip(cosang, -1, 1))
    disc = ang < 0.035
    halo = np.exp(-ang * 14) * 0.25
    col = col + halo[:, None] * np.array([0.6, 0.65, 0.8])
    craters = 0.85 + 0.15 * np.sin(d[:, 0] * 400) * np.sin(d[:, 1] * 370)
    col = np.where(disc[:, None], np.array([0.95, 0.95, 0.88]) * craters[:, None], col)
    return np.clip(col, 0, 1)

MOON = np.array([0.3, 0.7, 1.0]); MOON /= np.linalg.norm(MOON)       # = lightDir din main.cpp (OpenGL)
N = 512
ii, jj = np.mgrid[0:N, 0:N]
sc = 2 * (jj + 0.5) / N - 1                                           # coloana -> s
tc = 2 * (ii + 0.5) / N - 1                                           # randul (de sus) -> t
one = np.ones_like(sc)
FACES = {"px": (one, -tc, -sc), "nx": (-one, -tc, sc), "py": (sc, one, tc),
         "ny": (sc, -one, -tc), "pz": (sc, -tc, one), "nz": (-sc, -tc, -one)}
for name, (dx, dy, dz) in FACES.items():
    d = np.stack([dx, dy, dz], -1).reshape(-1, 3)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    img = sky_color(d, MOON).reshape(N, N, 3)
    save_png(np.flipud(img), P("sky_" + name))                          # save_png: randul 0 = jos

# =====================================================================
# 11. EXPORT
# =====================================================================
roof_keys = [k for k in B if k.startswith("roof_") or k in ("chimney", "chimney_cap", "chimney_pipe", "antenna", "dish", "xmas_wire",
                                                              "bar_sign_box", "door_lamp")]
export([k for k in roof_keys if k not in ("roof_tar", "roof_snow_town", "roof_tiles")], "roof")
export(["xmas_0", "xmas_1"], "roof_lights_a")
export(["xmas_2", "xmas_3"], "roof_lights_b")
export(["open_border_a"], "open_border_a")
export(["open_border_b"], "open_border_b")
export(["hotel"], "town_hotel")
export(["cross"], "town_cross")
export(["flakes"], "snow")
export([k for k in list(B) if k.startswith("glow_")], "town_glow")
export(list(B), "town")

for name, p in LIGHTS:
    print("LIGHT", name, gl(p))
print("SMOKE_GL =", gl(SMOKE))
print("DONE")
