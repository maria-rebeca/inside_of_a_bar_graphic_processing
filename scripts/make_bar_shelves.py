# =====================================================================
#  make_bar_shelves.py - Rafturile din spatele tejghelei + frigiderul de bere
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_bar_shelves.py
#
#  Ce face:
#   A. ETICHETELE (desene 2D 'fotografiate', clasa Card din pg_tools):
#      Jack Daniel's, gin, vodka Stalinskaya, palinca "de la bunicu'",
#      sampania pastrata pentru Revelionul 2009, beri romanesti etc.
#   B. STICLELE, construite prin "strunjire" (lathe): un profil 2D (raza, inaltime)
#      rotit in jurul axei Z - exact cum se face un pahar pe strung.
#      Eticheta = o bucata de cilindru putin mai mare decat sticla, cu UV 0..1,
#      ca imaginea sa se "infasoare" pe sticla.
#   C. FRIGIDERUL de bere cu usa de sticla, rafturi de sarma si bec in interior.
#
#  Export in proiect/objects/shelves/:
#    shelf_bottles.obj - sticlele de pe rafturi + ce e pe dulapul de jos
#    glassware.obj     - halbele, paharele de shot, borcanul de bacsis (TRANSPARENTE)
#    fridge.obj        - corpul frigiderului, rafturile, berile
#    fridge_glow.obj   - interiorul luminat, banda LED (emisive)
#    coke_fridge*.obj  - la fel, pentru frigiderul Coca-Cola (+ reclama de sus)
#    coke_bottle.obj, sprite_bottle.obj, fanta_bottle.obj - O singura sticla (originea la fund)
#    coke_slots.txt    - unde sta fiecare sticla in frigiderul Coca-Cola (citit de main.cpp)
#    fridge_door.obj   - rama usii + maner (originea = BALAMAUA)
#    fridge_glass.obj  - geamul usii (TRANSPARENT, originea = BALAMAUA)
#
#  Unde (din bar.blend): rafturile x 3.2..8.4, y 10.62..10.92, la z 1.42 / 1.82 / 2.22;
#  dulapul de jos x 3.2..8.4, y 10.32..10.93, sus la z 0.90;
#  usa spre bucatarie in peretele din spate la x 2..3  ->  frigiderul la x 1.28..1.92.
# =====================================================================
import bpy, math, os, sys, random
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

random.seed(21)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "shelves")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

F_IMPACT, F_MARKER = font("impact.ttf"), font("segoepr.ttf")
F_BOLD, F_SERIF, F_SERIF_I = font("arialbd.ttf"), font("georgiab.ttf"), font("georgiai.ttf")
F_SCRIPT, F_INK, F_COURIER = font("segoescb.ttf"), font("Inkfree.ttf"), font("courbd.ttf")

WHITE, BLACK = (0.92, 0.90, 0.84), (0.03, 0.03, 0.03)
CREAM, RED, GOLD = (0.90, 0.84, 0.68), (0.70, 0.06, 0.06), (0.80, 0.62, 0.22)
TAPE = (0.86, 0.80, 0.62)

def star(c, cx, cy, r, color):
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.4
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    c.poly(pts, color)

# =====================================================================
# A. ETICHETELE
# =====================================================================
# Jack Daniel's - eticheta neagra, patrata, pe fata sticlei
c = Card(1.14, BLACK)
c.rect((0, 0), (0.90, 1.04), WHITE); c.rect((0, 0), (0.86, 1.00), BLACK)
c.text("Old No. 7", (0, 0.42), 0.10, WHITE, F_SERIF)
c.text("BRAND", (0, 0.33), 0.05, WHITE, F_BOLD)
c.text("Jack Daniel's", (0, 0.20), 0.15, WHITE, F_SERIF)
c.line((-0.35, 0.09), (0.35, 0.09), 0.008, WHITE)
c.text("TENNESSEE", (0, -0.02), 0.11, WHITE, F_BOLD)
c.text("WHISKEY", (0, -0.15), 0.11, WHITE, F_BOLD)
c.line((-0.35, -0.25), (0.35, -0.25), 0.008, WHITE)
c.text("SOUR MASH", (0, -0.33), 0.05, WHITE, F_BOLD)
c.text("40% vol", (0, -0.44), 0.05, WHITE, F_BOLD)
m_lbl_jd = c.render(P("lbl_jack"), 256, grime=0.2, scratches=False)

# Gin - crem, cu ienupar (bilute albastre) si o gluma mica
c = Card(0.90, CREAM)
c.rect((0, 0.36), (1.3, 0.08), (0.10, 0.30, 0.35))
c.text("LONDON", (0, 0.24), 0.08, (0.10, 0.30, 0.35), F_BOLD)
c.text("DRY GIN", (0, 0.11), 0.16, (0.10, 0.30, 0.35), F_SERIF)
for k in range(7):
    c.disc((0.03 * math.cos(k) * 2.2, -0.08 + 0.03 * math.sin(k * 1.7)), 0.03, (0.20, 0.25, 0.55))
c.line((0, -0.04), (0.12, 0.06), 0.01, (0.25, 0.40, 0.20))
c.text("distilled with juniper & regret", (0, -0.24), 0.045, (0.10, 0.30, 0.35), F_SERIF_I)
c.rect((0, -0.38), (1.3, 0.08), (0.10, 0.30, 0.35))
m_lbl_gin = c.render(P("lbl_gin"), 256, grime=0.2, scratches=False)

# Vodka Stalinskaya - alb, banda rosie, steaua
c = Card(1.07, WHITE)
c.rect((0, 0.42), (1.3, 0.22), RED)
star(c, 0, 0.42, 0.08, GOLD)
c.text("СТАЛИНСКАЯ", (0, 0.17), 0.13, RED, F_BOLD)
c.text("STALINSKAYA", (0, 0.04), 0.07, BLACK, F_BOLD)
c.text("VODKA", (0, -0.12), 0.16, BLACK, F_IMPACT)
c.text("40%  0.7 L", (0, -0.30), 0.06, BLACK, F_BOLD)
c.rect((0, -0.46), (1.3, 0.10), RED)
m_lbl_vodka = c.render(P("lbl_stalinskaya"), 256, grime=0.2, scratches=False)

# Palinca bunicului - banda de hartie scrisa cu pixul
c = Card(0.72, TAPE)
c.text("PALINKA", (0, 0.20), 0.17, (0.08, 0.10, 0.40), F_MARKER, rot=0.03)
c.text("grandpa's", (0, 0.02), 0.11, (0.08, 0.10, 0.40), F_MARKER, rot=0.02)
c.text("DO NOT TOUCH!", (0, -0.20), 0.12, (0.70, 0.05, 0.05), F_MARKER, rot=-0.03)
m_lbl_palinca = c.render(P("lbl_palinca"), 256, grime=0.35, scratches=False)

# Sampania de la Revelion... 2009
c = Card(0.62, TAPE)
c.text("DO NOT OPEN", (0, 0.17), 0.12, BLACK, F_MARKER)
c.text("until", (0, 0.02), 0.09, BLACK, F_MARKER)
c.text("New Year 2009", (0, -0.15), 0.12, (0.70, 0.05, 0.05), F_MARKER, rot=0.03)
m_lbl_champ = c.render(P("lbl_champagne"), 256, grime=0.4, scratches=False)

# Bauturi "de umplutura", cu nume inventate
def generic_label(name, bg, fg, title, sub, fnt):
    c = Card(0.85, bg)
    c.rect((0, 0), (0.92, 0.78), fg); c.rect((0, 0), (0.88, 0.74), bg)
    c.text(title, (0, 0.10), 0.15, fg, fnt)
    c.text(sub, (0, -0.15), 0.07, fg, F_SERIF_I)
    return c.render(P(name), 256, grime=0.3, scratches=False)

GENERIC = [
    generic_label("lbl_rum", (0.10, 0.06, 0.03), GOLD, "Capt'n Regret", "spiced rum - arrr", F_SERIF),
    generic_label("lbl_tequila", (0.92, 0.85, 0.55), (0.55, 0.12, 0.05), "BAD IDEA", "tequila anejo", F_IMPACT),
    generic_label("lbl_tears", (0.25, 0.05, 0.20), (0.90, 0.75, 0.85), "Ex-Wife Tears", "bitter liqueur", F_SCRIPT),
    generic_label("lbl_blue", (0.05, 0.10, 0.30), (0.40, 0.80, 0.95), "MYSTERY BLUE", "don't ask", F_IMPACT),
    generic_label("lbl_whiskey", (0.85, 0.80, 0.65), (0.20, 0.10, 0.05), "Old Mistake", "kentucky bourbon", F_SERIF),
]

# Placuta de pe trofeu
c = Card(0.5, (0.12, 0.10, 0.08))
c.text("BEST DIVE BAR 1998", (0, 0.10), 0.085, GOLD, F_SERIF)
c.text("(runner-up)", (0, -0.10), 0.075, GOLD, F_SERIF_I)
m_plaque = c.render(P("lbl_plaque"), 256, grime=0.3, scratches=False)

# Placuta de sub sabia de pe perete
c = Card(0.27, (0.16, 0.10, 0.05))
c.rect((0, 0), (0.96, 0.24), GOLD); c.rect((0, 0), (0.93, 0.21), (0.16, 0.10, 0.05))
c.text("IN CASE OF BAR FIGHT", (0, 0.035), 0.075, GOLD, F_SERIF)
c.text("break glass. (there is no glass)", (0, -0.055), 0.045, GOLD, F_SERIF_I)
m_sword_plaque = c.render(P("lbl_sword_plaque"), 512, grime=0.3, scratches=False)

# --- berile romanesti
c = Card(0.67, (0.93, 0.85, 0.55))
c.rect((0, 0), (1.3, 0.55), (0.60, 0.05, 0.05)); c.rect((0, 0), (1.3, 0.50), (0.93, 0.85, 0.55))
c.text("URSUS", (0, 0.06), 0.20, (0.60, 0.05, 0.05), F_SERIF)
c.text("PREMIUM", (0, -0.12), 0.07, (0.35, 0.25, 0.08), F_BOLD)
m_lbl_ursus = c.render(P("lbl_ursus"), 256, grime=0.15, scratches=False)

c = Card(0.67, (0.95, 0.95, 0.92))
c.rect((0, 0.27), (1.3, 0.08), (0.05, 0.40, 0.18)); c.rect((0, -0.27), (1.3, 0.08), (0.05, 0.40, 0.18))
c.text("Timișoreana", (0, 0.04), 0.15, (0.05, 0.40, 0.18), F_SCRIPT)
c.text("LAGER BEER", (0, -0.14), 0.06, (0.10, 0.10, 0.10), F_BOLD)
m_lbl_timi = c.render(P("lbl_timisoreana"), 256, grime=0.15, scratches=False)

c = Card(0.67, (0.05, 0.12, 0.35))
c.rect((0, 0.25), (1.3, 0.04), (0.75, 0.10, 0.10)); c.rect((0, -0.25), (1.3, 0.04), (0.75, 0.10, 0.10))
c.text("Bergenbier", (0, 0.04), 0.16, WHITE, F_BOLD)
c.text("LAGER BEER", (0, -0.14), 0.06, (0.85, 0.75, 0.40), F_BOLD)
m_lbl_bergen = c.render(P("lbl_bergenbier"), 256, grime=0.15, scratches=False)

c = Card(0.72, (0.05, 0.35, 0.12))                                   # doza Ciuc: tot inconjurul dozei
for x in (-0.25, 0.25):
    c.poly([(x - 0.18, -0.10), (x - 0.06, 0.05), (x + 0.02, -0.03), (x + 0.10, 0.08), (x + 0.20, -0.10)],
           (0.80, 0.85, 0.80))                                          # muntii
    c.text("CIUC", (x, 0.16), 0.13, WHITE, F_IMPACT)
    c.text("PREMIUM", (x, -0.18), 0.05, (0.85, 0.85, 0.80), F_BOLD)
m_lbl_ciuc = c.render(P("lbl_ciuc"), 512, grime=0.1, scratches=False)

# --- frigiderul de racoritoare: reclama de sus + etichetele sticlelor
COKE_RED = (0.78, 0.04, 0.06)
c = Card(0.25, COKE_RED)
c.polyline([(-0.48, -0.07), (-0.2, -0.10), (0.1, -0.06), (0.48, -0.09)], 0.012, WHITE)   # valul alb
c.text("Coca-Cola", (0, 0.02), 0.14, (0.98, 0.97, 0.95), F_SCRIPT)
m_coke_header = c.render(P("lbl_coke_header"), 512, grime=0.08, scratches=False)

def wrap_label(name, bg, fg, title, fnt, stripe=None, aspect=0.30):
    """Eticheta care inconjoara toata sticla: logo-ul apare de doua ori."""
    c = Card(aspect, bg)   # inaltime / circumferinta sticlei
    if stripe:
        c.rect((0, -aspect * 0.36), (1.3, aspect * 0.1), stripe)
    for x in (-0.25, 0.25):
        c.text(title, (x, 0.01), aspect * 0.33, fg, fnt)
    return c.render(P(name), 512, grime=0.08, scratches=False)

m_lbl_coke = wrap_label("lbl_coke", COKE_RED, (0.98, 0.97, 0.95), "Coca-Cola", F_SCRIPT, WHITE, aspect=0.20)
m_lbl_sprite = wrap_label("lbl_sprite", (0.05, 0.45, 0.20), (0.98, 0.95, 0.30), "Sprite", F_IMPACT, (0.15, 0.35, 0.70))
m_lbl_fanta = wrap_label("lbl_fanta", (0.10, 0.20, 0.65), (1.00, 0.55, 0.08), "Fanta", F_IMPACT, (0.35, 0.65, 0.15))


# =====================================================================
# B. GEOMETRIA
# =====================================================================
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

G = {}
def g(name, mat, keep_uv=False):
    if name not in G:
        G[name] = Group(name, mat, keep_uv)
    return G[name]

def glass(name, c1, c2=None):
    return solid(name, OUT, c1, c2 or tuple(min(1, v * 1.4) for v in c1), base=6)

m_amber = glass("glass_amber", (0.20, 0.09, 0.03))       # whiskey (lichid + sticla)
m_clear = glass("glass_clear", (0.55, 0.62, 0.62), (0.72, 0.80, 0.80))
m_vodka = glass("glass_frosted", (0.70, 0.72, 0.72), (0.85, 0.87, 0.87))
m_green = glass("glass_green", (0.04, 0.16, 0.06))
m_brown = glass("glass_brown", (0.16, 0.07, 0.02))
m_blue = glass("glass_blue", (0.05, 0.25, 0.55))
m_pink = glass("glass_pink", (0.45, 0.10, 0.30))
m_pet = glass("pet_palinca", (0.72, 0.68, 0.45), (0.85, 0.82, 0.60))
m_black = solid("cap_black", OUT, (0.02, 0.02, 0.02), (0.07, 0.07, 0.07))
m_gold = solid("cap_gold", OUT, (0.45, 0.33, 0.10), (0.75, 0.60, 0.25), base=10)
m_red = solid("cap_red", OUT, (0.45, 0.04, 0.04), (0.65, 0.08, 0.06))
m_steel = solid("steel", OUT, (0.35, 0.35, 0.36), (0.60, 0.60, 0.62), base=12, grime=0.3)
m_dust = solid("dust", OUT, (0.35, 0.33, 0.30), (0.48, 0.45, 0.40), base=20)
m_glass_t = solid("glassware", OUT, (0.70, 0.80, 0.82), (0.85, 0.92, 0.94), base=6)
m_coin = solid("coins", OUT, (0.50, 0.40, 0.18), (0.75, 0.65, 0.35), base=16)
m_bill = solid("bills", OUT, (0.35, 0.45, 0.35), (0.55, 0.65, 0.50), base=16)

# ---------------------------------------------------------------- strungul
def _mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def lathe(group, prof, loc, n=20, sy=1.0):
    """Profil [(raza, inaltime), ...] rotit in jurul axei Z; loc = unde sta fundul."""
    verts, faces = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((loc[0] + max(r, 0.0005) * math.cos(a), loc[1] + sy * max(r, 0.0005) * math.sin(a), loc[2] + z))
    for j in range(len(prof) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return group._finish(_mesh("lathe", verts, faces))

def band(group, r, z0, z1, loc, a_center, arc, n=16):
    """Eticheta curbata: bucata de cilindru, cu imaginea intinsa pe ea (UV 0..1)."""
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

FRONT = -math.pi / 2          # sticlele "se uita" spre -Y (spre tejghea)

def jitter():
    return FRONT + math.radians(random.uniform(-18, 18))

# ------------------------------------------------------------- sticlele
def bottle_jd(x, y, z):
    """Sticla patrata de Jack Daniel's."""
    with frame((x, y, z), random.uniform(-12, 12)):
        b = g("glass_amber", m_amber)
        b.box((0.085, 0.085, 0.17), (0, 0, 0.085))
        b.cone(0.06, 0.017, 0.045, (0, 0, 0.1925), rot=(0, 0, math.radians(45)), verts=4)
        b.cyl(0.016, 0.05, (0, 0, 0.24))
        g("cap_black", m_black).cyl(0.019, 0.03, (0, 0, 0.275))
        g("lbl_jack", m_lbl_jd, keep_uv=True).plane((0.074, 0.084), (0, -0.0435, 0.095), rot=(R90, 0, 0))
        g("lbl_jack", m_lbl_jd, keep_uv=True).plane((0.05, 0.02), (0, -0.0201, 0.235), rot=(R90 + 0.35, 0, 0))

def bottle_round(x, y, z, glass_mat, prof, cap_mat, cap_r, label=None, lbl_r=None, lbl_z=(0.05, 0.15), arc=150):
    top = prof[-1][1]
    lathe(g(glass_mat.name, glass_mat), prof, (x, y, z))
    g(cap_mat.name, cap_mat).cyl(cap_r, 0.028, (x, y, z + top + 0.012))
    if label:
        band(g(label.name, label, keep_uv=True), lbl_r, lbl_z[0], lbl_z[1], (x, y, z), jitter(), math.radians(arc))

PROF_GIN = [(0, 0), (0.041, 0.0), (0.0425, 0.006), (0.0425, 0.19), (0.036, 0.23), (0.017, 0.255),
            (0.016, 0.285), (0.019, 0.29), (0.0, 0.29)]
PROF_VODKA = [(0, 0), (0.035, 0.0), (0.037, 0.006), (0.037, 0.21), (0.030, 0.25), (0.015, 0.27),
              (0.014, 0.305), (0.0, 0.305)]
PROF_WINE = [(0, 0), (0.037, 0.0), (0.039, 0.006), (0.039, 0.18), (0.030, 0.22), (0.015, 0.25),
             (0.014, 0.30), (0.0, 0.30)]
PROF_FAT = [(0, 0), (0.045, 0.0), (0.047, 0.008), (0.047, 0.15), (0.040, 0.19), (0.018, 0.21),
            (0.017, 0.255), (0.0, 0.255)]
PROF_PET = [(0, 0), (0.035, 0.0), (0.040, 0.02), (0.040, 0.05), (0.037, 0.06), (0.040, 0.07),
            (0.040, 0.17), (0.030, 0.22), (0.014, 0.25), (0.014, 0.27), (0.0, 0.27)]
PROF_CHAMP = [(0, 0), (0.044, 0.0), (0.046, 0.01), (0.046, 0.19), (0.035, 0.24), (0.016, 0.27),
              (0.016, 0.31), (0.0, 0.31)]

def bottle_gin(x, y, z):
    bottle_round(x, y, z, m_clear, PROF_GIN, m_red, 0.02, m_lbl_gin, 0.0435, (0.05, 0.16), 150)

def bottle_vodka(x, y, z):
    bottle_round(x, y, z, m_vodka, PROF_VODKA, m_red, 0.017, m_lbl_vodka, 0.0378, (0.06, 0.18), 160)

def bottle_palinca(x, y, z):
    bottle_round(x, y, z, m_pet, PROF_PET, m_red, 0.016, m_lbl_palinca, 0.0408, (0.08, 0.15), 120)

def bottle_champagne(x, y, z):
    bottle_round(x, y, z, m_green, PROF_CHAMP, m_gold, 0.019, m_lbl_champ, 0.0468, (0.06, 0.15), 110)
    lathe(g("cap_gold", m_gold), [(0.017, 0.25), (0.018, 0.30), (0.0, 0.325)], (x, y, z))   # folia aurie

def bottle_generic(x, y, z):
    gl = random.choice([m_amber, m_brown, m_green, m_blue, m_pink, m_clear])
    prof = random.choice([PROF_WINE, PROF_FAT, PROF_GIN])
    lbl = random.choice(GENERIC)
    r = prof[3][0] + 0.0008
    bottle_round(x, y, z, gl, prof, random.choice([m_black, m_gold, m_red]), prof[-2][0] + 0.003,
                 lbl, r, (0.04, 0.13), 130)

def dust_line(x0, x1, y, z):
    g("dust", m_dust).box((x1 - x0, 0.25, 0.002), ((x0 + x1) / 2, y, z + 0.001))

def trophy(x, y, z):
    gd = g("cap_gold", m_gold)
    g("cap_black", m_black).box((0.12, 0.10, 0.05), (x, y, z + 0.025))
    gd.cyl(0.012, 0.08, (x, y, z + 0.09))
    lathe(gd, [(0.0, 0.0), (0.02, 0.0), (0.05, 0.05), (0.065, 0.12), (0.06, 0.13), (0.0, 0.13)], (x, y, z + 0.13))
    for s in (-1, 1):
        gd.torus(0.03, 0.006, (x + s * 0.07, y, z + 0.21), rot=(R90, 0, 0))
    g("lbl_plaque", m_plaque, keep_uv=True).plane((0.10, 0.05), (x, y - 0.0505, z + 0.025), rot=(R90, 0, 0))

# ---------------------------------------------------------------- rafturile
Y_SHELF = 10.77
SHELF_Z = (1.42, 1.82, 2.22)

def fill(z, start, end, pattern):
    """Pune sticle de la x=start la x=end, dupa un tipar de (functie, latime)."""
    x, k = start, 0
    while x < end:
        fn, w = pattern[k % len(pattern)]
        if fn is not None:
            fn(x + w / 2, Y_SHELF + random.uniform(-0.03, 0.04), z)
        x += w
        k += 1

# ------------------------------------------- craniul, palaria de cowboy, sabia
import pg_tools
m_bone = solid("bone", OUT, (0.62, 0.56, 0.44), (0.84, 0.80, 0.68), base=10, grime=0.45)
m_socket = solid("socket_dark", OUT, (0.03, 0.02, 0.02), (0.08, 0.06, 0.05))
m_felt = solid("hat_felt", OUT, (0.30, 0.20, 0.11), (0.48, 0.34, 0.20), base=12, grime=0.45, size=256)
m_leather = solid("hat_band", OUT, (0.10, 0.06, 0.03), (0.18, 0.11, 0.06), base=16)
m_blade = solid("sword_blade", OUT, (0.55, 0.57, 0.60), (0.82, 0.84, 0.86), base=24, grime=0.15)
m_wood_dark = solid("wood_dark", OUT, (0.10, 0.05, 0.02), (0.22, 0.12, 0.05), base=14, grime=0.3)
m_wrap = solid("sword_wrap", OUT, (0.02, 0.02, 0.03), (0.10, 0.08, 0.12), base=30)

def skull(x, y, z):
    """Craniu (cu ochelari de soare, ca Mosul), cu fata spre tejghea."""
    with frame((x, y, z), random.uniform(-20, 20), 1.3):          # 30% mai mare
        b = g("bone", m_bone)
        b.sphere(0.07, (0, 0.005, 0.095), scale=(0.88, 1.05, 0.92))     # cutia craniana
        b.sphere(0.05, (0, -0.035, 0.05), scale=(1.0, 0.9, 0.85))       # fata
        b.sphere(0.035, (0, -0.045, 0.02), scale=(1.1, 0.9, 0.6))       # falca
        d = g("socket_dark", m_socket)
        for s in (-1, 1):
            d.sphere(0.017, (s * 0.024, -0.077, 0.068), scale=(1, 0.5, 1.1))   # orbitele
        d.cone(0.01, 0.0, 0.016, (0, -0.083, 0.042), rot=(R90, 0, 0), verts=3)  # nasul
        for k in range(6):                                              # dintii
            b.box((0.008, 0.006, 0.012), (-0.02 + k * 0.008, -0.079, 0.024))
        sg = g("cap_black", m_black)                                    # ochelarii de soare
        for s in (-1, 1):
            sg.scaled_cyl(0.019, 0.003, (s * 0.025, -0.086, 0.07), (1, 1, 0.75), rot=(R90, 0, 0))
        sg.box((0.016, 0.003, 0.004), (0, -0.087, 0.074))
        for s in (-1, 1):
            sg.box((0.003, 0.07, 0.004), (s * 0.058, -0.05, 0.074))

SK = (skull, 0.20)

# ------------------------------------------- flamingo-ul si pusculita-porc
m_pink = solid("flamingo_pink", OUT, (0.85, 0.30, 0.48), (0.98, 0.45, 0.62), base=8, grime=0.15)
m_pink_dark = solid("flamingo_wing", OUT, (0.70, 0.18, 0.35), (0.85, 0.28, 0.45), base=8)
m_beak = solid("flamingo_beak", OUT, (0.85, 0.80, 0.72), (0.95, 0.90, 0.82))
m_pig = solid("pig_ceramic", OUT, (0.88, 0.55, 0.62), (0.97, 0.70, 0.76), base=6, grime=0.1)

def flamingo(x, y, z):
    """Flamingo de gradina (din plastic roz), pe un picior - celalalt e strans sub burta.
    Il construim din profil (corpul pe axa X), ca sa se vada bine din bar."""
    with frame((x, y, z), 180 + random.uniform(-15, 15), 1.2):    # "mare": 20% peste marimea reala
        p, pd, bk, k = g("flamingo_pink", m_pink), g("flamingo_wing", m_pink_dark), \
                       g("flamingo_beak", m_beak), g("cap_black", m_black)
        p.segment((0.0, 0.0, 0.0), (0.01, 0.0, 0.13), 0.006)            # piciorul pe care sta
        p.segment((0.01, 0.0, 0.13), (0.0, 0.0, 0.24), 0.006)
        p.sphere(0.009, (0.01, 0.0, 0.13))                               # genunchiul (indoit invers :)
        p.cone(0.025, 0.004, 0.012, (0.012, 0.0, 0.006), scale=(1.4, 1, 1))   # laba
        p.segment((0.0, 0.01, 0.24), (-0.03, 0.01, 0.17), 0.006)        # piciorul strans
        p.segment((-0.03, 0.01, 0.17), (0.02, 0.01, 0.20), 0.006)
        p.sphere(0.095, (0.0, 0.0, 0.30), scale=(1.5, 0.8, 0.8))        # corpul
        p.cone(0.05, 0.005, 0.10, (-0.17, 0.0, 0.33), rot=(0, -R90 - 0.35, 0), scale=(1, 0.6, 1))  # coada
        for s in (-1, 1):
            pd.sphere(0.07, (-0.02, s * 0.065, 0.31), scale=(1.5, 0.3, 0.7))   # aripile
        neck = [(0.12, 0.0, 0.33), (0.17, 0.0, 0.40), (0.16, 0.0, 0.48), (0.10, 0.0, 0.53),
                (0.09, 0.0, 0.59), (0.13, 0.0, 0.63)]
        for a, b in zip(neck, neck[1:]):                                 # gatul in forma de S
            p.segment(a, b, 0.017)
            p.sphere(0.017, b)
        p.sphere(0.03, (0.15, 0.0, 0.64))                                # capul
        bk.segment((0.17, 0.0, 0.645), (0.205, 0.0, 0.625), 0.011)       # ciocul, indoit in jos
        k.segment((0.205, 0.0, 0.625), (0.215, 0.0, 0.595), 0.008)       # varful negru
        for s in (-1, 1):
            k.sphere(0.006, (0.155, s * 0.027, 0.652))                   # ochii

def piggy_bank(x, y, z):
    """Pusculita-porc din ceramica, cu o moneda blocata in fanta."""
    with frame((x, y, z), random.uniform(-25, 25)):
        pg = g("pig_ceramic", m_pig)
        pg.sphere(0.08, (0, 0, 0.085), scale=(0.85, 1.1, 0.8))           # corpul
        pg.cyl(0.03, 0.03, (0, -0.095, 0.085), rot=(R90, 0, 0))          # ratul
        k = g("cap_black", m_black)
        for s in (-1, 1):
            k.sphere(0.006, (s * 0.011, -0.11, 0.087))                   # narile
            k.sphere(0.007, (s * 0.03, -0.072, 0.118))                   # ochii
            pg.cone(0.022, 0.003, 0.04, (s * 0.042, -0.035, 0.145), rot=(0.4, s * 0.35, 0))   # urechile
        for sx in (-1, 1):
            for sy in (-1, 1):
                pg.cyl(0.017, 0.035, (sx * 0.038, sy * 0.05, 0.0175))  # picioarele
        pg.torus(0.012, 0.004, (0, 0.092, 0.10), rot=(R90, 0, 0))        # codita incolacita
        k.box((0.045, 0.006, 0.004), (0, 0.0, 0.149))                    # fanta
        g("cap_gold", m_gold).cyl(0.014, 0.003, (0, 0.0, 0.158), rot=(0, R90, 0))   # moneda blocata

PIG, FLA = (piggy_bank, 0.22), (flamingo, 0.30)

def cowboy_hat(hx, hy, hz, tilt=0.18):
    """Palarie de cowboy agatata intr-un cui pe perete: borul lipit de perete, calota spre camera.
    O construim 'in picioare' (calota in sus) si o rotim cu o matrice: Rx(90) culca palaria pe perete."""
    old = pg_tools.FRAME
    pg_tools.FRAME = (Matrix.Translation((hx, hy, hz)) @ Matrix.Rotation(tilt, 4, "Y")
                      @ Matrix.Rotation(R90, 4, "X"))
    felt = g("hat_felt", m_felt)
    # borul: un inel de la r=0.09 la r=0.19, ridicat pe laterale (cos^2), cu doua fete
    n, rings = 32, [0.085, 0.12, 0.155, 0.19]
    verts, faces = [], []
    for side, dz in ((0, 0.0), (1, -0.006)):
        for r in rings:
            for i in range(n):
                a = 2 * math.pi * i / n
                t = (r - rings[0]) / (rings[-1] - rings[0])
                lift = 0.055 * t * t * math.cos(a) ** 2 + 0.008
                verts.append((r * math.cos(a), 0.85 * r * math.sin(a), lift + dz))
    for side in (0, 1):
        base = side * len(rings) * n
        for j in range(len(rings) - 1):
            for i in range(n):
                q = (base + j * n + i, base + j * n + (i + 1) % n,
                     base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i)
                faces.append(q if side == 0 else q[::-1])
    for i in range(n):                                                   # marginea borului
        o, u = (len(rings) - 1) * n + i, len(rings) * n + (len(rings) - 1) * n + i
        o2, u2 = (len(rings) - 1) * n + (i + 1) % n, len(rings) * n + (len(rings) - 1) * n + (i + 1) % n
        faces.append((o, u, u2, o2))
    felt._finish(_mesh("brim", verts, faces))
    # calota: profil strunjit, turtita pe Y (ca o palarie adevarata), cu o adancitura sus
    crown = lathe(felt, [(0.088, 0.0), (0.092, 0.03), (0.088, 0.10), (0.075, 0.13), (0.03, 0.125),
                         (0.0, 0.112)], (0, 0, 0), sy=0.85)
    g("hat_band", m_leather).scaled_cyl(0.0905, 0.022, (0, 0, 0.022), (1, 0.85, 1))
    g("cap_gold", m_gold).sphere(0.01, (0.0, -0.078, 0.022))               # o "concha" de metal
    pg_tools.FRAME = old
    g("wood_handle_peg", m_wood_dark).segment((hx, hy, hz + 0.06), (hx, hy - 0.06, hz + 0.065), 0.008)

def wall_sword(cx, y, z):
    """Katana pe doua suporturi de lemn, prinsa de perete, cu o placuta dedesubt."""
    wd = g("wood_dark", m_wood_dark)
    for dx in (-0.28, 0.28):                                            # suporturile (in forma de U)
        wd.box((0.04, 0.09, 0.03), (cx + dx, y - 0.045, z - 0.03))
        wd.box((0.04, 0.02, 0.06), (cx + dx, y - 0.085, z - 0.005))
    bl = g("sword_blade", m_blade)
    bl.box((0.72, 0.004, 0.028), (cx + 0.12, y - 0.055, z))             # lama
    bl.cone(0.014, 0.0, 0.05, (cx + 0.505, y - 0.055, z + 0.004), rot=(0, R90, 0), scale=(1, 0.15, 1))  # varful
    g("cap_gold", m_gold).scaled_cyl(0.035, 0.008, (cx - 0.245, y - 0.055, z), (1, 0.8, 1), rot=(0, R90, 0))  # garda
    wr = g("sword_wrap", m_wrap)
    wr.box((0.25, 0.026, 0.03), (cx - 0.38, y - 0.055, z))              # manerul
    for k in range(8):                                                  # infasuratura in romburi
        wr.box((0.012, 0.028, 0.032), (cx - 0.48 + k * 0.028, y - 0.055, z), rot=(0.6, 0, 0))
    g("cap_gold", m_gold).box((0.012, 0.03, 0.032), (cx - 0.508, y - 0.055, z))
    wd.box((0.34, 0.012, 0.09), (cx, y - 0.006, z - 0.14))              # placuta
    g("lbl_sword_plaque", m_sword_plaque, keep_uv=True).plane((0.32, 0.086), (cx, y - 0.0125, z - 0.14),
                                                              rot=(R90, 0, 0))

GAP = (None, 0.10)
J, V, Gn, Gen = (bottle_jd, 0.105), (bottle_vodka, 0.088), (bottle_gin, 0.098), (bottle_generic, 0.11)
PAL, CH = (bottle_palinca, 0.10), (bottle_champagne, 0.11)

# raftul 1 (la nivelul ochilor): "vedetele"
fill(SHELF_Z[0], 3.30, 8.30, [J, J, J, J, J, GAP, V, V, V, V, V, GAP, Gn, Gn, Gn, Gn, GAP,
                              Gen, Gen, Gen, PIG, J, J, GAP, Gen, Gen, Gen, GAP, V, V, Gn, Gen, Gen, Gen])
# raftul 2: amestec + palinca
fill(SHELF_Z[1], 3.35, 8.30, [Gen, Gen, Gen, GAP, PAL, PAL, GAP, Gen, Gen, V, V, GAP, Gn, Gn, Gen,
                              Gen, GAP, J, J, J, GAP, Gen, Gen, Gen, SK, Gen, Gen, V, Gen, Gen, Gen])
# raftul 3 (sus, prafuit): putine sticle, sampania, trofeul
fill(SHELF_Z[2], 3.40, 8.30, [Gen, Gen, GAP, GAP, CH, GAP, GAP, GAP, Gen, GAP, Gen, Gen, GAP, FLA,
                              GAP, Gen, GAP, Gen, GAP, GAP, GAP, Gen, Gen])
trophy(6.15, Y_SHELF, SHELF_Z[2])
cowboy_hat(8.66, 10.915, 2.02)                       # agatata langa capatul rafturilor
with frame((5.80, 10.93, 2.90), 0, 1.4):              # sabia, deasupra rafturilor, de 1.4 ori mai mare
    wall_sword(0, 0, 0)
for z in SHELF_Z:
    dust_line(3.22, 8.38, Y_SHELF, z)

# -------------------------------------------------- dulapul de jos (z = 0.90)
Z_CAB, Y_CAB = 0.90, 10.62
gw = g("glassware", m_glass_t)
for i in range(10):                                   # halbe intoarse cu gura in jos
    x = 3.45 + (i % 5) * 0.115
    y = Y_CAB - 0.08 + (i // 5) * 0.13
    lathe(gw, [(0.0, 0.0), (0.042, 0.0), (0.045, 0.01), (0.040, 0.15), (0.043, 0.155), (0.0, 0.155)], (x, y, Z_CAB))
    gw.torus(0.035, 0.008, (x + 0.05, y, Z_CAB + 0.075), rot=(R90, 0, 0), scale=(0.6, 1, 1))
for i in range(12):                                   # paharele de shot
    x = 7.45 + (i % 6) * 0.065
    y = Y_CAB - 0.06 + (i // 6) * 0.08
    lathe(gw, [(0.0, 0.0), (0.020, 0.0), (0.024, 0.06), (0.0, 0.06)], (x, y, Z_CAB))
# o sticla de Jack deschisa pe dulap (barmanul isi toarna si el)
bottle_jd(5.05, Y_CAB - 0.10, Z_CAB)
dust_line(3.22, 8.38, Y_CAB + 0.02, Z_CAB)

shelf_objs = [grp.join() for name, grp in G.items() if name != "glassware"]
glass_objs = [G["glassware"].join()]
export_obj(shelf_objs, os.path.join(OUT, "shelf_bottles.obj"))
export_obj(glass_objs, os.path.join(OUT, "glassware.obj"))
for o in shelf_objs + glass_objs:
    bpy.data.objects.remove(o)
G.clear()

# =====================================================================
# C. FRIGIDERELE (lipite de peretele din spate, intre colt si usa bucatariei)
#    - frigiderul de bere (negru), x 1.28..1.92
#    - frigiderul Coca-Cola (rosu), x 0.54..1.18 - sticlele lui NU sunt in .obj:
#      le desenam din cod, una cate una, ca sa putem lua cate una "in mana"
# =====================================================================
FY = 10.93                      # fata peretelui din spate
W, D, H = 0.64, 0.62, 1.90
LEVELS = [0.105, 0.48, 0.88, 1.28]          # inaltimea fiecarui raft (primul = fundul)
COLS = [-0.225 + k * 0.09 for k in range(6)]

m_paint_black = solid("fridge_paint_black", OUT, (0.02, 0.02, 0.022), (0.07, 0.07, 0.075), base=8, grime=0.3)
m_paint_red = solid("fridge_paint_red", OUT, (0.55, 0.03, 0.04), (0.72, 0.06, 0.06), base=8, grime=0.2)
m_grille = solid("fridge_grille", OUT, (0.03, 0.03, 0.03), (0.10, 0.10, 0.10), base=20)
m_liner = solid("fridge_liner", OUT, (0.78, 0.84, 0.88), (0.90, 0.94, 0.97), base=6)
m_led = solid("fridge_led", OUT, (0.85, 0.95, 1.00))
m_timi_g = glass("glass_beer_brown", (0.22, 0.10, 0.03))
m_can = solid("can_green", OUT, (0.05, 0.30, 0.10), (0.08, 0.40, 0.14))
m_can_top = solid("can_top", OUT, (0.55, 0.55, 0.57), (0.75, 0.75, 0.77), base=10)

PROF_BEER = [(0, 0), (0.030, 0.0), (0.032, 0.006), (0.032, 0.14), (0.026, 0.17), (0.013, 0.20),
             (0.012, 0.225), (0.0, 0.225)]

def fridge_body(prefix, paint_mat, header=None):
    """Corpul, interiorul luminat si rafturile de sarma (in cadrul curent: spatele pe perete)."""
    paint = g(prefix + "_paint", paint_mat)
    paint.box((0.03, D, H), (-W / 2 + 0.015, -D / 2, H / 2))            # peretii laterali
    paint.box((0.03, D, H), (W / 2 - 0.015, -D / 2, H / 2))
    paint.box((W, D, 0.05), (0, -D / 2, H - 0.025))                    # capacul
    paint.box((W, 0.03, H), (0, -0.015, H / 2))                        # spatele
    g(prefix + "_grille", m_grille).box((W - 0.06, D - 0.04, 0.10), (0, -D / 2 - 0.02, 0.05))
    st = g(prefix + "_steel", m_steel)
    for k in range(6):                                                 # fantele grilajului
        st.box((W - 0.10, 0.004, 0.008), (0, -D - 0.002, 0.02 + k * 0.014))
    if header:                                                         # reclama luminoasa de sus
        paint.box((W, 0.16, 0.20), (0, -D + 0.08, H + 0.10))
        g(prefix + "_header", header, keep_uv=True).plane((W - 0.03, 0.17), (0, -D - 0.001, H + 0.10),
                                                          rot=(R90, 0, 0))
    liner = g(prefix + "_liner", m_liner)
    liner.box((W - 0.06, 0.004, H - 0.16), (0, -0.032, 0.10 + (H - 0.16) / 2))
    liner.box((0.004, D - 0.04, H - 0.16), (-W / 2 + 0.032, -D / 2, 0.10 + (H - 0.16) / 2))
    liner.box((0.004, D - 0.04, H - 0.16), (W / 2 - 0.032, -D / 2, 0.10 + (H - 0.16) / 2))
    liner.box((W - 0.06, D - 0.04, 0.004), (0, -D / 2, H - 0.052))
    liner.box((W - 0.06, D - 0.04, 0.004), (0, -D / 2, 0.102))
    led = g(prefix + "_led", m_led)
    for s in (-1, 1):
        led.box((0.012, 0.012, H - 0.25), (s * (W / 2 - 0.045), -D + 0.06, 0.10 + (H - 0.16) / 2))
    led.box((W - 0.10, 0.012, 0.012), (0, -D + 0.06, H - 0.07))
    for zr in LEVELS[1:]:                                              # rafturile de sarma
        for yy in (-D + 0.07, -0.06):
            st.segment((-W / 2 + 0.035, yy, zr), (W / 2 - 0.035, yy, zr), 0.004)
        for k in range(14):
            xx = -W / 2 + 0.05 + k * (W - 0.10) / 13
            st.segment((xx, -D + 0.07, zr), (xx, -0.06, zr), 0.002)

def export_fridge(prefix):
    glow_names = [prefix + s for s in ("_liner", "_led", "_header")]
    body = [grp.join() for name, grp in G.items() if name not in glow_names]
    glow = [G[n].join() for n in glow_names if n in G]
    export_obj(body, os.path.join(OUT, prefix + ".obj"))
    export_obj(glow, os.path.join(OUT, prefix + "_glow.obj"))
    for o in body + glow:
        bpy.data.objects.remove(o)
    G.clear()

def fridge_door(prefix, paint_mat, side):
    """Usa, cu BALAMAUA in origine. side = -1: balamaua in dreapta, foaia spre -X;
    side = +1: balamaua in stanga, foaia spre +X. Geamul priveste spre -Y."""
    DH, DZ = 1.76, 0.11
    door, gls = Group(prefix + "_door", paint_mat), Group(prefix + "_glass", m_glass_t)
    door.box((0.05, 0.04, DH), (side * (W - 0.025), -0.02, DZ + DH / 2))
    door.box((0.05, 0.04, DH), (side * 0.025, -0.02, DZ + DH / 2))
    door.box((W, 0.04, 0.06), (side * W / 2, -0.02, DZ + DH - 0.03))
    door.box((W, 0.04, 0.06), (side * W / 2, -0.02, DZ + 0.03))
    gls.box((W - 0.10, 0.008, DH - 0.12), (side * W / 2, -0.02, DZ + DH / 2))
    hd = Group(prefix + "_handle", m_steel)
    hx = side * (W - 0.03)
    hd.segment((hx, -0.075, DZ + 0.55), (hx, -0.075, DZ + 1.15), 0.012)
    for zz in (DZ + 0.58, DZ + 1.12):
        hd.segment((hx, -0.04, zz), (hx, -0.075, zz), 0.008)
    objs = [door.join(), hd.join()]
    export_obj(objs, os.path.join(OUT, prefix + "_door.obj"))
    gl = gls.join()
    export_obj([gl], os.path.join(OUT, prefix + "_glass.obj"))
    for o in objs + [gl]:
        bpy.data.objects.remove(o)

# ---------------------------------------------------- 1. frigiderul de BERE (negru)
BEER_X = 1.60
with frame((BEER_X, FY, 0)):
    fridge_body("fridge", m_paint_black)
    for lvl, zr in enumerate(LEVELS):
        for yy in (-D + 0.13, -D + 0.23, -D + 0.33):
            for xx in COLS:
                xx += random.uniform(-0.006, 0.006)
                if random.random() < 0.12:                             # cateva lipsesc (au fost baute)
                    continue
                zz = zr + 0.004
                if lvl == 3:                                           # doze Ciuc, cate doua una peste alta
                    for k in range(2):
                        z1 = zz + k * 0.17
                        g("can_green", m_can).cyl(0.033, 0.16, (xx, yy, z1 + 0.08))
                        band(g("lbl_ciuc", m_lbl_ciuc, keep_uv=True), 0.0338, 0.012, 0.148, (xx, yy, z1),
                             FRONT + random.uniform(-0.4, 0.4), 2 * math.pi, n=24)
                        g("can_top", m_can_top).cyl(0.029, 0.01, (xx, yy, z1 + 0.165))
                    continue
                gl, lbl = [(m_green, m_lbl_bergen), (m_timi_g, m_lbl_timi), (m_brown, m_lbl_ursus)][lvl]
                bottle_round(xx, yy, zz, gl, PROF_BEER, m_gold, 0.0135, lbl, 0.0328, (0.04, 0.115), 200)
export_fridge("fridge")
fridge_door("fridge", m_paint_black, -1)

# ---------------------------------------------------- 2. frigiderul COCA-COLA (rosu)
COKE_X = 0.86
with frame((COKE_X, FY, 0)):
    fridge_body("coke_fridge", m_paint_red, header=m_coke_header)
export_fridge("coke_fridge")
fridge_door("coke_fridge", m_paint_red, +1)

# --- cele 3 tipuri de sticla, fiecare intr-un .obj separat, cu originea la FUND
PROF_COKE = [(0, 0), (0.026, 0.0), (0.029, 0.008), (0.030, 0.03), (0.027, 0.05), (0.030, 0.075),
             (0.031, 0.10), (0.026, 0.13), (0.018, 0.16), (0.012, 0.185), (0.0115, 0.20), (0.0, 0.20)]
PROF_SODA = [(0, 0), (0.027, 0.0), (0.029, 0.008), (0.029, 0.12), (0.022, 0.15), (0.013, 0.18),
             (0.012, 0.20), (0.0, 0.20)]
DRINKS = [  # nume, sticla (culoarea lichidului), profil, capac, eticheta, raza etichetei, z etichetei
    ("coke_bottle", glass("glass_coke", (0.10, 0.04, 0.02)), PROF_COKE, m_red, m_lbl_coke, 0.0318, (0.066, 0.106)),
    ("sprite_bottle", glass("glass_sprite", (0.30, 0.60, 0.35)), PROF_SODA, m_green, m_lbl_sprite, 0.0298, (0.05, 0.11)),
    ("fanta_bottle", glass("glass_fanta", (0.90, 0.42, 0.04), (1.0, 0.60, 0.15)), PROF_SODA,
     solid("cap_blue", OUT, (0.08, 0.15, 0.55)), m_lbl_fanta, 0.0298, (0.05, 0.11)),
]
for name, gl, prof, cap, lbl, lr, lz in DRINKS:
    G.clear()
    lathe(g(name + "_glass", gl), prof, (0, 0, 0))
    g(name + "_cap", cap).cyl(0.0135, 0.016, (0, 0, prof[-1][1] + 0.006))
    band(g(name + "_label", lbl, keep_uv=True), lr, lz[0], lz[1], (0, 0, 0), FRONT, 2 * math.pi, n=24)
    objs = [grp.join() for grp in G.values()]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)
G.clear()

# --- locurile sticlelor din frigiderul Coca-Cola, intr-un fisier text citit de main.cpp
#     fiecare linie: tip (0 = Cola, 1 = Sprite, 2 = Fanta) si pozitia in coordonate OpenGL
#     (Blender (x, y, z) -> OpenGL (x, z, -y))
LEVEL_DRINK = [2, 1, 0, 0]                    # jos Fanta, apoi Sprite, sus Cola
with open(os.path.join(OUT, "coke_slots.txt"), "w") as f:
    for lvl, zr in enumerate(LEVELS):
        for yy in (-D + 0.13, -D + 0.23):     # randul din fata e primul
            for xx in COLS:
                bx, by, bz = COKE_X + xx, FY + yy, zr + 0.004
                f.write("%d %.4f %.4f %.4f\n" % (LEVEL_DRINK[lvl], bx, bz, -by))

# pentru verificare: tot ansamblul intr-un .blend
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for f in ("shelf_bottles", "glassware", "fridge", "fridge_glow", "coke_fridge", "coke_fridge_glow"):
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, f + ".obj"), forward_axis="NEGATIVE_Z", up_axis="Y")
for f, hx in (("fridge_door", BEER_X + W / 2), ("fridge_glass", BEER_X + W / 2),
              ("coke_fridge_door", COKE_X - W / 2), ("coke_fridge_glass", COKE_X - W / 2)):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, f + ".obj"), forward_axis="NEGATIVE_Z", up_axis="Y")
    for o in set(bpy.data.objects) - before:
        o.location = (hx, FY - D, 0)
for line in open(os.path.join(OUT, "coke_slots.txt")):
    t, x, y, z = line.split()
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, DRINKS[int(t)][0] + ".obj"),
                          forward_axis="NEGATIVE_Z", up_axis="Y")
    for o in set(bpy.data.objects) - before:
        o.location = (float(x), -float(z), float(y))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "bar_shelves.blend"))
print("DONE")
