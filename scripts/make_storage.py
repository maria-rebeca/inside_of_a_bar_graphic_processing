# =====================================================================
#  make_storage.py - Magazia (in spatele holului, intre bucatarie si baia femeilor)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_storage.py
#
#  Camera (din bar.blend): x 6 .. 10, y 13 .. 16, beton pe jos.
#  Interior util: x 6.075 .. 9.925, y 13.075 .. 15.85. Usa: golul din peretele holului
#  (y = 13) la x 7.05 .. 7.95, inalt de 2.1 m - aceeasi marime ca la bai.
#
#  Ce e inauntru: un raft industrial ruginit plin, butoaie de bere, saci pe un palet
#  (unul rupt, cu faina varsata pe jos), lazi de sticle, scaune vechi stivuite,
#  ustensile de curatenie, boilerul, o scara, o capcana de soareci si gaura soricelului
#  in perete. Un bec gol atarna din tavan si se leagana usor.
#
#  Export in proiect/objects/storage/:
#    storage.obj           - tot ce e static
#    storage_door.obj      - usa "STAFF ONLY" (originea in BALAMA, foaia spre +X, ca la bai)
#    mouse_body.obj        - soricelul (originea pe podea, sub mijlocul lui; botul spre +X)
#    mouse_tail.obj        - coada (originea la baza cozii; se misca din cod)
#    storage_bulb.obj      - cablul si dulia becului (originea in tavan, punctul de agatare)
#    storage_bulb_glow.obj - becul (emisiv), cu aceeasi origine
# =====================================================================
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.append(os.path.dirname(__file__))
import pg_tools
from pg_tools import *

random.seed(23)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "storage")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

# =====================================================================
# 1. SEMNUL DE PE USA (desenat 2D cu Card, ca semnele de la bai)
# =====================================================================
F_IMPACT, F_BOLD = font("impact.ttf"), font("arialbd.ttf")
c = Card(0.45, (0.12, 0.11, 0.10))
c.rect((0, 0), (0.96, 0.41), (0.75, 0.68, 0.50))
c.rect((0, 0), (0.92, 0.37), (0.12, 0.11, 0.10))
c.text("STAFF ONLY", (0, 0.0), 0.20, (0.85, 0.80, 0.70), F_IMPACT)
m_sign = c.render(P("sign_staff_only"), 512, grime=0.45)

# =====================================================================
# 2. TEXTURI SI MATERIALE
# =====================================================================
def tex(name, rgb):
    return material(name, save_png(np.clip(rgb, 0, 1), P(name)))

def S(name, a, b=None, base=8, grime=0.3):
    return solid(name, OUT, a, b, base=base, grime=grime)

def rusty(size=256):
    """Metal vopsit gri, cu rugina care iese prin vopsea."""
    rgb = mix((0.20, 0.22, 0.22), (0.32, 0.33, 0.32), noise(size, base=10))
    r = np.clip((noise(size, base=7) - 0.55) * 4, 0, 1)
    rust = mix((0.30, 0.12, 0.04), (0.50, 0.25, 0.08), noise(size, base=30))
    return dirt(rgb * (1 - r[..., None]) + rust * r[..., None], 0.4)

def burlap(c, size=128):
    y, x = np.mgrid[0:size, 0:size]
    weave = 0.75 + 0.25 * ((np.sin(x * 1.6) * np.sin(y * 1.6)) > 0)
    return dirt(np.array(c) * weave[..., None] * (0.85 + 0.3 * noise(size, base=10))[..., None], 0.4)

def planks(size=256):
    """Scanduri de lemn vechi pentru lazi si palet."""
    u = np.linspace(0, 1, size)[None, :].repeat(size, 0)
    grain = 0.5 + 0.5 * np.sin(u * 80 + 5 * noise(size, base=5))
    return dirt(mix((0.30, 0.22, 0.12), (0.45, 0.34, 0.20), grain * 0.5 + 0.5 * noise(size, base=16)), 0.45)

def fur(size=128):
    """Blana de soarece: gri-maroniu, fire fine."""
    rgb = mix((0.22, 0.19, 0.16), (0.36, 0.32, 0.27), noise(size, base=40))
    return rgb * (0.85 + 0.3 * rng.random((size, size)))[..., None]

m_rust = tex("rusty_metal", rusty())
m_wood = tex("crate_wood", planks())
m_sack_a = tex("sack_flour", burlap((0.72, 0.68, 0.58)))
m_sack_b = tex("sack_potato", burlap((0.42, 0.32, 0.20)))
m_sack_c = tex("sack_coffee", burlap((0.30, 0.22, 0.14)))
m_fur = tex("mouse_fur", fur())
m_card = S("cardboard", (0.40, 0.29, 0.16), (0.52, 0.39, 0.23), 14, 0.45)
m_card2 = S("cardboard_dark", (0.30, 0.21, 0.12), (0.40, 0.30, 0.18), 14, 0.45)
m_keg = S("keg_steel", (0.38, 0.39, 0.40), (0.58, 0.59, 0.60), 14, 0.45)
m_crate = S("crate_plastic", (0.10, 0.12, 0.10), (0.16, 0.18, 0.15), 10, 0.4)
m_beer = S("beer_bottle", (0.14, 0.06, 0.01), (0.25, 0.12, 0.03), 6)
m_green = S("bottle_green", (0.03, 0.12, 0.05), (0.06, 0.20, 0.09), 6)
m_flour = S("flour", (0.82, 0.80, 0.74), (0.90, 0.88, 0.82), 12, 0.15)
m_paper = S("toilet_paper", (0.78, 0.77, 0.72), (0.86, 0.85, 0.80), 10, 0.2)
m_plastic = S("plastic_wrap", (0.55, 0.56, 0.56), (0.68, 0.69, 0.68), 8, 0.2)
m_canister = S("canister_blue", (0.08, 0.14, 0.25), (0.12, 0.20, 0.32), 8, 0.4)
m_canister2 = S("canister_white", (0.62, 0.62, 0.58), (0.72, 0.72, 0.68), 8, 0.45)
m_black = S("black_plastic", (0.03, 0.03, 0.03), (0.07, 0.07, 0.07), 8, 0.3)
m_iron = S("cast_iron", (0.05, 0.05, 0.05), (0.12, 0.11, 0.10), 12, 0.4)
m_chair = S("old_chair", (0.12, 0.07, 0.04), (0.22, 0.14, 0.08), 14, 0.4)
m_seat = S("stool_seat", (0.10, 0.03, 0.03), (0.18, 0.06, 0.05), 14, 0.5)
m_chrome = S("dull_chrome", (0.38, 0.38, 0.38), (0.55, 0.55, 0.55), 10, 0.45)
m_boiler = S("boiler_white", (0.60, 0.60, 0.56), (0.70, 0.70, 0.66), 10, 0.55)
m_copper = S("copper_pipe", (0.35, 0.18, 0.08), (0.50, 0.28, 0.12), 10, 0.4)
m_hole = S("mouse_hole", (0.01, 0.01, 0.01), (0.03, 0.02, 0.02), 6)
m_cheese = S("cheese", (0.75, 0.58, 0.18), (0.85, 0.68, 0.25), 6)
m_trap = S("trap_wood", (0.58, 0.46, 0.28), (0.68, 0.55, 0.35), 10, 0.3)
m_pink = S("mouse_pink", (0.55, 0.38, 0.36), (0.62, 0.44, 0.42), 6)
m_eye = S("mouse_eye", (0.01, 0.01, 0.01), (0.02, 0.02, 0.02), 4)
m_door = S("storage_door", (0.16, 0.17, 0.16), (0.25, 0.26, 0.24), 8, 0.55)
m_steel = S("door_steel", (0.40, 0.40, 0.40), (0.55, 0.55, 0.55), 8, 0.4)
m_cord = S("bulb_cord", (0.03, 0.03, 0.03), (0.06, 0.06, 0.06), 4)
m_bulb = S("bulb_glow", (1.0, 0.80, 0.45), (1.0, 0.88, 0.60), 4)
m_dust = S("dust", (0.25, 0.24, 0.22), (0.32, 0.31, 0.28), 10, 0.3)
m_bucket = S("bucket_grey", (0.22, 0.23, 0.23), (0.30, 0.31, 0.30), 10, 0.5)
m_mop = S("mop_head", (0.50, 0.47, 0.40), (0.60, 0.57, 0.50), 20, 0.5)

# =====================================================================
# 3. UNELTE (aceleasi ca in make_kitchen.py)
# =====================================================================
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
def g(mat, name=None, keep_uv=False):
    name = name or mat.name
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
    verts, faces = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((max(r, 0.0003) * math.cos(a), max(r, 0.0003) * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o = _mesh("lathe", verts, faces)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    bm.to_mesh(o.data); bm.free()
    return group._finish(o)

def export(groups, name):
    objs = [grp.join() for grp in groups]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

def gl(p):
    return "glm::vec3(%.3ff, %.3ff, %.3ff)" % (p[0], p[2], -p[1])

def bottle(mat, x, y, z, h=0.24, r=0.03):
    with frame((x, y, z)):
        lathe(g(mat), [(0, 0), (r, 0.0), (r, h * 0.62), (r * 0.38, h * 0.82), (r * 0.35, h), (0, h)], n=12)

def sack(mat, loc, rz=0.0, size=(0.55, 0.38, 0.22)):
    """Sac culcat: o 'perna' (sfera turtita) + gura legata la un capat."""
    with frame(loc, rz):
        g(mat).sphere(0.5, (0, 0, size[2] / 2), scale=size)
        g(mat).cone(0.06, 0.02, 0.08, (size[0] / 2 + 0.01, 0, size[2] * 0.5), rot=(0, R90, 0), verts=10)

def keg(loc, lying=False, rz=0.0):
    """Butoi de bere de inox (keg): corp cu doua nervuri, capat cu valva."""
    m = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    if lying:
        m = m @ Matrix.Translation((0, 0, 0.20)) @ Matrix.Rotation(R90, 4, "Y") @ Matrix.Translation((0, 0, -0.30))
    with mframe(m):
        lathe(g(m_keg), [(0, 0), (0.17, 0), (0.19, 0.03), (0.19, 0.14), (0.20, 0.15), (0.19, 0.16), (0.19, 0.44),
                         (0.20, 0.45), (0.19, 0.46), (0.19, 0.57), (0.17, 0.60), (0, 0.60)], n=28)
        g(m_keg).cyl(0.035, 0.04, (0, 0, 0.62), verts=12)
        for s in (-1, 1):
            g(m_keg).box((0.08, 0.02, 0.05), (s * 0.12, 0, 0.62))

# =====================================================================
# 4. RAFTUL INDUSTRIAL (peretele din spate, x 6.20 .. 8.00)
# =====================================================================
SH_X, SH_Y, SH_L, SH_D, SH_H = 7.10, 15.52, 1.80, 0.58, 2.40
LEVELS = [0.12, 0.70, 1.28, 1.86, 2.36]
with frame((SH_X, SH_Y, 0)):
    for sx in (-1, 1):
        for sy in (-1, 1):
            g(m_rust).box((0.05, 0.05, SH_H), (sx * (SH_L / 2 - 0.025), sy * (SH_D / 2 - 0.025), SH_H / 2))
    for z in LEVELS:
        g(m_wood).box((SH_L - 0.02, SH_D - 0.02, 0.025), (0, 0, z))           # polita din scanduri
        for sy in (-1, 1):
            g(m_rust).box((SH_L, 0.04, 0.05), (0, sy * (SH_D / 2 - 0.02), z - 0.03))
    for sx in (-1, 1):                                                          # contravantuirea in X din spate
        g(m_rust).segment((sx * 0.85, SH_D / 2 - 0.02, 0.12), (-sx * 0.85, SH_D / 2 - 0.02, 1.28), 0.008, verts=6)
    # pe polite
    for li, z in enumerate(LEVELS[:-1] + [LEVELS[-1]]):
        z0 = z + 0.0125
        x = -SH_L / 2 + 0.06
        while x < SH_L / 2 - 0.12:
            r = random.random()
            if li == 0:                                                         # jos: canistre de detergent
                cm = m_canister if random.random() < 0.5 else m_canister2
                g(cm).box((0.20, 0.30, 0.32), (x + 0.10, -0.05, z0 + 0.16))
                g(cm).cyl(0.03, 0.05, (x + 0.15, -0.12, z0 + 0.34), verts=10)
                g(cm).box((0.04, 0.12, 0.04), (x + 0.04, -0.05, z0 + 0.34))
                x += 0.24
            elif li == 1:                                                       # baxuri de hartie igienica
                for i in range(3):
                    for j in range(2):
                        for k in range(2):
                            g(m_paper).cyl(0.05, 0.11, (x + 0.05 + i * 0.1, -0.15 + j * 0.1, z0 + 0.055 + k * 0.11), verts=12)
                g(m_plastic).box((0.30, 0.20, 0.004), (x + 0.15, -0.10, z0 + 0.225))
                x += 0.34
            elif li in (2, 3):                                                  # cutii de carton
                bw = random.uniform(0.25, 0.42)
                bh = random.uniform(0.18, 0.45)
                mc = m_card if random.random() < 0.6 else m_card2
                g(mc).box((bw, random.uniform(0.35, 0.50), bh), (x + bw / 2, 0.0, z0 + bh / 2), rot=(0, 0, random.uniform(-0.08, 0.08)))
                if random.random() < 0.3:                                       # cutie deschisa: capacele ridicate
                    g(mc).box((bw, 0.004, 0.14), (x + bw / 2, -0.22, z0 + bh + 0.06), rot=(0.5, 0, 0))
                x += bw + 0.03
            else:                                                               # sus: o lada de lemn si un teanc de tavi
                g(m_wood).box((0.60, 0.40, 0.03), (x + 0.30, 0, z0 + 0.015))
                x += 0.70
# cutii mai mari pe jos, langa raft
for (bx, by, bz, w_, d_, h_, rz) in ((8.20, 15.55, 0.0, 0.45, 0.40, 0.40, 0.1), (8.22, 15.52, 0.40, 0.38, 0.34, 0.30, -0.15)):
    g(m_card).box((w_, d_, h_), (bx, by, bz + h_ / 2), rot=(0, 0, rz))

# =====================================================================
# 5. BUTOAIELE DE BERE (coltul din dreapta-spate)
# =====================================================================
for i, kx in enumerate((8.75, 9.18, 9.61)):
    for j, ky in enumerate((15.62, 15.20)):
        keg((kx, ky, 0), rz=random.uniform(0, 360))
keg((8.97, 15.40, 0.60), lying=True, rz=90)
keg((9.40, 15.40, 0.60), lying=True, rz=88)

# =====================================================================
# 6. SACII PE PALET (peretele din dreapta) - unul e rupt si faina s-a varsat
# =====================================================================
PAL = (9.45, 14.30)
with frame((PAL[0], PAL[1], 0), 90):
    for k in range(5):
        g(m_wood).box((0.10, 0.80, 0.02), (-0.50 + k * 0.25, 0, 0.13))
    for k in range(3):
        g(m_wood).box((1.10, 0.09, 0.10), (0, -0.36 + k * 0.36, 0.06))
    mats = [m_sack_a, m_sack_b, m_sack_c]
    for layer in range(3):
        for k in range(2):
            rot = 0 if layer % 2 == 0 else 90
            if layer % 2 == 0:
                loc = (-0.26 + 0.52 * k, 0, 0.14 + layer * 0.21)
            else:
                loc = (0, -0.20 + 0.40 * k, 0.14 + layer * 0.21)
            sack(mats[(layer + k) % 3], loc, rz=rot + random.uniform(-6, 6), size=(0.55, 0.38, 0.22) if rot == 0 else (0.55, 0.38, 0.22))
# sacul rupt, cazut pe jos langa palet, cu faina varsata (pe aici trece soricelul)
with frame((8.85, 13.95, 0), 25):
    g(m_sack_a).sphere(0.5, (0, 0, 0.09), scale=(0.55, 0.36, 0.18))
    g(m_hole, "tear").blob((-0.18, -0.05, 0.17), 0.06, rot=(0, -0.6, 0), wobble=0.6)
for k in range(7):
    a = random.uniform(-0.7, 0.7)
    d = random.uniform(0.15, 0.55)
    g(m_flour).blob((8.85 - d * math.cos(a), 13.95 - d * math.sin(a) * 0.6, 0.003 + k * 0.0003), random.uniform(0.06, 0.16), wobble=0.7)

# =====================================================================
# 7. LAZILE DE STICLE SI SCAUNELE VECHI (peretele din stanga)
# =====================================================================
for col, cy in enumerate((14.15, 14.50)):
    for k in range(4 - col):
        z0 = k * 0.29
        rz = random.uniform(-0.05, 0.05)
        with frame((6.33, cy, z0), math.degrees(rz)):
            g(m_crate).box((0.40, 0.30, 0.27), (0, 0, 0.135))
            for s in (-1, 1):
                g(m_hole, "crate_holes").box((0.10, 0.004, 0.04), (s * 0.10, -0.152, 0.22))
            if k == 3 - col:                                                    # sticle goale in lada de sus
                for i in range(4):
                    for j in range(3):
                        if random.random() < 0.8:
                            bottle(m_beer if random.random() < 0.7 else m_green, -0.14 + 0.093 * i, -0.09 + 0.09 * j, 0.06, h=0.23)
# doua lazi de lemn de pe jos
g(m_wood).box((0.55, 0.40, 0.32), (6.45, 14.95, 0.16), rot=(0, 0, 0.05))
g(m_wood).box((0.50, 0.38, 0.30), (6.42, 14.93, 0.47), rot=(0, 0, -0.08))

def chair(loc, rz, upside=False):
    """Scaun vechi de lemn (cel de sus e intors cu picioarele in sus, ca la stivuit)."""
    m = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    if upside:
        m = m @ Matrix.Translation((0, 0, 0.92)) @ Matrix.Rotation(math.pi, 4, "Y")
    with mframe(m):
        c_ = g(m_chair)
        c_.box((0.42, 0.40, 0.035), (0, 0, 0.45))
        for sx in (-1, 1):
            for sy in (-1, 1):
                c_.box((0.035, 0.035, 0.45), (sx * 0.18, sy * 0.17, 0.225))
            c_.box((0.035, 0.035, 0.48), (sx * 0.18, 0.17, 0.70))
        for z in (0.62, 0.80):
            c_.box((0.36, 0.02, 0.05), (0, 0.17, z))

chair((8.40, 13.55, 0.0), 10)
chair((8.40, 13.55, 0.0), 10, upside=True)
# un scaun de bar rupt, culcat pe jos
with mframe(Matrix.Translation((7.55, 14.80, 0.17)) @ Matrix.Rotation(R90, 4, "Y") @ Matrix.Rotation(0.3, 4, "Z")):
    lathe(g(m_seat), [(0, 0.75), (0.17, 0.75), (0.18, 0.80), (0.15, 0.82), (0, 0.82)], n=20)
    g(m_chrome).cyl(0.025, 0.50, (0, 0, 0.50), verts=10)
    for k in range(2):                                                          # doar doua picioare (al treilea lipseste)
        a = k * 2.1
        g(m_chrome).segment((0, 0, 0.30), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.0), 0.012, verts=8)
    g(m_chrome).torus(0.17, 0.008, (0, 0, 0.25))

# =====================================================================
# 8. CURATENIE: galeata cu mop, matura, scara (langa usa, pe peretele din stanga)
# =====================================================================
with frame((6.35, 13.45, 0)):
    lathe(g(m_bucket), [(0, 0), (0.15, 0), (0.18, 0.30), (0.17, 0.30), (0.14, 0.015), (0, 0.015)], n=20)
    g(m_mop).blob((0, 0, 0.24), 0.13, wobble=0.6)
    g(m_wood, "mop_stick").segment((0.0, 0.0, 0.10), (-0.18, 0.05, 1.40), 0.013, verts=8)
g(m_wood, "mop_stick").segment((6.12, 13.85, 1.35), (6.35, 13.95, 0.02), 0.012, verts=8)   # matura
g(m_mop, "broom").box((0.30, 0.05, 0.09), (6.36, 13.95, 0.05))
# scara de aluminiu sprijinita de peretele din dreapta
with mframe(Matrix.Translation((9.45, 13.40, 0.0)) @ Matrix.Rotation(0.20, 4, "Y")):
    for s in (-1, 1):
        g(m_chrome).box((0.04, 0.025, 2.20), (0, s * 0.20, 1.10))
    for k in range(7):
        g(m_chrome).cyl(0.012, 0.40, (0, 0, 0.25 + k * 0.28), rot=(R90, 0, 0), verts=8)

# =====================================================================
# 9. BOILERUL (peretele din dreapta, sus) cu tevile de cupru
# =====================================================================
with frame((9.70, 14.40, 1.55), -90):
    lathe(g(m_boiler), [(0, 0), (0.20, 0.02), (0.22, 0.08), (0.22, 0.72), (0.20, 0.78), (0, 0.80)], n=28)
    g(m_rust, "boiler_rust").blob((0.0, -0.221, 0.12), 0.07, rot=(R90, 0, 0), wobble=0.5)
    for s in (-1, 1):
        g(m_copper).segment((s * 0.08, 0, 0.0), (s * 0.08, 0, -0.25), 0.012, verts=8)
        g(m_copper).segment((s * 0.08, 0, -0.25), (s * 0.08, 0.15, -0.25), 0.012, verts=8)
        g(m_copper).segment((s * 0.08, 0.15, -0.25), (s * 0.08, 0.15, -1.55), 0.012, verts=8)
    g(m_iron).cyl(0.03, 0.04, (0.08, -0.03, -0.20), rot=(R90, 0, 0), verts=10)   # robinetul

# =====================================================================
# 10. CAPCANA (langa peretele din stanga) si GAURA SORICELULUI (peretele din dreapta)
# =====================================================================
with frame((6.70, 14.05, 0), 75):
    g(m_trap).box((0.10, 0.05, 0.012), (0, 0, 0.006))
    g(m_chrome, "trap_wire").torus(0.020, 0.0018, (0.01, 0, 0.014), rot=(0, 0, 0), scale=(1.2, 1.0, 1))
    g(m_chrome, "trap_wire").box((0.004, 0.045, 0.004), (-0.035, 0, 0.016))
    g(m_cheese).box((0.018, 0.018, 0.012), (0.03, 0, 0.018), rot=(0, 0, 0.5))
# gaura: un arc negru lipit de perete, la nivelul podelei
HOLE = (9.92, 13.30)
verts = [(0, -0.05, 0), (0, 0.05, 0)] + [(0, 0.05 * math.cos(a), 0.035 + 0.035 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]
faces = [(0, 1, 2)] + [(0, 2 + k, 3 + k) for k in range(11)]
faces += [tuple(reversed(f)) for f in faces]                                 # cu doua fete (se vede din orice parte)
o = _mesh("hole", [(HOLE[0] - 0.004, HOLE[1] + y, z) for (_, y, z) in verts], faces)
g(m_hole)._finish(o, smooth=False)

# =====================================================================
# 11. USA "STAFF ONLY" (balamaua in origine, foaia spre +X - exact ca usile de la bai)
# =====================================================================
def door():
    W, H, T = 0.88, 2.08, 0.04
    d = Group("storage_door_leaf", m_door)
    d.box((W, T, H), (W / 2 + 0.01, 0, H / 2 + 0.01))
    st = Group("storage_door_steel", m_steel)
    st.cyl(0.025, 0.06, (W - 0.08, -0.03, 1.0), rot=(R90, 0, 0), verts=14)          # butonul rotund
    st.cyl(0.025, 0.06, (W - 0.08, 0.03, 1.0), rot=(R90, 0, 0), verts=14)
    st.box((0.04, 0.004, 0.10), (W - 0.08, -0.022, 1.12))                          # broasca
    st.box((W - 0.04, 0.004, 0.25), (W / 2 + 0.01, -0.022, 0.14))                  # placa de jos, lovita
    sign = Group("storage_door_sign", m_sign, keep_uv=True)
    sign.plane((0.44, 0.20), (W / 2 + 0.01, -0.0215, 1.55), rot=(R90, 0, 0))
    grime = Group("storage_door_grime", m_dust)
    grime.blob((W - 0.10, -0.0212, 1.0), 0.09, rot=(R90, 0, 0), stretch=(1, 1.6))
    grime.blob((W / 2, -0.0212, 0.30), 0.16, rot=(R90, 0, 0), stretch=(2.0, 0.7))
    objs = [d.join(), st.join(), sign.join(), grime.join()]
    export_obj(objs, os.path.join(OUT, "storage_door.obj"))
    for o in objs:
        bpy.data.objects.remove(o)
door()

# =====================================================================
# 12. SORICELUL (corp + coada separata) si BECUL (cablu + bec separat)
# =====================================================================
# corpul: botul spre +X; originea pe podea, sub mijlocul corpului
mb = g(m_fur, "mouse_body")
mb.sphere(0.042, (0, 0, 0.026), scale=(1.25, 0.80, 0.65))                         # trupul
mb.sphere(0.024, (0.052, 0, 0.030), scale=(1.30, 0.90, 0.85))                    # capul
mb.cone(0.016, 0.003, 0.035, (0.080, 0, 0.027), rot=(0, R90, 0), verts=10)        # botul
for s in (-1, 1):
    g(m_pink, "mouse_pink").sphere(0.013, (0.045, s * 0.016, 0.052), scale=(0.35, 1.0, 1.0))   # urechile
    g(m_eye, "mouse_eye").sphere(0.004, (0.068, s * 0.011, 0.037))
    for k in (-1, 1):                                                              # mustatile
        g(m_eye, "mouse_eye").segment((0.092, s * 0.004, 0.027), (0.098, s * 0.03, 0.027 + k * 0.006), 0.0005, verts=3)
    for fx in (-0.03, 0.03):                                                       # labutele
        g(m_pink, "mouse_pink").sphere(0.006, (fx, s * 0.022, 0.004), scale=(1.5, 1, 0.6))
g(m_pink, "mouse_pink").sphere(0.004, (0.097, 0, 0.027))                           # nasul
export([G.pop("mouse_body"), G.pop("mouse_pink"), G.pop("mouse_eye")], "mouse_body")
# coada: din origine spre -X, ondulata si tot mai subtire
pts = [(-0.008 * 0 - k * 0.012, 0.006 * math.sin(k * 0.7), 0.004 + 0.012 * math.exp(-k * 0.3)) for k in range(10)]
for k, (a, b) in enumerate(zip(pts, pts[1:])):
    g(m_pink, "mouse_tail").segment(a, b, 0.0035 - k * 0.0003, verts=6)
export([G.pop("mouse_tail")], "mouse_tail")
TAIL_BASE = (-0.050, 0, 0.022)

# becul: punctul de agatare in origine, atarna in jos 0.9 m
CORD = 0.90
g(m_cord, "bulb_cord").cyl(0.004, CORD - 0.08, (0, 0, -(CORD - 0.08) / 2), verts=6)
g(m_iron, "bulb_socket").cyl(0.022, 0.07, (0, 0, -CORD + 0.045), verts=12)
g(m_iron, "bulb_socket").cyl(0.04, 0.012, (0, 0, -0.006), verts=14)                # rozeta din tavan
export([G.pop("bulb_cord"), G.pop("bulb_socket")], "storage_bulb")
lathe(g(m_bulb, "bulb"), [(0.0, -CORD - 0.11), (0.03, -CORD - 0.10), (0.04, -CORD - 0.07), (0.035, -CORD - 0.03),
                          (0.016, -CORD - 0.005), (0.015, -CORD + 0.01), (0, -CORD + 0.01)], n=16)
export([G.pop("bulb")], "storage_bulb_glow")
BULB_PIVOT = (7.90, 14.45, 3.60)

# =====================================================================
# 13. EXPORT
# =====================================================================
export([grp for grp in G.values() if grp.parts], "storage")
print("BULB_PIVOT_GL =", gl(BULB_PIVOT))
print("HOLE_GL =", gl((HOLE[0], HOLE[1], 0)))
print("TAIL_BASE_GL =", gl(TAIL_BASE))
print("DONE")
