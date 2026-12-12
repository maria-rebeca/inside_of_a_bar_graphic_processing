# =====================================================================
#  make_counter.py - Ce e PE tejghea si LANGA ea
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_counter.py
#
#  Ce face:
#   - dozatorul de bere (turn in forma de T, 3 robinete spre barman, tava de scurgere)
#     + halba de sub robinetul din mijloc, care se umple din cod (tasta T)
#   - un rand de shot-uri cu bautura albastra, borcanul de bacsis (mutat aici)
#   - scaunele rotunde de bar, tapitate cu aceeasi textura ca separeurile
#
#  Export in proiect/objects/counter/:
#    counter_props.obj - tot ce e static si opac (dozator, tava, shot-uri, scaune...)
#    counter_glass.obj - paharele de shot, borcanul, halba (TRANSPARENTE)
#    tap_handle.obj    - manerul robinetului din mijloc (originea = PIVOTUL lui)
#    tap_beer.obj      - berea din halba (originea = fundul halbei; o "crestem" pe Y din cod)
#    tap_foam.obj      - spuma (originea = fundul ei; o mutam deasupra berii)
#    tap_stream.obj    - jetul de bere (originea = gura robinetului, lungime 1 m in jos)
#
#  Tejgheaua (din bar.blend): blatul lung x 1.15..8.35, y 8.45..9.25, sus la z = 1.15;
#  clientii stau la y < 8.45, barmanul la y > 9.25.
# =====================================================================
import bpy, math, os, sys, random, shutil
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

random.seed(8)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "counter")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

F_MARKER = font("segoepr.ttf")
TOP = 1.15                       # inaltimea blatului

# ------------------------------------------------------------- etichete
c = Card(0.6, (0.86, 0.80, 0.62))
c.text("TIPS", (0, 0.12), 0.22, (0.03, 0.03, 0.03), F_MARKER)
c.text("(or life advice)", (0, -0.15), 0.08, (0.03, 0.03, 0.03), F_MARKER)
m_lbl_tips = c.render(P("lbl_tips"), 256, grime=0.3, scratches=False)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# ------------------------------------------------------------- materiale
m_chrome = solid("chrome", OUT, (0.45, 0.46, 0.48), (0.75, 0.76, 0.78), base=20, grime=0.15)
m_steel = solid("steel_tray", OUT, (0.20, 0.20, 0.21), (0.40, 0.40, 0.42), base=14, grime=0.4)
m_red = solid("handle_red", OUT, (0.45, 0.04, 0.04), (0.65, 0.08, 0.06))
m_green = solid("handle_green", OUT, (0.04, 0.28, 0.10), (0.08, 0.40, 0.15))
m_black = solid("handle_black", OUT, (0.02, 0.02, 0.02), (0.08, 0.08, 0.08))
m_glass = solid("glass_clear", OUT, (0.70, 0.80, 0.82), (0.85, 0.92, 0.94), base=6)
m_beer = solid("beer", OUT, (0.75, 0.45, 0.05), (0.90, 0.60, 0.12), base=6)
m_foam = solid("foam", OUT, (0.88, 0.85, 0.75), (0.98, 0.96, 0.90), base=16)
m_blue = solid("shot_blue", OUT, (0.02, 0.25, 0.75), (0.10, 0.45, 0.95), base=6)
m_coin = solid("coins", OUT, (0.50, 0.40, 0.18), (0.75, 0.65, 0.35), base=16)
m_bill = solid("bills", OUT, (0.35, 0.45, 0.35), (0.55, 0.65, 0.50), base=16)
m_rubber = solid("rubber_black", OUT, (0.02, 0.02, 0.02), (0.06, 0.06, 0.06), base=20)
# scaunele: aceeasi textura ca separeurile (o copiem langa .obj, ca s-o gaseasca Model3D)
shutil.copy(os.path.join(ROOT, "proiect", "objects", "bar", "booth_seat.png"), os.path.join(OUT, "booth_seat.png"))
m_seat = material("booth_seat", bpy.data.images.load(os.path.join(OUT, "booth_seat.png")))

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

def lathe(group, prof, loc, n=20):
    """Profil (raza, inaltime) rotit in jurul axei Z (ca la strung)."""
    verts, faces = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((loc[0] + max(r, 0.0005) * math.cos(a), loc[1] + max(r, 0.0005) * math.sin(a), loc[2] + z))
    for j in range(len(prof) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return group._finish(_mesh("lathe", verts, faces))

def band(group, r, z0, z1, loc, a_center, arc, n=16):
    """Eticheta curbata (bucata de cilindru) cu imaginea intinsa pe ea."""
    verts, faces, uv = [], [], []
    for k in range(n + 1):
        t = k / n
        a = a_center - arc / 2 + t * arc
        for z in (z0, z1):
            verts.append((loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2] + z))
            uv.append((t, 0.0 if z == z0 else 1.0))
    for k in range(n):
        faces.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    o = _mesh("band", verts, faces)
    lay = o.data.uv_layers.new()
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            lay.data[li].uv = uv[o.data.loops[li].vertex_index]
    return group._finish(o)

def export(groups, name):
    objs = [grp.join() for grp in groups]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

# =====================================================================
# 1. DOZATORUL DE BERE (turn T), cu robinetele spre barman (+Y)
# =====================================================================
TX, TY = 3.00, 8.80                     # unde sta turnul pe blat
BAR_Z = TOP + 0.40                      # bara orizontala a turnului
TAPS = [-0.14, 0.0, 0.14]               # robinetele (x fata de turn); cel din mijloc se misca
SPOUT_Y, SPOUT_Z = TY + 0.10, BAR_Z - 0.05
PIVOT = (TX, SPOUT_Y, BAR_Z + 0.015)    # pivotul manerului din mijloc

ch = g("chrome", m_chrome)
ch.cyl(0.07, 0.012, (TX, TY, TOP + 0.006))                               # talpa
ch.cyl(0.035, 0.40, (TX, TY, TOP + 0.20))                                # coloana
ch.cyl(0.032, 0.40, (TX, TY, BAR_Z), rot=(0, R90, 0))                    # bara orizontala
for s in (-1, 1):
    ch.sphere(0.034, (TX + s * 0.20, TY, BAR_Z))                         # capetele rotunjite
for dx in TAPS:
    x = TX + dx
    ch.segment((x, TY, BAR_Z), (x, SPOUT_Y, BAR_Z), 0.014)               # corpul robinetului
    ch.sphere(0.018, (x, SPOUT_Y, BAR_Z))
    ch.segment((x, SPOUT_Y, BAR_Z), (x, SPOUT_Y, SPOUT_Z), 0.008)        # gura, in jos
    if dx != 0.0:                                                        # manerele fixe (stanga, dreapta)
        mat = m_red if dx < 0 else m_green
        ch.cyl(0.008, 0.04, (x, SPOUT_Y, BAR_Z + 0.035))
        g(mat.name, mat).cone(0.016, 0.022, 0.13, (x, SPOUT_Y, BAR_Z + 0.12), verts=12)
        g(mat.name, mat).sphere(0.022, (x, SPOUT_Y, BAR_Z + 0.185))
# tava de scurgere, cu gratar
tr = g("steel_tray", m_steel)
tr.box((0.44, 0.15, 0.012), (TX, TY + 0.11, TOP + 0.006))
for k in range(9):
    ch.box((0.42, 0.006, 0.004), (TX, TY + 0.045 + k * 0.016, TOP + 0.014))

# ------------------------------------------------ shot-urile albastre (pe blat, spre clienti)
gl = g("glass_clear", m_glass)
shots = [(5.20 + k * 0.075, 8.62 + random.uniform(-0.01, 0.01)) for k in range(6)]
shots += [(7.30, 8.70), (7.38, 8.64), (2.10, 8.60)]
for x, y in shots:
    lathe(gl, [(0.0, 0.0), (0.020, 0.0), (0.0235, 0.06), (0.0, 0.06)], (x, y, TOP))
    lathe(g("shot_blue", m_blue), [(0.0, 0.006), (0.0185, 0.006), (0.0215, 0.045), (0.0, 0.045)], (x, y, TOP))

# ------------------------------------------------ borcanul de bacsis, in fata pe blat
JX, JY = 6.55, 8.62
lathe(gl, [(0.0, 0.0), (0.055, 0.0), (0.058, 0.01), (0.058, 0.15), (0.050, 0.17), (0.050, 0.18)], (JX, JY, TOP))
band(g("lbl_tips", m_lbl_tips, keep_uv=True), 0.0595, 0.05, 0.12, (JX, JY, TOP), -R90, math.radians(110))
for k in range(3):
    g("coins", m_coin).cyl(0.012, 0.003, (JX + random.uniform(-0.03, 0.03), JY + random.uniform(-0.03, 0.03),
                                          TOP + 0.003 + k * 0.003))
g("bills", m_bill).box((0.06, 0.03, 0.002), (JX, JY + 0.01, TOP + 0.012), rot=(0.3, 0.2, 0.5))
g("handle_black", m_black).cyl(0.008, 0.004, (JX - 0.02, JY + 0.02, TOP + 0.004))   # un nasture :)

# ------------------------------------------------ bibeloul-broasca (printul broscoi, cu coroana)
m_frog = solid("frog_green", OUT, (0.15, 0.45, 0.12), (0.30, 0.65, 0.20), base=6, grime=0.1)
m_belly = solid("frog_belly", OUT, (0.80, 0.78, 0.40), (0.92, 0.90, 0.55), base=6)
m_eye = solid("frog_eye", OUT, (0.92, 0.92, 0.88))
m_gold = solid("crown_gold", OUT, (0.60, 0.45, 0.10), (0.90, 0.75, 0.25), base=10)

def frog(x, y):
    with frame((x, y, TOP), random.uniform(-30, -10), 1.3):            # cu fata spre clienti (-Y), putin mai mare
        fr = g("frog_green", m_frog)
        fr.sphere(0.055, (0, 0, 0.045), scale=(1.1, 0.95, 0.8))         # corpul
        g("frog_belly", m_belly).sphere(0.045, (0, -0.032, 0.042), scale=(0.85, 0.55, 0.75))
        fr.sphere(0.045, (0, -0.02, 0.098), scale=(1.25, 0.95, 0.7))    # capul
        for s in (-1, 1):
            g("frog_eye", m_eye).sphere(0.018, (s * 0.032, -0.022, 0.128))         # ochii bulbucati
            g("handle_black", m_black).sphere(0.009, (s * 0.034, -0.037, 0.132))   # pupilele
            fr.sphere(0.02, (s * 0.04, -0.05, 0.008), scale=(1.2, 1.4, 0.4))        # labele din fata
            fr.sphere(0.03, (s * 0.058, 0.01, 0.02), scale=(0.9, 1.6, 0.6))          # picioarele din spate
        g("handle_black", m_black).box((0.06, 0.004, 0.004), (0, -0.062, 0.088))   # gura, un zambet lat
        gd = g("crown_gold", m_gold)
        gd.cyl(0.024, 0.014, (0, -0.012, 0.135))                         # coroana
        for k in range(5):
            a = 2 * math.pi * k / 5
            gd.cone(0.007, 0.0, 0.022, (0.02 * math.cos(a), -0.012 + 0.02 * math.sin(a), 0.152), verts=8)

frog(4.35, 8.62)

# ------------------------------------------------ halba de sub robinetul din mijloc
MUG_Z = TOP + 0.012                     # sta pe tava
# (halba insasi e exportata separat, in sectiunea 2: tap_mug.obj - o poti lua in mana)

# ------------------------------------------------ scaunele de bar (rotunde, tapitate)
def stool(x, y):
    with frame((x, y, 0), random.uniform(0, 360)):
        ch = g("chrome", m_chrome)
        g("rubber_black", m_rubber).cyl(0.22, 0.02, (0, 0, 0.01))          # talpa
        ch.cone(0.20, 0.06, 0.05, (0, 0, 0.045))
        ch.cyl(0.03, 0.62, (0, 0, 0.38))                                   # coloana
        ch.torus(0.17, 0.011, (0, 0, 0.30))                                # inelul pentru picioare
        for k in range(3):
            a = 2 * math.pi * k / 3
            ch.segment((0, 0, 0.30), (0.17 * math.cos(a), 0.17 * math.sin(a), 0.30), 0.008)
        ch.cyl(0.12, 0.02, (0, 0, 0.70))                                   # placa de sub sezut
        seat = g("booth_seat", m_seat)
        seat.cyl(0.19, 0.07, (0, 0, 0.745))                                # perna
        seat.torus(0.19, 0.035, (0, 0, 0.745))                             # marginea rotunjita
        seat.scaled_cyl(0.19, 0.03, (0, 0, 0.78), (1, 1, 0.6))             # bombat deasupra

for k in range(7):                                    # de-a lungul tejghelei lungi
    stool(1.75 + k * 1.0 + random.uniform(-0.05, 0.05), 7.95)
for y in (9.0, 9.85):                                 # la capatul scurt al tejghelei
    stool(9.65, y)

export([grp for n, grp in G.items() if n != "glass_clear"], "counter_props")
export([G["glass_clear"]], "counter_glass")
G.clear()

# =====================================================================
# 2. PIESELE ANIMATE (fiecare cu originea acolo unde o vrem in cod)
# =====================================================================
# manerul din mijloc: originea = pivotul (de jos), manerul urca pe +Z
h = Group("tap_handle_chrome", m_chrome)
h.cyl(0.008, 0.04, (0, 0, 0.02))
hb = Group("tap_handle_black", m_black)
hb.cone(0.016, 0.022, 0.13, (0, 0, 0.105), verts=12)
hb.sphere(0.022, (0, 0, 0.17))
export([h, hb], "tap_handle")

# berea: cilindru plin, de la fundul halbei (z=0) pana la plin (z = 0.13)
b = Group("beer", m_beer)
b.cyl(0.0425, 0.13, (0, 0, 0.065))
export([b], "tap_beer")

# halba de sticla: originea = fundul ei (se poate lua in mana cu tasta Y; in cod e TRANSPARENTA)
mg = Group("glass_clear", m_glass)
lathe(mg, [(0.0, 0.0), (0.040, 0.0), (0.044, 0.006), (0.046, 0.15), (0.0475, 0.155), (0.0, 0.155)], (0, 0, 0))
mg.torus(0.04, 0.008, (0.065, 0, 0.08), rot=(R90, 0, 0), scale=(0.6, 1, 1))  # toarta
export([mg], "tap_mug")

# spuma: un disc gros de 2 cm, putin bombat
f = Group("foam", m_foam)
f.cyl(0.044, 0.016, (0, 0, 0.008))
f.sphere(0.044, (0, 0, 0.016), scale=(1, 1, 0.18))
export([f], "tap_foam")

# jetul: cilindru subtire de 1 m, de la gura robinetului in jos (il scalam pe Y din cod)
s = Group("beer", m_beer)
s.cyl(0.004, 1.0, (0, 0, -0.5), verts=8)
export([s], "tap_stream")

# pentru main.cpp (Blender (x, y, z) -> OpenGL (x, z, -y)):
print("PIVOT_GL  = (%.3f, %.3f, %.3f)" % (PIVOT[0], PIVOT[2], -PIVOT[1]))
print("BEER_BASE = (%.3f, %.3f, %.3f)" % (TX, MUG_Z + 0.008, -SPOUT_Y))
print("SPOUT_GL  = (%.3f, %.3f, %.3f)" % (TX, SPOUT_Z, -SPOUT_Y))

# pentru verificare: totul intr-un .blend
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for fn in ("counter_props", "counter_glass"):
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, fn + ".obj"), forward_axis="NEGATIVE_Z", up_axis="Y")
for fn, loc in (("tap_handle", PIVOT), ("tap_beer", (TX, SPOUT_Y, MUG_Z + 0.008))):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, fn + ".obj"), forward_axis="NEGATIVE_Z", up_axis="Y")
    for o in set(bpy.data.objects) - before:
        o.location = loc
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "counter.blend"))
print("DONE")
