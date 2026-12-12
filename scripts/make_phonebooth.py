# =====================================================================
#  make_phonebooth.py - Cabina de telefon rosie, londoneza, langa peretele de caramida
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_phonebooth.py
#
#  Ce face:
#   - o cabina in stil clasic: soclu, 4 stalpi, pe fiecare latura 3 coloane x 8 randuri
#     de geamuri mici, firma luminoasa "TELEPHONE" sus, acoperis cu bolti
#   - inauntru: telefonul cu receptorul atarnand de fir (cablu spiralat), cartea
#     de telefon galbena, o sticla de bere goala, chistoace pe jos, un bec
#
#  Cabina e construita "la ea acasa" (fata = usa spre -Y, centrul in origine) si
#  apoi asezata cu frame(...) langa peretele din stanga al salii (x = 0.15),
#  rotita 90 de grade ca usa sa dea spre sala (+X).
#
#  Export in proiect/objects/phonebooth/:
#    phonebooth.obj       - tot ce e opac (rama rosie, telefon, obiectele dinauntru)
#    phonebooth_glass.obj - geamurile (TRANSPARENTE, desenate la final cu blending)
#    phonebooth_glow.obj  - firmele "TELEPHONE" + becul din tavan (EMISIVE)
# =====================================================================
import bpy, math, os, sys, random
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

random.seed(11)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "phonebooth")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

F_BOLD, F_MARKER = font("arialbd.ttf"), font("segoepr.ttf")
BLACK = (0.03, 0.03, 0.03)

# ------------------------------------------------------------- desene 2D
c = Card(0.18, (0.92, 0.90, 0.80))                       # firma de sus (lumineaza)
c.text("TELEPHONE", (0, -0.005), 0.13, BLACK, F_BOLD)
m_sign = c.render(P("sign_telephone"), 512, grime=0.15, scratches=False)

c = Card(1.35, (0.85, 0.70, 0.08))                       # coperta cartii de telefon
c.text("YELLOW", (0, 0.40), 0.20, BLACK, F_BOLD)
c.text("PAGES", (0, 0.18), 0.20, BLACK, F_BOLD)
c.text("1994", (0, -0.40), 0.12, BLACK, F_BOLD)
m_book = c.render(P("yellow_pages"), 256, grime=0.4)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# ------------------------------------------------------------- materiale
m_red = solid("booth_red", OUT, (0.42, 0.02, 0.02), (0.62, 0.05, 0.04), base=10, grime=0.35)
m_glass = solid("booth_glass", OUT, (0.62, 0.70, 0.72), (0.80, 0.86, 0.88), base=6)
m_black = solid("phone_black", OUT, (0.02, 0.02, 0.02), (0.08, 0.08, 0.09), base=16)
m_chrome = solid("phone_chrome", OUT, (0.42, 0.43, 0.45), (0.72, 0.73, 0.75), base=20, grime=0.2)
m_floor = solid("booth_floor", OUT, (0.05, 0.05, 0.05), (0.14, 0.13, 0.12), base=12, grime=0.5)
m_bottle = solid("bottle_brown", OUT, (0.16, 0.07, 0.01), (0.30, 0.14, 0.03), base=6)
m_butt = solid("cig_butt", OUT, (0.70, 0.55, 0.30), (0.88, 0.80, 0.62), base=12, grime=0.3)
m_bulb = solid("bulb_warm", OUT, (0.95, 0.80, 0.50), (1.00, 0.90, 0.65), base=4)

G = {}
def g(name, mat, keep_uv=False):
    if name not in G:
        G[name] = Group(name, mat, keep_uv)
    return G[name]

def export(groups, name):
    objs = [grp.join() for grp in groups]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

# --------------------------------------------------------------- dimensiuni
HW = 0.45            # jumatate din latimea cabinei (pana la fata exterioara a stalpilor)
POST = 0.10          # stalpii din colturi (sectiune patrata)
Z0, Z1 = 0.10, 2.10  # de la soclu pana sub firma
WIN0, WIN1 = 0.26, 1.94   # zona cu geamuri
INNER = HW - POST    # unde incep geamurile (x de la -INNER la +INNER)
PANEL_Y = -(HW - 0.03)    # planul unei laturi (rama si geamul)

def side(is_door):
    """O latura a cabinei, construita ca FATA (spre -Y). O rotim cu frame pentru celelalte 3."""
    red = g("red", m_red)
    w = 2 * INNER
    red.box((w, 0.05, WIN0 - Z0), (0, PANEL_Y, (Z0 + WIN0) / 2))     # panoul de jos
    red.box((w, 0.05, Z1 - WIN1), (0, PANEL_Y, (WIN1 + Z1) / 2))     # traversa de sus
    # baghete: 2 verticale (coloana din mijloc e mai lata) + 7 orizontale
    for x in (-0.11, 0.11):
        red.box((0.028, 0.045, WIN1 - WIN0), (x, PANEL_Y, (WIN0 + WIN1) / 2))
    for i in range(1, 8):
        z = WIN0 + (WIN1 - WIN0) * i / 8
        red.box((w, 0.045, 0.026), (0, PANEL_Y, z))
    # geamul: o placa subtire (are 2 fete, deci se vede si din interior)
    g("glass", m_glass).box((w, 0.008, WIN1 - WIN0), (0, PANEL_Y, (WIN0 + WIN1) / 2))
    # firma TELEPHONE (pe fiecare latura) - lumineaza
    g("glow", m_sign, keep_uv=True).plane((0.64, 0.115), (0, -HW - 0.012, 2.205), rot=(R90, 0, 0))
    if is_door:
        # rama mai groasa pe margini (usa e o piesa separata in realitate) + maner
        for x in (-INNER + 0.015, INNER - 0.015):
            red.box((0.03, 0.06, Z1 - Z0), (x, PANEL_Y, (Z0 + Z1) / 2))
        ch = g("chrome", m_chrome)
        hx = INNER - 0.06
        ch.cyl(0.012, 0.30, (hx, PANEL_Y - 0.065, 1.05))
        for z in (0.92, 1.18):
            ch.segment((hx, PANEL_Y - 0.025, z), (hx, PANEL_Y - 0.065, z), 0.008)

def booth():
    red = g("red", m_red)
    # soclul si podeaua
    red.box((2 * HW + 0.06, 2 * HW + 0.06, Z0), (0, 0, Z0 / 2))
    g("floor", m_floor).box((2 * INNER, 2 * INNER, 0.01), (0, 0, Z0 + 0.005))
    # stalpii din colturi
    for sx in (-1, 1):
        for sy in (-1, 1):
            red.box((POST, POST, Z1 - Z0 + 0.22), (sx * (HW - POST / 2), sy * (HW - POST / 2),
                                                  (Z0 + Z1 + 0.22) / 2))
    # cele 4 laturi: k = 0 fata (usa), 1, 2 (spate, spre perete), 3
    for k in range(4):
        with frame((0, 0, 0), 90 * k):
            side(k == 0)
    # "cutia" firmei: chenar rosu in jurul fiecarei firme + tavanul cabinei
    red.box((2 * HW, 2 * HW, 0.03), (0, 0, Z1 + 0.015))
    for k in range(4):
        with frame((0, 0, 0), 90 * k):
            red.box((2 * HW, 0.04, 0.05), (0, -HW + 0.01, Z1 + 0.025))          # sub firma
            red.box((2 * HW, 0.04, 0.05), (0, -HW + 0.01, Z1 + 0.195))          # deasupra
            red.box((2 * HW - 0.02, 0.03, 0.17), (0, -HW + 0.025, Z1 + 0.11))   # fundul firmei
    # acoperisul: placa + doua "bolti" incrucisate (arcele de pe fiecare latura)
    red.box((2 * HW + 0.06, 2 * HW + 0.06, 0.05), (0, 0, Z1 + 0.245))
    # cilindrul are axa pe Z-ul lui; dupa rotatie Z-ul lumii e X-ul lui local (prima
    # bolta) respectiv Y-ul local (a doua), deci acolo il "turtim" la 32%
    for rot, sc in (((0, R90, 0), (0.32, 1, 1)), ((R90, 0, 0), (1, 0.32, 1))):
        red.scaled_cyl(HW + 0.01, 2 * HW + 0.04, (0, 0, Z1 + 0.27), sc, rot=rot, verts=32)
    red.box((0.18, 0.18, 0.06), (0, 0, Z1 + 0.43))                               # mansonul de sus
    red.cone(0.06, 0.02, 0.08, (0, 0, Z1 + 0.50))
    red.sphere(0.03, (0, 0, Z1 + 0.555))
    # becul din tavan
    g("bulb", m_bulb).sphere(0.04, (0, 0, Z1 - 0.04), scale=(1, 1, 0.7))
    g("black", m_black).cyl(0.05, 0.02, (0, 0, Z1 - 0.01))

    # ------------------------------------------- telefonul (pe peretele din spate, +Y)
    bk, ch = g("black", m_black), g("chrome", m_chrome)
    TY = INNER - 0.04                     # fata peretelui din spate, din interior
    bk.box((0.36, 0.02, 0.55), (0, TY + 0.01, 1.35))                 # placa de montaj
    bk.box((0.24, 0.10, 0.36), (0, TY - 0.05, 1.38))                 # aparatul
    ch.box((0.18, 0.01, 0.06), (0, TY - 0.10, 1.50))                 # afisaj / fanta monede
    bk.box((0.02, 0.012, 0.004), (0.05, TY - 0.107, 1.51))
    for r in range(4):                                               # tastatura 3 x 4
        for col in range(3):
            ch.box((0.026, 0.01, 0.02), (-0.04 + 0.04 * col, TY - 0.103, 1.42 - 0.03 * r))
    ch.box((0.06, 0.04, 0.05), (-0.09, TY - 0.11, 1.33))             # furca (goala!)
    # cablul spiralat: helix de segmente de la aparat pana la receptorul care atarna
    a = Vector((-0.12, TY - 0.08, 1.28))
    b = Vector((-0.10, TY - 0.14, 0.78))
    pts = []
    N = 70
    for i in range(N + 1):
        t = i / N
        p = a.lerp(b, t)
        ang = t * 2 * math.pi * 14
        pts.append(p + Vector((0.012 * math.cos(ang), 0.012 * math.sin(ang), 0)))
    for p0, p1 in zip(pts, pts[1:]):
        bk.segment(p0, p1, 0.003, verts=6)
    # receptorul, atarnand vertical (cu capsula de vorbit jos)
    bk.segment((-0.10, TY - 0.14, 0.78), (-0.10, TY - 0.14, 0.58), 0.016)
    bk.scaled_cyl(0.032, 0.04, (-0.10, TY - 0.155, 0.78), (1, 1, 1), rot=(R90, 0, 0))
    bk.scaled_cyl(0.032, 0.04, (-0.10, TY - 0.155, 0.58), (1, 1, 1), rot=(R90, 0, 0))
    # raftul cu cartea de telefon (galbena, groasa, umflata de umezeala)
    red.box((0.40, 0.16, 0.02), (0, TY - 0.08, 0.98))
    g("book", m_book).box((0.21, 0.15, 0.07), (0.05, TY - 0.08, 1.025), rot=(0, 0, 0.12))

    # ------------------------------------------- pe jos: sticla goala + chistoace
    bt = g("bottle", m_bottle)
    bx, by = 0.18, -0.05
    bt.segment((bx, by, Z0 + 0.04), (bx - 0.17, by + 0.06, Z0 + 0.04), 0.035)   # trupul, culcat
    bt.segment((bx - 0.17, by + 0.06, Z0 + 0.04), (bx - 0.25, by + 0.09, Z0 + 0.035), 0.013)
    for _ in range(6):
        x, y = random.uniform(-0.25, 0.25), random.uniform(-0.25, 0.2)
        ang = random.uniform(0, math.pi)
        d = Vector((math.cos(ang), math.sin(ang), 0)) * 0.012
        p = Vector((x, y, Z0 + 0.016))
        g("butt", m_butt).segment(p - d, p + d, 0.0045, verts=8)

# cabina in sala: langa peretele din stanga (fata lui interioara e la x = 0.15),
# cu usa spre sala (+X)
BOOTH_X, BOOTH_Y = 0.15 + HW + 0.05, 4.20
with frame((BOOTH_X, BOOTH_Y, 0), 90):
    booth()

export([G[k] for k in ("red", "floor", "black", "chrome", "book", "bottle", "butt")],
       "phonebooth")
export([G["glass"]], "phonebooth_glass")
export([G["glow"], G["bulb"]], "phonebooth_glow")

for fn in ("phonebooth", "phonebooth_glass", "phonebooth_glow"):
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, fn + ".obj"), forward_axis="NEGATIVE_Z", up_axis="Y")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "phonebooth.blend"))
print("BOOTH_GL = (%.3f, 0, %.3f)" % (BOOTH_X, -BOOTH_Y))
print("DONE")
