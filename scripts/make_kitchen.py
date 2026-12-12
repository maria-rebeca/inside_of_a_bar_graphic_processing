# =====================================================================
#  make_kitchen.py - Bucataria barului (in spatele tejghelei, usa din sala mare la x 2..3)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_kitchen.py
#
#  Camera (din bar.blend): x 0 .. 6, y 11 .. 16, gresie pe jos, inaltime 3.6 m.
#  Interiorul util: x 0.15 .. 5.92, y 11.07 .. 15.85.
#
#  O bucatarie de bar folosita zi de zi: inox zgariat si unsuros, dar curata cat trebuie.
#   - peretele din spate: friteuza, aragaz cu 6 ochiuri si cuptor (oala mare, tigaie,
#     ceainic), plita pentru burgeri, masa de lucru cu microunde, butelie, frigider dublu.
#     Deasupra: o hota mare de inox cu tubul pana in tavan si doua lampi (spot).
#   - peretele din dreapta: chiuveta cu 3 cuve si vase murdare, raft cu farfurii,
#     doua pubele, ventilatorul de perete (paletele se invart din cod).
#   - peretele din stanga: rafturi din sarma cu conserve, borcane, oale mari, saci.
#   - in mijloc: masa de inox cu tocator, satar infipt, legume; deasupra ei un suport
#     agatat din tavan cu tigai si oale. Doua lampi cu neon (una palpaie).
#
#  Export in proiect/objects/kitchen/:
#    kitchen.obj        - tot ce e static
#    kitchen_glow.obj   - neonul care merge normal + lampile hotei (emisive)
#    kitchen_neon_b.obj - neonul care palpaie (emisiv, din cod)
#    burner_flames.obj  - flacarile albastre de sub oale (doar cand aragazul e pornit - tasta K)
#    pot_lid.obj        - capacul oalei mari (centrul in origine; salta cand fierbe apa)
#    kfan_blades.obj    - paletele ventilatorului (centrul in origine, se rotesc in jurul axei X)
#    steam.obj          - un "nor" mic de abur (sfera de raza 1), pentru particule
# =====================================================================
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.append(os.path.dirname(__file__))
import pg_tools
from pg_tools import *

random.seed(7)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "kitchen")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

def tex(name, rgb):
    return material(name, save_png(np.clip(rgb, 0, 1), P(name)))

def uvgrid(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (x + 0.5) / w, 1 - (y + 0.5) / h

# =====================================================================
# 1. TEXTURI CALCULATE
# =====================================================================
def brushed(c1, c2, size=256, grime=0.35, grease=0.0):
    """Inox periat: dungi fine pe orizontala + zgarieturi + murdarie / unsoare."""
    rows = rng.random((size, 1)) * 0.6 + 0.4 * noise(size, base=40)
    t = np.clip(0.5 * rows + 0.5 * noise(size, base=8), 0, 1)
    rgb = mix(c1, c2, t)
    sc = np.zeros((size, size))
    for _ in range(18):                                        # zgarieturi lungi, subtiri
        y0, x0 = rng.integers(0, size, 2)
        ln, a = rng.integers(20, 120), rng.uniform(-0.4, 0.4)
        for k in range(ln):
            x, y = (x0 + k) % size, int(y0 + k * a) % size
            sc[y, x] = 1
    rgb = rgb + 0.05 * sc[..., None]
    if grease:
        g_ = np.clip((noise(size, base=5) - 0.45) * 3, 0, 1) * grease
        rgb = rgb * (1 - g_[..., None] * np.array([0.55, 0.6, 0.75]))   # pete maronii de unsoare
    return dirt(rgb, grime, scale=4)

def mat_texture(size=256):
    """Pres de cauciuc cu gauri hexagonale, tocit."""
    u, v = uvgrid(size, size)
    gx, gy = u * 16, v * 16 * 1.15
    row = np.floor(gy)
    gx = gx + 0.5 * (row % 2)
    d = (gx % 1 - 0.5) ** 2 + (gy % 1 - 0.5) ** 2
    rgb = np.where((d < 0.09)[..., None], np.array([0.02, 0.02, 0.02]), np.array([0.10, 0.09, 0.08]))
    return dirt(rgb, 0.4, scale=4)

def grate_texture(size=128):
    """Gratarul canalului din podea: fante paralele."""
    u, v = uvgrid(size, size)
    slot = ((u * 10) % 1 < 0.55) & (v > 0.08) & (v < 0.92) & (u > 0.05) & (u < 0.95)
    return dirt(np.where(slot[..., None], np.array([0.01, 0.01, 0.01]), np.array([0.22, 0.21, 0.20])), 0.5)

def board_texture(size=256):
    """Tocator de lemn: fibre, taieturi de cutit, pete de la rosii si sfecla."""
    u, v = uvgrid(size, size)
    grain = 0.5 + 0.5 * np.sin(v * 140 + 6 * noise(size, base=6))
    rgb = mix((0.42, 0.28, 0.15), (0.58, 0.42, 0.24), grain * 0.6 + 0.4 * noise(size, base=20))
    cuts = np.zeros((size, size), bool)
    for _ in range(70):
        x0, y0 = rng.integers(10, size - 10, 2)
        a = rng.uniform(0, math.pi)
        for k in range(rng.integers(10, 50)):
            x, y = int(x0 + k * math.cos(a)) % size, int(y0 + k * math.sin(a)) % size
            cuts[y, x] = True
    rgb = np.where(cuts[..., None], rgb * 0.6, rgb)
    stain = np.clip((noise(size, base=4) - 0.6) * 4, 0, 1)
    rgb = rgb * (1 - 0.4 * stain[..., None] * np.array([0.0, 0.8, 0.7]))
    return dirt(rgb, 0.4, scale=3)

def burlap_texture(c, size=128):
    """Sac de iuta / panza: tesatura in carouri fine."""
    y, x = np.mgrid[0:size, 0:size]
    weave = 0.75 + 0.25 * ((np.sin(x * 1.6) * np.sin(y * 1.6)) > 0)
    rgb = np.array(c) * weave[..., None] * (0.85 + 0.3 * noise(size, base=10))[..., None]
    return dirt(rgb, 0.35)

def can_texture(c, size=128):
    """Eticheta de conserva fara text: o banda de culoare, o dunga deschisa, un cerc."""
    u, v = uvgrid(size, size)
    rgb = np.ones((size, size, 3)) * np.array(c)
    rgb = np.where((np.abs(v - 0.62) < 0.07)[..., None], np.array([0.75, 0.70, 0.60]), rgb)
    rgb = np.where(((((u * 4) % 1) - 0.5) ** 2 + (v - 0.35) ** 2 < 0.02)[..., None],
                   np.array(c) * 0.5 + 0.3, rgb)
    return dirt(rgb, 0.3)

def tile_wall_texture(size=256):
    """Faianta alba mica (metro) din spatele chiuvetei, ingalbenita, cu rosturi negre."""
    u, v = uvgrid(size, size)
    row = np.floor(v * 8)
    uu = (u * 4 + 0.5 * (row % 2)) % 1
    vv = (v * 8) % 1
    joint = (uu < 0.04) | (vv < 0.08)
    rgb = np.where(joint[..., None], np.array([0.12, 0.11, 0.10]), np.array([0.78, 0.76, 0.68]))
    rgb = rgb * (0.9 + 0.2 * noise(size, base=6))[..., None]
    return dirt(rgb, 0.5, scale=3)

def oven_window(size=128):
    u, v = uvgrid(size, size)
    rgb = np.ones((size, size, 3)) * 0.03
    inside = (np.abs(u - 0.5) < 0.38) & (np.abs(v - 0.5) < 0.30)
    rgb = np.where(inside[..., None], np.array([0.10, 0.07, 0.05]) * (1 + noise(size, base=6))[..., None], rgb)
    return dirt(rgb, 0.3)

m_steel = tex("steel", brushed((0.40, 0.41, 0.42), (0.62, 0.63, 0.64)))
m_steel_g = tex("steel_greasy", brushed((0.32, 0.31, 0.29), (0.55, 0.53, 0.50), grime=0.5, grease=0.9))
m_steel_dk = tex("steel_dark", brushed((0.15, 0.15, 0.16), (0.28, 0.28, 0.29), grime=0.4, grease=0.5))
m_mat = tex("rubber_mat", mat_texture())
m_grate = tex("floor_drain", grate_texture())
m_board = tex("cutting_board", board_texture())
m_sack_flour = tex("sack_flour", burlap_texture((0.72, 0.68, 0.58)))
m_sack_pot = tex("sack_potato", burlap_texture((0.42, 0.32, 0.20)))
m_tiles = tex("sink_tiles", tile_wall_texture())
m_ovenwin = tex("oven_window", oven_window())
CAN_COLS = [(0.45, 0.08, 0.06), (0.10, 0.25, 0.12), (0.12, 0.14, 0.30), (0.55, 0.42, 0.12), (0.30, 0.30, 0.28)]
m_cans = [tex("can_%d" % i, can_texture(c)) for i, c in enumerate(CAN_COLS)]

# =====================================================================
# 2. MATERIALE SIMPLE
# =====================================================================
def S(name, a, b=None, base=8, grime=0.3):
    return solid(name, OUT, a, b, base=base, grime=grime)

m_iron = S("cast_iron", (0.04, 0.04, 0.04), (0.10, 0.09, 0.08), 16, 0.4)
m_black = S("black_plastic", (0.03, 0.03, 0.03), (0.07, 0.07, 0.07), 8, 0.3)
m_wire = S("chrome_wire", (0.45, 0.45, 0.45), (0.65, 0.65, 0.64), 8, 0.4)
m_oil = S("fryer_oil", (0.30, 0.17, 0.03), (0.45, 0.28, 0.06), 10, 0.2)
m_water = S("dish_water", (0.22, 0.22, 0.18), (0.30, 0.29, 0.24), 10, 0.3)
m_patty = S("burger_patty", (0.16, 0.08, 0.04), (0.28, 0.15, 0.07), 20, 0.2)
m_bun = S("burger_bun", (0.55, 0.33, 0.12), (0.72, 0.48, 0.20), 10, 0.1)
m_porc = S("plate_white", (0.80, 0.79, 0.74), (0.88, 0.87, 0.82), 8, 0.45)
m_food = S("food_scraps", (0.35, 0.20, 0.08), (0.55, 0.40, 0.15), 30, 0.3)
m_tomato = S("tomato", (0.45, 0.06, 0.03), (0.60, 0.12, 0.05), 8)
m_onion = S("onion", (0.55, 0.38, 0.18), (0.68, 0.50, 0.26), 8)
m_carrot = S("carrot", (0.65, 0.28, 0.05), (0.75, 0.38, 0.08), 8)
m_lettuce = S("lettuce", (0.16, 0.26, 0.08), (0.26, 0.36, 0.12), 12, 0.3)
m_wood = S("handle_wood", (0.18, 0.10, 0.05), (0.30, 0.18, 0.09), 12, 0.3)
m_card = S("cardboard", (0.40, 0.29, 0.16), (0.52, 0.39, 0.23), 14, 0.4)
m_bin = S("bin_grey", (0.18, 0.19, 0.19), (0.26, 0.27, 0.26), 12, 0.45)
m_bag = S("trash_bag", (0.02, 0.02, 0.02), (0.06, 0.06, 0.07), 10)
m_gas = S("gas_cylinder", (0.30, 0.18, 0.08), (0.40, 0.25, 0.10), 10, 0.5)
m_glass = S("jar_glass", (0.45, 0.48, 0.42), (0.55, 0.58, 0.50), 6, 0.2)
m_pickle = S("jar_pickles", (0.25, 0.30, 0.08), (0.35, 0.40, 0.12), 12, 0.2)
m_redsauce = S("sauce_red", (0.30, 0.04, 0.02), (0.40, 0.07, 0.03), 6)
m_yelsauce = S("sauce_mustard", (0.55, 0.42, 0.06), (0.62, 0.50, 0.10), 6)
m_crate = S("crate_plastic", (0.10, 0.12, 0.10), (0.16, 0.18, 0.15), 10, 0.4)
m_beer = S("beer_bottle", (0.14, 0.06, 0.01), (0.25, 0.12, 0.03), 6)
m_towel = S("towel", (0.50, 0.48, 0.42), (0.62, 0.60, 0.52), 20, 0.5)
m_grease = S("grease_stain", (0.06, 0.05, 0.03), (0.10, 0.08, 0.05), 12)
m_pallet = S("pallet_wood", (0.35, 0.26, 0.15), (0.48, 0.38, 0.24), 16, 0.4)
m_neon = S("neon_tube", (0.90, 0.95, 0.92), (0.95, 1.0, 0.97), 4)
m_lamp = S("hood_lamp", (1.0, 0.85, 0.55), (1.0, 0.92, 0.70), 4)
m_flame = S("gas_flame", (0.15, 0.30, 0.95), (0.35, 0.55, 1.0), 4)
m_steam = S("steam", (0.80, 0.80, 0.80), (0.88, 0.88, 0.88), 6)
m_rust = S("rust", (0.25, 0.12, 0.05), (0.40, 0.20, 0.08), 20, 0.3)

# =====================================================================
# 3. UNELTE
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
def g(name, mat=None, keep_uv=False):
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
    """Profil [(raza, z), ...] rotit in jurul axei Z locale; de jos in sus, ca o oala."""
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

def pot(group, r, h, handles=True, lid=False):
    """Oala de inox (cu marginea rasfranta), la origine, pe fundul ei."""
    lathe(group, [(0, 0), (r - 0.01, 0), (r, 0.01), (r, h), (r + 0.008, h + 0.006),
                  (r - 0.004, h + 0.006), (r - 0.006, 0.012), (0, 0.012)], n=28)
    if handles:
        for s in (-1, 1):
            group.box((0.06, 0.025, 0.012), (s * (r + 0.03), 0, h - 0.04))
    if lid:
        lathe(group, [(0, h + 0.035), (r * 0.3, h + 0.03), (r + 0.005, h + 0.004), (r + 0.005, h)], n=28)

def pan(group, r, handle_dir=0.0, handle_mat=None):
    """Tigaie: fund jos, margine evazata, coada lunga."""
    lathe(group, [(0, 0), (r * 0.82, 0), (r, 0.05), (r - 0.006, 0.05), (r * 0.82 - 0.006, 0.006), (0, 0.006)], n=28)
    hm = handle_mat or m_iron
    a = handle_dir
    g(hm.name, hm).segment((math.cos(a) * r * 0.98, math.sin(a) * r * 0.98, 0.045),
                           (math.cos(a) * (r + 0.24), math.sin(a) * (r + 0.24), 0.07), 0.012, verts=8)

def plate(group, r=0.13, z=0.0):
    lathe(group, [(0, z), (r * 0.6, z), (r, z + 0.018), (r - 0.006, z + 0.02), (r * 0.6 - 0.004, z + 0.006), (0, z + 0.006)], n=24)

def bottle(group, x, y, z, h=0.25, r=0.032):
    with frame((x, y, z)):
        lathe(group, [(0, 0), (r, 0.0), (r, h * 0.62), (r * 0.38, h * 0.82), (r * 0.35, h), (0, h)], n=14)

def wire_shelf(length, depth, height, levels):
    """Raft din sarma cromata (4 stalpi, polite cu gratar)."""
    w = g("chrome_wire", m_wire)
    for sx in (-1, 1):
        for sy in (-1, 1):
            w.cyl(0.012, height, (sx * (length / 2 - 0.015), sy * (depth / 2 - 0.015), height / 2), verts=8)
    for z in levels:
        w.box((length, depth, 0.012), (0, 0, z))
        for sy in (-1, 1):
            w.box((length, 0.012, 0.03), (0, sy * (depth / 2 - 0.006), z + 0.015))

# =====================================================================
# 4. PERETELE DIN SPATE (y = 15.85): LINIA DE GATIT, fata spre -Y
# =====================================================================
LINE_Y = 15.45                    # mijlocul adancimii (0.8 m) al aparatelor
st, stg, sd = g("steel", m_steel), g("steel_greasy", m_steel_g), g("steel_dark", m_steel_dk)

# --- placa de inox unsuroasa de pe perete, in spatele aparatelor
g("steel_greasy_wall", m_steel_g, keep_uv=True).plane((3.85, 1.10), (2.075, 15.84, 1.45), rot=(R90, 0, 0))

# --- FRITEUZA dubla (x 0.20 .. 0.80)
with frame((0.50, LINE_Y, 0)):
    stg.box((0.60, 0.80, 0.86), (0, 0, 0.43))
    sd.box((0.56, 0.02, 0.40), (0, -0.405, 0.30))                       # usa de jos
    st.box((0.30, 0.02, 0.02), (0, -0.42, 0.48))                        # maner
    for sx in (-0.14, 0.14):                                            # cele doua cuve cu ulei
        sd.box((0.25, 0.42, 0.02), (sx, -0.02, 0.865))
        g("fryer_oil", m_oil).box((0.23, 0.40, 0.005), (sx, -0.02, 0.86))
        # cosul agatat pe bara din spate, inclinat (s-a scurs uleiul)
        with mframe(Matrix.Translation((sx, 0.30, 1.02)) @ Matrix.Rotation(math.radians(-55), 4, "X")):
            wr = g("chrome_wire", m_wire)
            wr.box((0.22, 0.30, 0.004), (0, 0, -0.07))
            for sy in (-1, 1):
                wr.box((0.22, 0.004, 0.14), (0, sy * 0.15, 0))
                wr.box((0.004, 0.30, 0.14), (sy * 0.11, 0, 0))
            g("cast_iron", m_iron).segment((0, -0.15, 0.05), (0, -0.35, 0.10), 0.012, verts=8)
    st.box((0.60, 0.06, 0.16), (0, 0.37, 0.94))                         # spatele inalt
    st.cyl(0.008, 0.56, (0, 0.33, 1.03), rot=(0, R90, 0), verts=8)      # bara pentru cosuri
    for k in range(2):                                                  # butoanele termostatului
        g("black_plastic", m_black).cyl(0.02, 0.02, (-0.14 + 0.28 * k, -0.41, 0.78), rot=(R90, 0, 0), verts=12)

# --- ARAGAZUL cu 6 ochiuri si cuptor (x 0.85 .. 2.05)
RANGE_X = 1.45
BURNERS = []
with frame((RANGE_X, LINE_Y, 0)):
    stg.box((1.20, 0.80, 0.88), (0, 0, 0.44))
    sd.box((1.20, 0.80, 0.03), (0, 0, 0.895))                           # plita
    st.box((1.20, 0.10, 0.25), (0, 0.35, 1.03))                         # spatele
    # usa cuptorului: geam, maner, butoane
    st.box((1.00, 0.02, 0.52), (0, -0.41, 0.42))
    g("oven_window", m_ovenwin, keep_uv=True).plane((0.60, 0.26), (0, -0.422, 0.46), rot=(R90, 0, 0))
    g("chrome_wire", m_wire).cyl(0.015, 0.90, (0, -0.47, 0.64), rot=(0, R90, 0), verts=10)
    for s in (-1, 1):
        g("chrome_wire", m_wire).segment((s * 0.42, -0.42, 0.64), (s * 0.42, -0.47, 0.64), 0.012, verts=8)
    for k in range(6):
        g("black_plastic", m_black).cyl(0.025, 0.03, (-0.45 + k * 0.18, -0.415, 0.80), rot=(R90, 0, 0), verts=12)
        g("black_plastic", m_black).box((0.008, 0.01, 0.035), (-0.45 + k * 0.18, -0.435, 0.80))
    # ochiurile: arzator rotund + gratar din fonta pe fiecare pereche
    for bx in (-0.40, 0.0, 0.40):
        for by in (-0.18, 0.18):
            g("cast_iron", m_iron).cyl(0.06, 0.02, (bx, by, 0.92), verts=16)
            BURNERS.append((RANGE_X + bx, LINE_Y + by))
    for bx in (-0.40, 0.0, 0.40):
        for k in range(4):
            a = k * math.pi / 4
            g("cast_iron", m_iron).box((0.32, 0.018, 0.018), (bx, 0, 0.955), rot=(0, 0, a))
        g("cast_iron", m_iron).box((0.36, 0.018, 0.02), (bx, -0.34, 0.955))
        g("cast_iron", m_iron).box((0.36, 0.018, 0.02), (bx, 0.34, 0.955))
        for sx in (-1, 1):
            g("cast_iron", m_iron).box((0.018, 0.70, 0.02), (bx + sx * 0.18, 0, 0.955))
    # pe aragaz: oala mare (spate-stanga, fierbe; capacul e separat), cratita, tigaie, ceainic
    with frame((-0.40, 0.18, 0.965)):
        pot(st, 0.20, 0.38)
    with frame((0.40, 0.18, 0.965)):
        pot(stg, 0.12, 0.14, lid=True)
    with frame((0.0, -0.18, 0.965)):
        pan(sd, 0.15, handle_dir=math.radians(-60))
        for k in range(3):                                              # carnati in tigaie
            g("burger_patty", m_patty).segment((-0.06, -0.05 + 0.05 * k, 0.022), (0.06, -0.04 + 0.05 * k, 0.022), 0.014, verts=10)
    with frame((0.40, -0.18, 0.965)):
        lathe(stg, [(0, 0), (0.09, 0), (0.10, 0.06), (0.09, 0.16), (0.05, 0.20), (0.03, 0.21), (0, 0.21)], n=20)
        st.segment((-0.07, 0, 0.10), (-0.16, 0, 0.20), 0.012, verts=8)     # ciocul
        g("black_plastic", m_black).segment((0.04, 0, 0.24), (-0.04, 0, 0.24), 0.012, verts=8)
        for s in (-1, 1):
            g("black_plastic", m_black).segment((s * 0.05, 0, 0.18), (s * 0.04, 0, 0.24), 0.008, verts=6)
POT_TOP = (RANGE_X - 0.40, LINE_Y + 0.18, 0.965 + 0.386)
LID_POS = (POT_TOP[0], POT_TOP[1], POT_TOP[2] + 0.002)

# flacarile albastre (doar sub oala mare, cratita si tigaie - ceainicul e stins)
FLAMES_ON = [BURNERS[1], BURNERS[5], BURNERS[2]]     # (-0.4, 0.18) (0.4, 0.18) (0, -0.18)
for (bx, by) in FLAMES_ON:
    for k in range(14):
        a = 2 * math.pi * k / 14
        p0 = (bx + 0.055 * math.cos(a), by + 0.055 * math.sin(a), 0.93)
        p1 = (bx + 0.085 * math.cos(a), by + 0.085 * math.sin(a), 0.965)
        g("flame", m_flame).segment(p0, p1, 0.007, verts=6)

# capacul oalei mari: separat, cu centrul in origine (in cod salta cand fierbe)
lathe(g("lid", m_steel), [(0, 0.035), (0.06, 0.032), (0.205, 0.004), (0.205, 0.0), (0, 0.0)], n=28)
g("lid", m_steel).segment((0, 0, 0.035), (0, 0, 0.06), 0.012, verts=10)
g("lid", m_steel).sphere(0.022, (0, 0, 0.065), scale=(1, 1, 0.6))
export([G.pop("lid")], "pot_lid")
export([G.pop("flame")], "burner_flames")

# --- PLITA PENTRU BURGERI (x 2.10 .. 3.10)
GRIDDLE = (2.60, LINE_Y)
with frame((GRIDDLE[0], GRIDDLE[1], 0)):
    stg.box((1.00, 0.80, 0.82), (0, 0, 0.41))
    for s in (-1, 1):
        sd.box((0.47, 0.02, 0.62), (s * 0.245, -0.405, 0.38))           # usile de jos
        st.box((0.02, 0.03, 0.18), (s * 0.04, -0.43, 0.50))
    sd.box((1.00, 0.72, 0.06), (0, 0.02, 0.85))                         # placa groasa, neagra de la ars
    st.box((1.00, 0.04, 0.16), (0, 0.38, 0.96))                         # parazapezi spate
    for s in (-1, 1):
        st.box((0.04, 0.76, 0.10), (s * 0.48, 0.0, 0.93))
    stg.box((0.90, 0.08, 0.05), (0, -0.40, 0.85))                       # jgheabul de grasime
    for k in range(4):
        g("black_plastic", m_black).cyl(0.022, 0.025, (-0.33 + 0.22 * k, -0.415, 0.75), rot=(R90, 0, 0), verts=12)
    # 5 chiftele si 3 chifle, o spatula si doua sticle de sos
    for k, (px, py) in enumerate(((-0.30, -0.10), (-0.10, -0.12), (0.10, -0.08), (-0.20, 0.12), (0.02, 0.13))):
        g("burger_patty", m_patty).cyl(0.055, 0.016, (px, py, 0.888), verts=16)
    for k, (px, py) in enumerate(((0.28, -0.10), (0.30, 0.10), (0.18, 0.18))):
        with frame((px, py, 0.882)):
            lathe(g("burger_bun", m_bun), [(0, 0), (0.06, 0), (0.062, 0.012), (0.045, 0.03), (0, 0.035)], n=16)
    st.box((0.11, 0.09, 0.004), (-0.05, -0.28, 0.885), rot=(0, 0, 0.3))
    g("black_plastic", m_black).segment((-0.02, -0.32, 0.89), (0.08, -0.47, 0.92), 0.012, verts=8)
    bottle(g("sauce_red", m_redsauce), 0.40, 0.28, 0.88, h=0.20, r=0.03)
    bottle(g("sauce_mustard", m_yelsauce), 0.33, 0.30, 0.88, h=0.20, r=0.03)
SMOKE_POS = (GRIDDLE[0] - 0.1, GRIDDLE[1] - 0.05, 0.92)

# --- MASA DE LUCRU cu microunde (x 3.12 .. 3.97)
with frame((3.55, LINE_Y, 0)):
    for sx in (-1, 1):
        for sy in (-1, 1):
            st.cyl(0.02, 0.88, (sx * 0.40, sy * 0.36, 0.44), verts=10)
    stg.box((0.85, 0.78, 0.03), (0, 0, 0.895))
    st.box((0.85, 0.78, 0.02), (0, 0, 0.18))
    # microunde vechi
    sd.box((0.50, 0.38, 0.30), (-0.08, 0.12, 1.06))
    g("oven_window", m_ovenwin, keep_uv=True).plane((0.32, 0.22), (-0.13, -0.071, 1.06), rot=(R90, 0, 0))
    g("black_plastic", m_black).box((0.10, 0.01, 0.24), (0.11, -0.072, 1.06))
    # containere de inox (gastronorm) cu ingrediente si o cutie de sare
    for k, mt in enumerate((m_lettuce, m_tomato, m_onion)):
        x = -0.28 + 0.18 * k
        st.box((0.16, 0.26, 0.10), (x, -0.22, 0.96))
        g(mt.name, mt).box((0.15, 0.25, 0.005), (x, -0.22, 0.995))
    g("cardboard", m_card).cyl(0.04, 0.13, (0.32, -0.20, 0.975), verts=14)
    # sub masa: lazi cu cartofi si un teanc de cutii
    for k in range(2):
        g("cardboard", m_card).box((0.40, 0.30, 0.20), (-0.15 + random.uniform(-0.03, 0.03), 0.05, 0.30 + 0.205 * k),
                                   rot=(0, 0, random.uniform(-0.08, 0.08)))
    g("crate_plastic", m_crate).box((0.36, 0.30, 0.26), (0.20, -0.10, 0.32))

# --- BUTELIA si lazile de bere (x 4.05 .. 4.55)
with frame((4.30, 15.55, 0)):
    lathe(g("gas_cylinder", m_gas), [(0, 0), (0.15, 0), (0.15, 0.05), (0.15, 0.55), (0.12, 0.64), (0.04, 0.68), (0, 0.68)], n=24)
    g("chrome_wire", m_wire).cyl(0.025, 0.06, (0, 0, 0.71), verts=10)
    g("black_plastic", m_black).segment((0, 0, 0.73), (-0.15, 0.10, 0.90), 0.01, verts=6)
    g("black_plastic", m_black).segment((-0.15, 0.10, 0.90), (-0.30, 0.15, 0.85), 0.01, verts=6)
with frame((4.30, 15.05, 0)):
    for k in range(3):
        cr = g("crate_plastic", m_crate)
        z0 = k * 0.30
        rz = random.uniform(-0.06, 0.06)
        cr.box((0.40, 0.30, 0.28), (0, 0, z0 + 0.14), rot=(0, 0, rz))
        if k == 2:
            for i in range(4):
                for j in range(3):
                    bottle(g("beer_bottle", m_beer), -0.14 + 0.093 * i, -0.09 + 0.09 * j, z0 + 0.20, h=0.23, r=0.03)

# --- FRIGIDERUL DUBLU de inox (x 4.60 .. 5.85)
with frame((5.22, LINE_Y, 0)):
    stg.box((1.25, 0.80, 2.00), (0, 0, 1.08))
    sd.box((1.25, 0.80, 0.08), (0, 0, 0.04))                            # soclul
    sd.box((1.25, 0.02, 0.18), (0, -0.405, 1.98))                       # grila compresorului
    for k in range(8):
        g("black_plastic", m_black).box((1.10, 0.01, 0.008), (0, -0.416, 1.92 + k * 0.016))
    for s in (-1, 1):
        st.box((0.61, 0.03, 1.80), (s * 0.31, -0.41, 1.00))            # usile
        st.box((0.025, 0.05, 0.55), (s * 0.05, -0.45, 1.10))           # manerele
        for z in (0.82, 1.38):
            st.box((0.02, 0.03, 0.025), (s * 0.05, -0.43, z))
    sd.box((0.004, 0.02, 1.80), (0, -0.43, 1.00))
    # o lovitura in usa stanga (adancitura = petic mai inchis)
    g("grease_stain", m_grease).blob((-0.40, -0.427, 0.55), 0.06, rot=(R90, 0, 0), wobble=0.5)
    # pe frigider: cutii de carton si o galeata
    g("cardboard", m_card).box((0.45, 0.40, 0.30), (-0.25, 0.05, 2.23), rot=(0, 0, 0.1))
    g("cardboard", m_card).box((0.35, 0.30, 0.22), (0.25, 0.10, 2.19), rot=(0, 0, -0.15))

# --- HOTA mare, deasupra friteuzei, aragazului si plitei (x 0.15 .. 3.98)
HOOD_X0, HOOD_X1 = 0.15, 3.98
hx, hw = (HOOD_X0 + HOOD_X1) / 2, HOOD_X1 - HOOD_X0
stg.box((hw, 1.00, 0.04), (hx, 15.35, 2.42))                            # capacul
stg.box((hw, 0.04, 0.50), (hx, 14.87, 2.20))                            # fata
for s in (-1, 1):
    stg.box((0.04, 1.00, 0.50), (hx + s * (hw / 2 - 0.02), 15.35, 2.20))
stg.box((hw, 0.08, 0.04), (hx, 14.90, 1.97))                            # jgheabul de grasime
for k in range(5):                                                      # filtrele inclinate
    x = HOOD_X0 + 0.40 + k * (hw - 0.8) / 4
    g("steel_dark", m_steel_dk).box((0.50, 0.40, 0.02), (x, 15.45, 2.12), rot=(-0.6, 0, 0))
sd.box((0.45, 0.45, 1.20), (hx + 0.6, 15.50, 3.02))                     # tubul spre tavan
for z in (2.6, 3.0, 3.4):
    st.box((0.47, 0.47, 0.03), (hx + 0.6, 15.50, z))                    # imbinarile tubului
for k in range(3):                                                      # picaturi de grasime pe margine
    g("grease_stain", m_grease).box((0.01, 0.01, random.uniform(0.02, 0.06)),
                                    (HOOD_X0 + random.uniform(0.3, hw - 0.3), 14.85, 1.94))
HOOD_LAMPS = [(1.10, 15.20, 2.395), (2.90, 15.20, 2.395)]
for (lx, ly, lz) in HOOD_LAMPS:
    g("hood_lens", m_lamp).box((0.30, 0.12, 0.02), (lx, ly, lz))
    st.box((0.34, 0.16, 0.012), (lx, ly, lz + 0.012))
HOOD_SPOT = (2.0, 15.10, 2.38)

# =====================================================================
# 5. PERETELE DIN DREAPTA (x = 5.92): CHIUVETA, PUBELE, VENTILATOR - fata spre -X
# =====================================================================
SINK = (5.595, 13.90)
with frame((SINK[0], SINK[1], 0), -90):
    # (local x -> spre y-ul lumii scade; local -y -> spre camera)
    st.box((1.90, 0.65, 0.03), (0, 0, 0.92))                            # blatul
    for sx in (-1, 1):
        for sy in (-1, 1):
            st.cyl(0.022, 0.90, (sx * 0.90, sy * 0.28, 0.45), verts=10)
    st.box((1.90, 0.04, 0.30), (0, 0.31, 1.07))                         # spatele inalt
    for k, cx in enumerate((-0.48, 0.0, 0.48)):                         # 3 cuve
        sd.box((0.44, 0.48, 0.30), (cx, -0.02, 0.77))
        g("dish_water", m_water).box((0.42, 0.46, 0.005), (cx, -0.02, 0.86))
    # vasele murdare: teancuri de farfurii in cuva din stanga si pe scurgator, o oala la inmuiat
    with frame((-0.85, -0.05, 0.935)):
        for k in range(8):
            with frame((random.uniform(-0.01, 0.01), random.uniform(-0.01, 0.01), k * 0.016)):
                plate(g("plate_white", m_porc), 0.12)
        g("food_scraps", m_food).blob((0.02, 0.0, 8 * 0.016 + 0.012), 0.04, wobble=0.6)
    with frame((-0.48, 0.0, 0.70)):
        pot(stg, 0.17, 0.25)
    with frame((0.48, -0.02, 0.80)):
        pan(sd, 0.14, handle_dir=math.radians(110))
    with frame((0.85, -0.05, 0.935)):                                   # suportul de uscat, cu farfurii in picioare
        w = g("chrome_wire", m_wire)
        w.box((0.30, 0.40, 0.01), (0, 0, 0.01))
        for k in range(9):
            w.box((0.30, 0.006, 0.08), (0, -0.18 + k * 0.045, 0.05))
        for k in range(5):
            with mframe(Matrix.Translation((0, -0.14 + k * 0.07, 0.13)) @ Matrix.Rotation(R90, 4, "X")):
                plate(g("plate_white", m_porc), 0.11, -0.01)
    # robinetul cu dus (pre-rinse) pe arc
    ch = g("chrome_wire", m_wire)
    ch.cyl(0.02, 0.20, (0, 0.25, 1.05), verts=10)
    ch.cyl(0.015, 0.75, (0, 0.25, 1.48), verts=10)
    ch.torus(0.10, 0.008, (0, 0.25, 1.95), rot=(R90, 0, R90))
    ch.segment((0, 0.15, 1.95), (0, 0.10, 1.40), 0.01, verts=8)
    ch.cyl(0.03, 0.12, (0, 0.10, 1.33), verts=12)
    ch.segment((0, 0.25, 1.25), (0, 0.0, 1.25), 0.012, verts=8)         # robinetul de umplere
    ch.segment((0, 0.0, 1.25), (0, -0.05, 1.15), 0.012, verts=8)
    # faianta din spatele chiuvetei si raftul de inox cu farfurii si castroane
    g("sink_tiles", m_tiles, keep_uv=True).plane((2.0, 1.0), (0, 0.324, 1.55), rot=(R90, 0, 0))
    st.box((1.60, 0.35, 0.02), (0, 0.15, 1.85))
    for sx in (-0.7, 0.7):
        st.box((0.02, 0.30, 0.20), (sx, 0.17, 1.75))
    with frame((-0.45, 0.15, 1.86)):
        for k in range(12):
            plate(g("plate_white", m_porc), 0.12, k * 0.012)
    with frame((0.0, 0.15, 1.86)):
        for k in range(6):
            lathe(g("plate_white", m_porc), [(0, k * 0.03), (0.05, k * 0.03), (0.09, k * 0.03 + 0.06), (0.085, k * 0.03 + 0.062), (0.045, k * 0.03 + 0.005), (0, k * 0.03 + 0.005)], n=20)
    with frame((0.45, 0.15, 1.86)):
        pot(stg, 0.10, 0.10, handles=False)
    g("towel", m_towel).box((0.30, 0.01, 0.40), (0.70, -0.335, 0.75), rot=(0, 0.05, 0))      # carpa pe marginea blatului
    g("towel", m_towel).box((0.30, 0.12, 0.01), (0.70, -0.28, 0.945))

# --- pubelele (2) si galeata cu mop
for k, by in enumerate((11.60, 12.30)):
    with frame((5.50, by, 0), random.uniform(-20, 20)):
        lathe(g("bin_grey", m_bin), [(0, 0), (0.24, 0), (0.28, 0.78), (0.30, 0.80), (0.29, 0.82), (0.26, 0.80), (0.22, 0.02), (0, 0.02)], n=24)
        lathe(g("trash_bag", m_bag), [(0.30, 0.80), (0.33, 0.76), (0.31, 0.72)], n=24)
        lathe(g("trash_bag", m_bag), [(0, 0.86 + 0.1 * k), (0.15, 0.85 + 0.08 * k), (0.27, 0.80)], n=24)
        for s in (-1, 1):
            g("bin_grey", m_bin).box((0.04, 0.10, 0.04), (s * 0.28, 0, 0.70))
with frame((4.95, 12.75, 0)):
    lathe(g("bin_grey", m_bin), [(0, 0), (0.16, 0), (0.19, 0.30), (0.18, 0.30), (0.15, 0.015), (0, 0.015)], n=20)
    g("dish_water", m_water).cyl(0.17, 0.005, (0, 0, 0.22), verts=20)
    g("handle_wood", m_wood).segment((0.0, 0.0, 0.05), (0.35, 0.25, 1.40), 0.014, verts=8)
    g("towel", m_towel).blob((0.0, 0.0, 0.225), 0.12, wobble=0.6)

# --- ventilatorul de perete (cutia fixa + paletele separate)
KFAN = (5.82, 12.00, 2.75)
with frame(KFAN, -90):
    f = g("steel_dark", m_steel_dk)
    for sz in (-1, 1):                                                  # cutia: rama deschisa in fata
        f.box((0.56, 0.20, 0.03), (0, 0.0, sz * 0.265))
        f.box((0.03, 0.20, 0.56), (sz * 0.265, 0.0, 0))
    for k in range(9):                                                  # grila din fata
        g("chrome_wire", m_wire).box((0.50, 0.01, 0.008), (0, -0.105, -0.22 + k * 0.055))
    g("chrome_wire", m_wire).cyl(0.03, 0.08, (0, 0.0, 0), rot=(R90, 0, 0), verts=12)
    g("grease_stain", m_grease).box((0.50, 0.005, 0.50), (0, 0.095, 0))    # fundul negru, in spatele paletelor
    g("black_plastic", m_black).segment((0.20, 0.08, -0.28), (0.20, 0.08, -1.2), 0.008, verts=6)  # cablul
# paletele: centrul in origine, in planul YZ (axa de rotatie = X)
with frame((0, 0, 0), -90):
    for k in range(4):
        a = k * R90
        with mframe(Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(0.35, 4, "Z")):
            g("blades", m_steel_g).box((0.07, 0.008, 0.22), (0, 0, 0.13))
    g("blades", m_steel_g).cyl(0.05, 0.05, (0, 0, 0), rot=(R90, 0, 0), verts=14)
export([G.pop("blades")], "kfan_blades")
KFAN_BLADES = KFAN                            # paletele stau in cutie, in spatele grilei

# =====================================================================
# 6. PERETELE DIN STANGA (x = 0.15): RAFTURI CU PROVIZII - fata spre +X
# =====================================================================
for k, ry in enumerate((12.00, 13.40)):
    with frame((0.40, ry, 0), 90):
        levels = [0.15, 0.62, 1.10, 1.55, 1.95]
        wire_shelf(1.30, 0.45, 2.00, levels)
        for li, z in enumerate(levels):
            x = -0.58
            while x < 0.56:
                r = random.random()
                if li == 0 and r < 0.6:                                 # jos: saci si oale mari
                    if random.random() < 0.5:
                        with frame((x + 0.16, 0, z + 0.006)):
                            pot(stg, 0.16, 0.30, lid=random.random() < 0.5)
                        x += 0.36
                    else:
                        sm = m_sack_flour if random.random() < 0.5 else m_sack_pot
                        g(sm.name, sm).sphere(0.20, (x + 0.18, 0, z + 0.16), scale=(0.9, 0.9, 0.8))
                        x += 0.38
                elif li == 4:                                           # sus: cutii de carton
                    bw = random.uniform(0.25, 0.40)
                    g("cardboard", m_card).box((bw, 0.38, random.uniform(0.15, 0.30)), (x + bw / 2, 0, z + 0.12),
                                               rot=(0, 0, random.uniform(-0.1, 0.1)))
                    x += bw + 0.03
                elif r < 0.55:                                          # conserve, in randuri
                    mc = random.choice(m_cans)
                    for j in range(2):
                        for i in range(random.randint(1, 2)):
                            g(mc.name, mc).cyl(0.045, 0.12, (x + 0.05, -0.12 + 0.12 * j, z + 0.066 + i * 0.122), verts=14)
                    x += 0.11
                elif r < 0.75:                                          # borcane (muraturi)
                    with frame((x + 0.06, -0.08, z + 0.006)):
                        lathe(g("jar_pickles", m_pickle), [(0, 0), (0.055, 0), (0.06, 0.02), (0.06, 0.20), (0.045, 0.24), (0, 0.24)], n=16)
                        g("black_plastic", m_black).cyl(0.047, 0.03, (0, 0, 0.25), verts=16)
                    x += 0.14
                elif r < 0.9:                                           # sticle de ulei
                    bottle(g("sauce_mustard", m_yelsauce), x + 0.05, random.uniform(-0.1, 0.1), z + 0.006, h=0.30, r=0.045)
                    x += 0.11
                else:
                    x += random.uniform(0.08, 0.2)                     # gol

# pe un palet: saci de faina si cartofi, stivuiti
with frame((0.65, 14.55, 0), 90):
    pw = g("pallet_wood", m_pallet)
    for k in range(5):
        pw.box((0.10, 1.0, 0.02), (-0.36 + k * 0.18, 0, 0.13))
    for k in range(3):
        pw.box((0.80, 0.09, 0.10), (0, -0.45 + k * 0.45, 0.06))
    for k, (sx, sy, sz, sm) in enumerate(((-0.18, -0.25, 0.28, m_sack_flour), (0.18, -0.25, 0.28, m_sack_flour),
                                           (-0.18, 0.25, 0.28, m_sack_pot), (0.18, 0.25, 0.28, m_sack_pot),
                                           (0.0, -0.20, 0.55, m_sack_flour))):
        g(sm.name, sm).sphere(0.25, (sx, sy, sz), scale=(0.7, 1.0, 0.55))
    for k in range(6):                                                  # cartofi cazuti
        g("onion", m_onion).sphere(0.035, (random.uniform(-0.5, 0.5), random.uniform(0.5, 0.8), 0.03), scale=(1.2, 1, 0.8))

# =====================================================================
# 7. MASA DIN MIJLOC (insula de inox) + suportul agatat cu tigai
# =====================================================================
ISL = (2.75, 13.35)
with frame((ISL[0], ISL[1], 0)):
    for sx in (-1, 1):
        for sy in (-1, 1):
            st.cyl(0.022, 0.90, (sx * 1.05, sy * 0.36, 0.45), verts=10)
    stg.box((2.20, 0.80, 0.035), (0, 0, 0.90))
    st.box((2.15, 0.75, 0.02), (0, 0, 0.22))
    # sub masa: oale mari, un teanc de tavi, un sac
    with frame((-0.70, 0, 0.23)):
        pot(stg, 0.20, 0.30)
    with frame((-0.20, 0.05, 0.23)):
        pot(stg, 0.16, 0.22, lid=True)
    for k in range(6):
        sd.box((0.50, 0.35, 0.012), (0.45, 0.0, 0.24 + k * 0.016), rot=(0, 0, random.uniform(-0.05, 0.05)))
    g("sack_potato", m_sack_pot).sphere(0.20, (0.85, 0.05, 0.40), scale=(0.9, 0.8, 0.85))
    # pe masa: tocatorul cu satarul infipt, legume, castroane, cutite
    g("cutting_board", m_board, keep_uv=True).box((0.60, 0.40, 0.03), (-0.35, -0.05, 0.932))
    with mframe(Matrix.Translation((-0.30, -0.02, 0.98)) @ Matrix.Rotation(0.15, 4, "Y") @ Matrix.Rotation(0.4, 4, "Z")):
        g("steel", m_steel).box((0.22, 0.004, 0.11), (0, 0, 0.0))                       # lama satarului
        g("handle_wood", m_wood).segment((0.11, 0, 0.03), (0.24, 0, 0.05), 0.015, verts=8)
    for k in range(5):                                                                    # rosii taiate felii
        g("tomato", m_tomato).cyl(0.035, 0.008, (-0.55 + k * 0.03, -0.15, 0.952), rot=(0, 0.7, 0), verts=14)
    g("tomato", m_tomato).sphere(0.04, (-0.62, 0.10, 0.985))
    g("tomato", m_tomato).sphere(0.038, (-0.70, 0.05, 0.983))
    for k in range(4):
        g("onion", m_onion).sphere(0.04, (0.05 + k * 0.03, 0.22 - (k % 2) * 0.06, 0.96), scale=(1, 1, 0.9))
    for k in range(4):
        g("carrot", m_carrot).cone(0.018, 0.003, 0.18, (0.25, -0.25 + k * 0.035, 0.937), rot=(0, R90, random.uniform(-0.2, 0.2)), verts=10)
    with frame((0.55, 0.05, 0.918)):                                                     # castron mare cu salata
        lathe(st, [(0, 0), (0.08, 0), (0.20, 0.13), (0.195, 0.132), (0.075, 0.005), (0, 0.005)], n=28)
        g("lettuce", m_lettuce).blob((0, 0, 0.10), 0.16, wobble=0.5)
    with frame((0.88, -0.20, 0.918)):
        lathe(st, [(0, 0), (0.05, 0), (0.12, 0.08), (0.115, 0.082), (0.045, 0.005), (0, 0.005)], n=24)
    for k in range(3):                                                                    # cutite pe masa
        g("steel", m_steel).box((0.20, 0.025, 0.003), (0.0 + k * 0.05, -0.30, 0.921), rot=(0, 0, 0.1 * k))
        g("black_plastic", m_black).box((0.11, 0.022, 0.018), (-0.15 + k * 0.05, -0.31, 0.928), rot=(0, 0, 0.1 * k))
    g("towel", m_towel).box((0.35, 0.28, 0.008), (0.95, 0.25, 0.922), rot=(0, 0, 0.3))
    # suportul agatat (dreptunghi de fier) cu 4 lanturi spre tavan
    R_Z = 2.25
    fe = g("cast_iron", m_iron)
    for sy in (-1, 1):
        fe.box((1.60, 0.03, 0.03), (0, sy * 0.25, R_Z))
    for sx in (-1, 1):
        fe.box((0.03, 0.53, 0.03), (sx * 0.80, 0, R_Z))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g("cast_iron", m_iron).cyl(0.006, 3.6 - R_Z, (sx * 0.78, sy * 0.24, (3.6 + R_Z) / 2), verts=6)   # tija spre tavan
    # tigai si oale agatate in carlige (cu coada in sus sau cu manerul)
    for k in range(6):
        x = -0.65 + k * 0.26
        sy = -0.25 if k % 2 == 0 else 0.25
        fe.segment((x, sy, R_Z), (x, sy, R_Z - 0.08), 0.005, verts=6)
        if k in (0, 2, 4):
            with mframe(Matrix.Translation((x, sy, R_Z - 0.08)) @ Matrix.Rotation(-R90, 4, "Y")):
                with frame((-0.30, 0, 0), 0):
                    pan(g("steel_dark", m_steel_dk), 0.11 + 0.02 * (k % 3), handle_dir=0.0)
        else:
            g("steel", m_steel).segment((x, sy, R_Z - 0.08), (x, sy, R_Z - 0.40), 0.008, verts=8)   # polonic
            g("steel", m_steel).sphere(0.045, (x, sy, R_Z - 0.42), scale=(1, 1, 0.5))

# =====================================================================
# 8. PODEAUA: prese de cauciuc, canalul de scurgere, pete de grasime
# =====================================================================
g("rubber_mat", m_mat, keep_uv=True).plane((3.40, 0.60), (2.05, 14.70, 0.008), rot=(0, 0, 0.01))
g("rubber_mat", m_mat, keep_uv=True).plane((0.60, 1.70), (5.00, 13.90, 0.008))
g("floor_drain", m_grate, keep_uv=True).plane((0.35, 0.35), (2.75, 14.25, 0.004))
for (px, py, r) in ((1.3, 14.3, 0.25), (2.4, 14.5, 0.18), (0.8, 14.0, 0.15), (5.1, 13.4, 0.20), (3.3, 12.6, 0.12)):
    g("grease_stain", m_grease).blob((px, py, 0.003), r, wobble=0.6)

# =====================================================================
# 9. LAMPILE CU NEON, agatate de tavan (una merge, una palpaie)
# =====================================================================
NEONS = [(2.00, 12.30, 3.05), (4.10, 14.00, 3.05)]
for k, (nx, ny, nz) in enumerate(NEONS):
    with frame((nx, ny, nz)):
        sd.box((1.30, 0.22, 0.06), (0, 0, 0.05))
        for s in (-1, 1):
            g("chrome_wire", m_wire).cyl(0.004, 3.6 - nz - 0.08, (s * 0.5, 0, (3.6 - nz) / 2 + 0.04), verts=6)
            g("neon_a" if k == 0 else "neon_b", m_neon).cyl(0.016, 1.20, (0, s * 0.05, 0.0), rot=(0, R90, 0), verts=12)

# abur: o sfera de raza 1 (scalata din cod)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, 0))
g("steam", m_steam)._finish(bpy.context.active_object)
export([G.pop("steam")], "steam")

# =====================================================================
# 10. EXPORT
# =====================================================================
export([G.pop("neon_a"), G.pop("hood_lens")], "kitchen_glow")
export([G.pop("neon_b")], "kitchen_neon_b")
export([grp for grp in G.values() if grp.parts], "kitchen")

print("LID_GL =", gl(LID_POS))
print("SMOKE_GL =", gl(SMOKE_POS))
print("KFAN_GL =", gl(KFAN_BLADES))
print("HOOD_SPOT_GL =", gl(HOOD_SPOT))
for n in NEONS:
    print("NEON_GL =", gl((n[0], n[1], n[2] - 0.05)))
for b in FLAMES_ON:
    print("FLAME_GL =", gl((b[0], b[1], 0.95)))
print("DONE")
