# =====================================================================
#  make_coats.py - Cuierul-pom si stendul de haine de langa cabina de telefon
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_coats.py
#
#  Ce face (langa peretele de caramida din stanga, x = 0.15):
#   A. CUIERUL-POM, in coltul dintre peretele intrarii (y = 2.58) si cabina:
#      un stalp inalt de lemn, cu picioare in trepied si doua randuri de carlige.
#      Agatate: trei palarii obisnuite (fedora maro, fedora neagra, trilby gri),
#      o sapca neagra, un palton lung bej cu cordon, un fular gri, o umbrela.
#   B. STENDUL DE HAINE, dincolo de cabina: bara orizontala cromata pe doua
#      picioare cu rotile, 11 umerase - 3 goale, restul cu hainele clientilor:
#      geaca de piele, camasa gri, sacou negru, camasa in carouri gri, hanorac,
#      palton lung antracit, geaca maro de piele intoarsa, trenci bej.
#      Jos, o pereche de ghete maro.
#  Toate in culori inchise si sobre (negru, gri, maro, bej), ca restul barului.
#
#  Tehnici: piese de "strung" (lathe) pentru palarii si haine (sectiune eliptica,
#  ca sa para material moale), matrice de pozitionare (pg_tools.FRAME) pentru
#  palariile inclinate pe carlige, texturi generate (carouri, dungi).
#
#  Export: proiect/objects/coats/coats.obj (static, construit direct la locul lui)
# =====================================================================
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.append(os.path.dirname(__file__))
import pg_tools
from pg_tools import *

random.seed(21)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "coats")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

def pattern(name, fn, size=128):
    """Textura calculata pixel cu pixel (fn primeste coordonatele x, y ale pixelilor)."""
    y, x = np.mgrid[0:size, 0:size]
    return material(name, save_png(fn(x, y), P(name)))

def plaid(x, y):
    """Carouri de flanel: gri, cu benzi mai inchise orizontale si verticale (se aduna)."""
    bx = ((x // 12) % 3 == 0).astype(float)
    by = ((y // 12) % 3 == 0).astype(float)
    thin = (((x % 36) == 30) | ((y % 36) == 30)).astype(float)
    dark = 0.35 * bx + 0.35 * by
    rgb = np.zeros((*x.shape, 3))
    rgb[..., 0], rgb[..., 1], rgb[..., 2] = 0.30, 0.30, 0.31
    rgb *= (1 - dark)[..., None]
    rgb += 0.25 * thin[..., None] * np.array([0.45, 0.38, 0.28])
    return rgb

def stripes(x, y):
    """Fularul: dungi late, gri inchis si gri deschis."""
    s = ((y // 16) % 2).astype(float)[..., None]
    return s * np.array([0.10, 0.10, 0.11]) + (1 - s) * np.array([0.32, 0.31, 0.30])

# =====================================================================
# 2. MATERIALE
# =====================================================================
m_wood = solid("coat_wood", OUT, (0.16, 0.09, 0.04), (0.26, 0.15, 0.07), base=14, grime=0.2)
m_brass = solid("brass", OUT, (0.45, 0.33, 0.10), (0.70, 0.55, 0.22), base=16, grime=0.2)
m_chrome = solid("rack_chrome", OUT, (0.42, 0.43, 0.45), (0.72, 0.73, 0.75), base=20, grime=0.15)
m_rubber = solid("rubber", OUT, (0.02, 0.02, 0.02), (0.07, 0.07, 0.07), base=20)
m_felt_brown = solid("felt_brown", OUT, (0.22, 0.14, 0.08), (0.32, 0.21, 0.12), base=24)
m_felt_black = solid("felt_black", OUT, (0.03, 0.03, 0.03), (0.08, 0.08, 0.08), base=24)
m_felt_grey = solid("felt_grey", OUT, (0.10, 0.10, 0.11), (0.16, 0.16, 0.17), base=24)
m_cap = solid("cap_black", OUT, (0.03, 0.03, 0.03), (0.09, 0.09, 0.09), base=20, grime=0.25)
m_camel = solid("coat_camel", OUT, (0.40, 0.28, 0.15), (0.52, 0.38, 0.22), base=24, grime=0.15)
m_scarf = pattern("scarf_stripes", stripes)
m_shirt = solid("shirt_grey", OUT, (0.20, 0.20, 0.21), (0.27, 0.27, 0.28), base=30)
m_blazer = solid("wool_black", OUT, (0.04, 0.04, 0.04), (0.10, 0.10, 0.10), base=40)
m_charcoal = solid("wool_charcoal", OUT, (0.12, 0.12, 0.13), (0.19, 0.19, 0.20), base=40, grime=0.1)
m_suede = solid("suede_brown", OUT, (0.20, 0.13, 0.08), (0.30, 0.20, 0.12), base=40, grime=0.15)
m_umbrella = solid("umbrella_black", OUT, (0.02, 0.02, 0.03), (0.06, 0.06, 0.08), base=12)
m_leather = solid("leather_black", OUT, (0.03, 0.03, 0.03), (0.12, 0.11, 0.10), base=30, grime=0.2)
m_plaid = pattern("flannel_plaid", plaid)
m_hoodie = solid("hoodie_grey", OUT, (0.28, 0.28, 0.30), (0.38, 0.38, 0.40), base=30)
m_trench = solid("trench_beige", OUT, (0.52, 0.44, 0.30), (0.64, 0.56, 0.40), base=24, grime=0.1)
m_boots = solid("boots_brown", OUT, (0.22, 0.11, 0.04), (0.36, 0.20, 0.08), base=24, grime=0.3)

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

def lathe(group, prof, loc=(0, 0, 0), n=24, sy=1.0):
    """Profil [(raza, inaltime), ...] rotit in jurul axei Z (strung). sy < 1 turteste
    sectiunea pe Y (cerc -> elipsa): asa par hainele 'plate', agatate pe umeras.
    Profilul pleaca de pe axa, jos, si urca: fetele ies orientate spre exterior."""
    verts, faces = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((loc[0] + max(r, 0.0005) * math.cos(a),
                          loc[1] + sy * max(r, 0.0005) * math.sin(a), loc[2] + z))
    for j in range(len(prof) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return group._finish(_mesh("lathe", verts, faces))

class mframe:
    """Ca frame din pg_tools, dar cu o matrice oarecare (ex. palarie inclinata pe carlig)."""
    def __init__(self, m):
        self.m = m
    def __enter__(self):
        self.old = pg_tools.FRAME
        pg_tools.FRAME = self.old @ self.m
    def __exit__(self, *a):
        pg_tools.FRAME = self.old

# =====================================================================
# 3. PALARIILE (construite "in picioare": borul pe z = 0, calota in sus)
# =====================================================================
def fedora(felt, band, brim=0.155, crown_h=0.10, sy=0.85):
    """Palarie cu bor (fedora / trilby): calota cu adancitura sus, panglica la baza."""
    lathe(g(felt.name, felt),
          [(0, 0), (brim, 0.0), (brim + 0.007, 0.016), (brim - 0.005, 0.010), (0.088, 0.012),
           (0.090, crown_h), (0.072, crown_h + 0.03), (0.035, crown_h + 0.013), (0, crown_h + 0.018)], sy=sy)
    g(band.name, band).scaled_cyl(0.0915, 0.026, (0, 0, 0.026), (1, sy, 1))

def cap():
    cp = g("cap_black", m_cap)
    lathe(cp, [(0, 0), (0.090, 0.0), (0.090, 0.03), (0.075, 0.07), (0.040, 0.092), (0, 0.098)])
    cp.scaled_cyl(0.085, 0.008, (0, -0.085, 0.006), (0.85, 0.75, 1))                      # cozorocul
    cp.sphere(0.009, (0, 0, 0.098))                                                         # nasturele

# =====================================================================
# 4. CUIERUL-POM
# =====================================================================
SX, SY = 0.50, 3.13                 # unde sta (x langa perete, y intre intrare si cabina)
UP_Z, LOW_Z = 1.95, 1.62            # cele doua randuri de carlige
HOOK = 0.24                         # cat de departe ies carligele din stalp

def hook_end(a_deg, z):
    a = math.radians(a_deg)
    return Vector((SX + HOOK * math.cos(a), SY + HOOK * math.sin(a), z + 0.07))

def coat_stand():
    wd, br = g("coat_wood", m_wood), g("brass", m_brass)
    wd.cyl(0.028, 2.10, (SX, SY, 0.08 + 1.05), verts=16)                    # stalpul
    for k in range(3):                                                      # trepiedul
        a = math.radians(30 + 120 * k)
        foot = Vector((SX + 0.34 * math.cos(a), SY + 0.34 * math.sin(a), 0.02))
        wd.segment((SX, SY, 0.42), foot + Vector((0, 0, 0.02)), 0.022)
        g("rubber", m_rubber).sphere(0.028, foot, scale=(1, 1, 0.6))
    wd.cyl(0.045, 0.05, (SX, SY, 0.40))                                     # inelul de la picioare
    for z in (UP_Z - 0.02, LOW_Z - 0.02):
        br.cyl(0.036, 0.04, (SX, SY, z))                                    # manson de alama
    # carligele: 4 sus (pe diagonale), 3 jos; fiecare se curbeaza in sus si are o bila
    for a_deg, z in [(45, UP_Z), (135, UP_Z), (225, UP_Z), (315, UP_Z),
                     (165, LOW_Z), (240, LOW_Z), (300, LOW_Z)]:
        a = math.radians(a_deg)
        d = Vector((math.cos(a), math.sin(a), 0))
        p0 = Vector((SX, SY, z - 0.02))
        p1 = p0 + d * (HOOK * 0.75) + Vector((0, 0, 0.02))
        p2 = hook_end(a_deg, z)
        br.segment(p0, p1, 0.011)
        br.segment(p1, p2, 0.011)
        br.sphere(0.02, p2)
    # varful: o bila de lemn
    wd.sphere(0.045, (SX, SY, 2.20))

    # --- palariile pe carligele de sus, inclinate spre exterior
    hats = ((135, lambda: fedora(m_felt_brown, m_felt_black), 22),
            (225, lambda: fedora(m_felt_black, m_felt_grey, brim=0.14), 18),
            (315, lambda: fedora(m_felt_grey, m_felt_black, brim=0.12, crown_h=0.09), 15))
    for a_deg, maker, tilt in hats:
        e = hook_end(a_deg, UP_Z)
        m = (Matrix.Translation(e - Vector((0, 0, 0.075))) @ Matrix.Rotation(math.radians(a_deg), 4, "Z")
             @ Matrix.Rotation(math.radians(tilt), 4, "Y"))
        with mframe(m):
            maker()
    # --- sapca, jos, atarnata mai inclinat
    e = hook_end(240, LOW_Z)
    m = (Matrix.Translation(e - Vector((0, 0, 0.06))) @ Matrix.Rotation(math.radians(240), 4, "Z")
         @ Matrix.Rotation(math.radians(55), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Z"))
    with mframe(m):
        cap()

    # --- paltonul lung pe carligul de sus dinspre sala (45 grade)
    # il construim cu axa "plata" (Y local) pe directia carligului, fata in +Y local
    e = hook_end(45, UP_Z)
    m = Matrix.Translation(e + Vector((0, 0, 0.02))) @ Matrix.Rotation(math.radians(45 - 90), 4, "Z")
    with mframe(m):
        cm = g("coat_camel", m_camel)
        SYC = 0.42
        lathe(cm, [(0, -1.25), (0.25, -1.25), (0.235, -0.75), (0.205, -0.30), (0.215, -0.14),
                   (0.14, -0.06), (0.06, -0.03), (0, -0.03)], sy=SYC)
        cm.torus(0.075, 0.028, (0, 0, -0.05), scale=(1, 0.6, 1))           # gulerul
        for sx in (-1, 1):                                                  # manecile
            cm.segment((sx * 0.20, 0.0, -0.15), (sx * 0.235, 0.02, -0.80), 0.052)
            cm.box((0.11, 0.01, 0.07), (sx * 0.12, SYC * 0.225 + 0.002, -0.88))   # buzunare
        cm.scaled_cyl(0.222, 0.045, (0, 0, -0.55), (1, 0.45, 1))            # cordonul
        for z in (-0.30, -0.42, -0.66, -0.78):                              # nasturi
            g("felt_black", m_felt_black).sphere(0.014, (0.0, SYC * 0.212 + 0.004, z), scale=(1, 0.5, 1))

    # --- fularul gri, in dungi (doua capete care atarna)
    e = hook_end(300, LOW_Z)
    sc = g("scarf", m_scarf)
    d = Vector((math.cos(math.radians(300)), math.sin(math.radians(300)), 0))
    t = Vector((-d.y, d.x, 0))                                              # tangent la cerc
    for side, L in ((-1, 0.62), (1, 0.48)):
        top = e + t * side * 0.035 + Vector((0, 0, 0.01))
        sc.box((0.13, 0.012, L), top + Vector((0, 0, -L / 2)) + d * 0.005 * side,
               rot=(0, 0, math.radians(300 + 90)))
    sc.segment(e - t * 0.07, e + t * 0.07, 0.022)                           # partea de peste carlig

    # --- umbrela neagra, atarnata de maner
    e = hook_end(165, LOW_Z)
    d = Vector((math.cos(math.radians(165)), math.sin(math.radians(165)), 0))
    um = g("umbrella_black", m_umbrella)
    um.torus(0.035, 0.008, e + d * 0.035 + Vector((0, 0, -0.01)),
             rot=(R90, 0, math.radians(165)))                               # manerul in J
    shaft_top = e + d * 0.07 + Vector((0, 0, -0.03))
    um.cone(0.012, 0.055, 0.12, shaft_top + Vector((0, 0, -0.12)))
    um.cone(0.055, 0.01, 0.62, shaft_top + Vector((0, 0, -0.49)), rot=(math.pi, 0, 0))
    g("rack_chrome", m_chrome).segment(shaft_top + Vector((0, 0, -0.80)),
                                       shaft_top + Vector((0, 0, -0.87)), 0.004)

# =====================================================================
# 5. STENDUL DE HAINE
# =====================================================================
RX = 0.58                   # bara orizontala (in lungul peretelui, pe Y)
RY0, RY1 = 5.00, 6.25      # bara scurta, de 1.25 m
BAR_Z = 1.72

def hanger(empty):
    """Umeras de lemn in coordonatele lui: bara stendului trece prin (0, 0, 0)."""
    ch = g("rack_chrome", m_chrome)
    ch.torus(0.02, 0.003, (0, 0, 0.0), rot=(R90, 0, 0))                    # carligul, in jurul barei
    ch.segment((0, 0, -0.02), (0, 0, -0.065), 0.003, verts=6)
    wd = g("coat_wood", m_wood)
    for sx in (-1, 1):
        wd.segment((0, 0, -0.065), (sx * 0.21, 0, -0.12), 0.011, verts=10)
    if empty:
        ch.segment((-0.20, 0, -0.125), (0.20, 0, -0.125), 0.004, verts=6)  # bara de pantaloni

def garment(mat, L, W, sy, sleeve=0.55, sleeve_r=0.045, flare=1.0, hood=None):
    """O haina pe umeras: trup strunjit (sectiune eliptica), maneci atarnand pe laterale."""
    gr = g(mat.name, mat)
    h = W / 2
    lathe(gr, [(0, -L), (h * flare, -L), (h * (0.5 + 0.47 * flare) if flare > 1 else h * 0.97, -L * 0.5),
               (h, -0.17), (h * 0.9, -0.13), (0.07, -0.085), (0, -0.085)], sy=sy)
    if sleeve:
        for sx in (-1, 1):
            gr.segment((sx * h * 0.93, 0, -0.15), (sx * (h + 0.012), 0.008, -0.15 - sleeve), sleeve_r)
    if hood:
        g(hood.name, hood).sphere(0.10, (0, -sy * h - 0.02, -0.19), scale=(1, 0.55, 0.85))
    return gr

def clothes_rack():
    ch = g("rack_chrome", m_chrome)
    ch.segment((RX, RY0 - 0.02, BAR_Z), (RX, RY1 + 0.02, BAR_Z), 0.013)     # bara
    for y in (RY0, RY1):
        ch.segment((RX, y, 0.08), (RX, y, BAR_Z + 0.01), 0.016)             # picioarele
        ch.sphere(0.02, (RX, y, BAR_Z + 0.015))
        ch.segment((RX - 0.30, y, 0.07), (RX + 0.30, y, 0.07), 0.016)       # talpa
        for dx in (-0.29, 0.29):
            g("rubber", m_rubber).cyl(0.03, 0.022, (dx + RX, y, 0.035), rot=(R90, 0, 0))   # rotile
    ch.segment((RX, RY0, 0.25), (RX, RY1, 0.25), 0.009)                     # bara de jos

    # umerasele, de la capatul dinspre cabina spre tejghea: hainele inghesuite una
    # langa alta (la ~7.5 cm), iar umerasele goale impinse la capat, ca in realitate
    kinds = ["trench", "leather", "longcoat", "shirt", "hoodie", "blazer", "plaid", "suede",
             "longcoat", "leather", "hoodie", "shirt", "blazer"]
    ys = [RY0 + 0.10 + 0.075 * i for i in range(len(kinds))]
    kinds += [None, None, None]                          # umerasele goale
    ys += [ys[-1] + 0.10 + 0.03 * k for k in range(3)]
    for y, kind in zip(ys, kinds):
        with frame((RX, y + random.uniform(-0.01, 0.01), BAR_Z), random.uniform(-9, 9)):
            hanger(kind is None)
            # pe un stend adevarat hainele sunt strivite una de alta: le turtim
            # pe Y local (grosimea) la 55%, cu tot cu nasturi si maneci
            with mframe(Matrix.Diagonal((1.0, 0.55, 1.0, 1.0))):
                if kind == "leather":                       # geaca de piele scurta, cu fermoar
                    garment(m_leather, 0.60, 0.46, 0.26, sleeve=0.58, sleeve_r=0.05)
                    g("rack_chrome", m_chrome).box((0.008, 0.006, 0.45), (0.025, 0.26 * 0.23 + 0.002, -0.36))
                elif kind == "shirt":                       # camasa gri, maneci lungi
                    garment(m_shirt, 0.72, 0.44, 0.20, sleeve=0.60, sleeve_r=0.04)
                elif kind == "blazer":                      # sacou negru
                    garment(m_blazer, 0.74, 0.48, 0.28, sleeve=0.60, sleeve_r=0.05)
                    for z in (-0.42, -0.52):
                        g(m_felt_grey.name, m_felt_grey).sphere(0.011, (0.0, 0.28 * 0.235 + 0.003, z))
                elif kind == "plaid":
                    garment(m_plaid, 0.72, 0.46, 0.20, sleeve=0.60, sleeve_r=0.042)
                elif kind == "hoodie":
                    garment(m_hoodie, 0.66, 0.48, 0.26, sleeve=0.58, sleeve_r=0.055, hood=m_hoodie)
                    g(m_hoodie.name, m_hoodie).box((0.26, 0.02, 0.15), (0, 0.26 * 0.24 + 0.004, -0.52))
                    for sx in (-1, 1):                                         # snururile
                        g(m_felt_black.name, m_felt_black).segment((sx * 0.03, 0.26 * 0.08 + 0.01, -0.10),
                                                         (sx * 0.035, 0.26 * 0.12 + 0.012, -0.34), 0.004, verts=6)
                elif kind == "longcoat":                    # palton lung antracit
                    garment(m_charcoal, 1.05, 0.50, 0.30, sleeve=0.62, sleeve_r=0.053)
                    for z in (-0.30, -0.45, -0.60):
                        g(m_felt_black.name, m_felt_black).sphere(0.013, (0.0, 0.30 * 0.24 + 0.003, z))
                elif kind == "suede":                       # geaca maro, piele intoarsa
                    garment(m_suede, 0.60, 0.46, 0.25, sleeve=0.57, sleeve_r=0.05)
                elif kind == "trench":                      # trenci lung cu cordon
                    garment(m_trench, 1.08, 0.50, 0.28, sleeve=0.62, sleeve_r=0.052)
                    g(m_trench.name, m_trench).scaled_cyl(0.255, 0.05, (0, 0, -0.50), (1, 0.30, 1))

    # o pereche de ghete maro sub haine
    bt = g("boots_brown", m_boots)
    for k, (bx, by, ang) in enumerate(((RX + 0.05, 5.40, 0.2), (RX + 0.02, 5.58, -0.1))):
        with frame((bx, by, 0), math.degrees(ang) + 90):
            bt.box((0.08, 0.26, 0.07), (0, -0.04, 0.045))                  # talpa + varful
            bt.cone(0.04, 0.0, 0.08, (0, -0.19, 0.035), rot=(R90, 0, 0), scale=(1, 0.7, 1))
            bt.box((0.07, 0.07, 0.035), (0, 0.06, 0.018))                  # tocul
            bt.scaled_cyl(0.055, 0.30, (0, 0.04, 0.22), (0.85, 1.0, 1))    # carambul

coat_stand()
clothes_rack()

objs = [grp.join() for grp in G.values()]
export_obj(objs, os.path.join(OUT, "coats.obj"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "coats.blend"))
print("DONE")
