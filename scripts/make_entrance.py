# =====================================================================
#  make_entrance.py - Antreul (camera mica de la intrare) + geamurile cladirii
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_entrance.py
#
#  Antreul (din bar.blend): x 0 .. 3, y 0 .. 2.5. Usa spre strada in peretele din fata
#  (x 1 .. 2), usa spre sala in peretele din dreapta (x = 3, y 0.8 .. 1.8).
#  Un antreu primitor, ca intr-un teatru vechi: cortine de catifea pe toti peretii,
#  un candelabru, un covor, doua tablouri (un cap de cal si un clovn), o firma
#  "Welcome" cu becuri si o ghirlanda de beculete de Craciun deasupra cortinelor.
#
#  Rezultat, in proiect/objects/entrance/:
#    entrance.obj           - cortinele, barele, tablourile, ramele, covorul, plantele, candelabrul
#    entrance_glow.obj      - ce lumineaza singur: lumanarile candelabrului, firma Welcome
#    entrance_lights_a.obj  } beculetele de Craciun: doua seturi care se aprind pe rand
#    entrance_lights_b.obj  }
#    windows.obj            - ramele geamurilor, pervazurile, perdelele, gratiile, geamuri mate
#    windows_glow.obj       - geamurile mate luminate din spate (bucatarie, lounge)
#    windows_glass.obj      - geamurile mari din fata (TRANSPARENTE)
# =====================================================================
import bpy, math, os, sys, random
sys.path.append(os.path.dirname(__file__))
from pg_tools import *
from room_tools import *

reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "entrance")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")
F_SCRIPT = font("segoescb.ttf")
rnd = random.Random(5)

# =====================================================================
# 1. MATERIALE (o textura per material)
# =====================================================================
m_wood = solid("dark_wood", OUT, (0.16, 0.09, 0.05), (0.28, 0.17, 0.09), base=12, grime=0.3)
m_iron = solid("dark_iron", OUT, (0.06, 0.06, 0.065), (0.14, 0.14, 0.15), grime=0.4)
m_frame = solid("window_frame", OUT, (0.10, 0.07, 0.05), (0.20, 0.14, 0.09), base=10, grime=0.5)
m_concrete = solid("sill_concrete", OUT, (0.40, 0.39, 0.37), (0.55, 0.54, 0.51), base=10, grime=0.5)
m_snow = solid("sill_snow", OUT, (0.80, 0.82, 0.86), (0.93, 0.94, 0.97), base=16)
m_curtain = solid("curtain", OUT, (0.18, 0.05, 0.06), (0.28, 0.09, 0.09), base=8, grime=0.3)
m_brass = solid("brass_rod", OUT, (0.40, 0.30, 0.12), (0.62, 0.48, 0.22), base=10, grime=0.3)
# catifeaua cortinelor din antreu: rosu-visiniu adanc, cu luciu in dungi verticale (faldurile)
N = 256
yy, xx = np.mgrid[0:N, 0:N] / (N - 1)
velvet = mix((0.22, 0.02, 0.04), (0.45, 0.06, 0.08), 0.5 + 0.5 * np.sin(xx * 2 * math.pi * 6) * 0.6 + noise(N, base=10) * 0.3)
m_velvet = material("velvet", save_png(velvet, P("velvet")))
m_gold = solid("gold_frame", OUT, (0.45, 0.32, 0.10), (0.85, 0.66, 0.28), base=14, grime=0.25)
m_pot = solid("clay_pot", OUT, (0.40, 0.18, 0.10), (0.55, 0.28, 0.15), base=10, grime=0.3)
m_leaf = solid("leaf", OUT, (0.06, 0.20, 0.07), (0.12, 0.34, 0.12), base=10)
m_soil = solid("soil", OUT, (0.08, 0.05, 0.03), (0.15, 0.10, 0.06), base=20)
m_wax = solid("candle_wax", OUT, (0.85, 0.82, 0.74), (0.95, 0.93, 0.86))
m_flame = solid("candle_flame", OUT, (1.0, 0.80, 0.45), (1.0, 0.92, 0.65))
m_wire = solid("xmas_wire", OUT, (0.02, 0.05, 0.02), (0.05, 0.09, 0.05))
m_xmas = [solid("xmas_%d" % i, OUT, c, c) for i, c in
          enumerate([(1.0, 0.15, 0.10), (1.0, 0.80, 0.25), (0.20, 1.0, 0.30), (0.25, 0.45, 1.0)])]
m_sign_board = solid("sign_board", OUT, (0.05, 0.03, 0.02), (0.12, 0.07, 0.04), base=10, grime=0.3)
m_neon_warm = solid("neon_warm", OUT, (1.0, 0.85, 0.60), (1.0, 0.92, 0.75))

# geam murdar: albastrui-cenusiu, cu dungi de ploaie si brum in colturi
edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy))
frost = np.clip(1 - edge * 7, 0, 1) ** 1.5
streak = np.repeat(rng.random(N)[None, :], N, axis=0) * (1 - yy) * 0.25
g = mix((0.30, 0.34, 0.40), (0.85, 0.88, 0.92), np.clip(frost * 0.8 + streak + noise(N, base=8) * 0.15, 0, 1))
m_glass = material("window_glass", save_png(g, P("window_glass")))
# geam mat (sticla "cu flori de gheata"), luminat din spate / stins
fg = noise(N, base=16) * 0.5 + noise(N, base=4) * 0.5
m_frost_warm = material("frosted_warm", save_png(mix((0.55, 0.40, 0.22), (0.95, 0.78, 0.48), fg), P("frosted_warm")))
m_frost_dark = material("frosted_dark", save_png(mix((0.10, 0.11, 0.13), (0.22, 0.23, 0.26), fg), P("frosted_dark")))


def oil_paint(px):
    """Aspect de pictura in ulei: urme de pensula (zgomot alungit) + vigneta + panza."""
    h, w = px.shape[:2]
    s = max(h, w)
    n = noise(s, base=48)[:h, :w]
    strokes = np.repeat(noise(s, base=24)[:h, :1], w, axis=1) * 0.5 + n * 0.5
    yy_, xx_ = np.mgrid[0:h, 0:w]
    v = 1 - 0.55 * (((xx_ / w - 0.5) ** 2 + (yy_ / h - 0.5) ** 2) * 2.2)
    canvas = 1 - 0.06 * ((xx_ % 3 == 0) | (yy_ % 3 == 0))
    return px * (0.85 + 0.3 * strokes[..., None]) * np.clip(v, 0.3, 1)[..., None] * canvas[..., None]


# ---- tabloul cu capul de cal (profil, privind spre stanga)
c = Card(1.25, (0.10, 0.14, 0.09))
c.disc((0.05, 0.10), 0.55, (0.16, 0.20, 0.12))                       # lumina din spatele calului
CHEST, DARK, MANE = (0.45, 0.24, 0.11), (0.30, 0.15, 0.07), (0.10, 0.06, 0.04)
head = [(0.32, -0.66), (0.38, -0.20), (0.31, 0.10), (0.19, 0.32), (0.06, 0.42), (-0.07, 0.40), (-0.21, 0.21),
        (-0.32, -0.01), (-0.38, -0.11), (-0.37, -0.20), (-0.31, -0.25), (-0.22, -0.23), (-0.12, -0.14),
        (-0.04, -0.10), (0.02, -0.20), (0.05, -0.66)]
c.poly(head, CHEST)
c.disc((-0.02, -0.01), 0.12, DARK, sx=1.1, sy=0.9)                   # obrazul (falca rotunda)
c.disc((0.00, 0.01), 0.10, CHEST, sx=1.0, sy=0.8)
c.poly([(0.03, 0.40), (0.11, 0.59), (0.14, 0.37)], CHEST)            # urechea
c.poly([(0.06, 0.40), (0.11, 0.53), (0.12, 0.38)], DARK)
c.poly([(-0.07, 0.37), (-0.02, 0.33), (-0.27, -0.03), (-0.33, -0.07)], (0.85, 0.80, 0.72))  # steluta (dunga alba)
c.disc((-0.07, 0.17), 0.028, (0.03, 0.02, 0.02)); c.disc((-0.075, 0.18), 0.008, (0.8, 0.8, 0.8))  # ochiul
c.disc((-0.33, -0.10), 0.022, (0.12, 0.06, 0.03), sx=1.3)           # nara
c.line((-0.36, -0.21), (-0.25, -0.20), 0.010, (0.15, 0.08, 0.04))    # gura
for k in range(16):                                                  # coama, suvite de pensula
    t = k / 15
    a = (0.08 + t * 0.26, 0.40 - t * 0.85)
    b = (a[0] + 0.10 + 0.05 * math.sin(k * 1.7), a[1] - 0.10)
    c.line(a, b, 0.03, MANE)
c.poly([(0.10, -0.66), (0.30, -0.66), (0.25, -0.40)], DARK)          # umbra pe gat
m_horse = c.render(P("painting_horse"), 512, grime=0.25, scratches=False, post=oil_paint)

# ---- tabloul cu clovnul (portret clasic, in ulei)
c = Card(1.25, (0.06, 0.08, 0.16))
c.disc((0, 0.05), 0.50, (0.10, 0.12, 0.24))
c.poly([(-0.50, -0.66), (-0.40, -0.35), (-0.12, -0.25), (0.12, -0.25), (0.40, -0.35), (0.50, -0.66)], (0.45, 0.08, 0.10))  # haina
for k in range(-4, 5):                                               # buline pe haina
    c.disc((k * 0.10, -0.50 + 0.04 * (k % 2)), 0.025, (0.90, 0.80, 0.30))
for k in range(14):                                                  # gulerul cu volane
    a = math.pi * (k / 13)
    c.disc((math.cos(a) * 0.22, -0.27 - math.sin(a) * 0.05), 0.07, (0.92, 0.92, 0.88))
for sx in (-1, 1):                                                   # parul portocaliu, cret
    for (dx, dy, r) in ((0.20, 0.16, 0.09), (0.25, 0.06, 0.10), (0.23, -0.05, 0.08), (0.16, 0.24, 0.07)):
        c.disc((sx * dx, dy), r, (0.85, 0.40, 0.10))
c.disc((0, 0.04), 0.21, (0.93, 0.90, 0.85), sx=0.85, sy=1.15)        # fata alba
c.poly([(-0.09, 0.36), (0.07, 0.30), (0.14, 0.55)], (0.20, 0.45, 0.30))  # palaria mica, conica
c.disc((0.14, 0.56), 0.03, (0.95, 0.85, 0.30))
for sx in (-1, 1):
    c.poly([(sx * 0.07, 0.17), (sx * 0.095, 0.08), (sx * 0.07, -0.01), (sx * 0.045, 0.08)], (0.25, 0.40, 0.75))  # machiaj
    c.disc((sx * 0.07, 0.08), 0.022, (0.95, 0.95, 0.95)); c.disc((sx * 0.07, 0.08), 0.012, (0.10, 0.08, 0.06))
    c.polyline([(sx * 0.03, 0.19), (sx * 0.07, 0.21), (sx * 0.11, 0.19)], 0.010, (0.15, 0.10, 0.08))  # sprancene
    c.disc((sx * 0.11, -0.06), 0.04, (0.90, 0.55, 0.55))             # obraji rozalii
c.disc((0, 0.00), 0.045, (0.85, 0.08, 0.08))                         # nasul rosu
c.disc((0, -0.11), 0.08, (0.97, 0.95, 0.92), sx=1.3, sy=0.6)
c.polyline([(-0.08, -0.10), (-0.04, -0.13), (0.0, -0.14), (0.04, -0.13), (0.08, -0.10)], 0.022, (0.80, 0.10, 0.10))  # zambetul
m_clown = c.render(P("painting_clown"), 512, grime=0.25, scratches=False, post=oil_paint)

# ---- covorul: rosu, cu chenar auriu si un medalion
c = Card(0.80, (0.40, 0.05, 0.06))
c.rect((0, 0), (0.96, 0.76), (0.75, 0.58, 0.22)); c.rect((0, 0), (0.90, 0.70), (0.30, 0.04, 0.05))
c.rect((0, 0), (0.84, 0.64), (0.70, 0.52, 0.20)); c.rect((0, 0), (0.82, 0.62), (0.42, 0.06, 0.07))
c.disc((0, 0), 0.20, (0.70, 0.52, 0.20), sx=1.4); c.disc((0, 0), 0.17, (0.25, 0.10, 0.20), sx=1.4)
c.disc((0, 0), 0.07, (0.80, 0.62, 0.25), sx=1.4)
for sx in (-1, 1):
    for sy in (-1, 1):
        c.disc((sx * 0.33, sy * 0.24), 0.05, (0.70, 0.52, 0.20))
m_rug = c.render(P("rug"), 512, grime=0.35, scratches=False)

# =====================================================================
# 2. ANTREUL
# =====================================================================
G = {}
def g(name, mat, keep_uv=False):
    if name not in G:
        G[name] = Group(name, mat, keep_uv)
    return G[name]

CEIL = 3.6
ROD_Z = 3.42
# Peretii antreului, fiecare ca un "cadru" local: peretele e planul y = 0, camera e spre -Y,
# x merge de-a lungul peretelui (centrat). (pozitie, unghi, jumatate din lungime)
WALLS = [
    ((0.15, 1.285, 0.0), 90, 1.135),     # stanga
    ((1.535, 2.42, 0.0), 0, 1.385),      # spate (in fata usii de la strada)
    ((0.575, 0.15, 0.0), 180, 0.425),    # fata, stanga usii
    ((2.46, 0.15, 0.0), 180, 0.46),      # fata, dreapta usii
    ((2.92, 0.475, 0.0), -90, 0.325),    # dreapta, langa coltul din fata
    ((2.92, 2.11, 0.0), -90, 0.31),      # dreapta, dupa usa spre sala
]
bulb_i = 0
for (loc, ang, hl) in WALLS:
    with frame(loc, ang):
        drape(g("velvet", m_velvet), -hl, hl, 0.02, ROD_Z - 0.02, -0.09, amp=0.045, pleat=0.17)
        g("rods", m_brass).segment((-hl, -0.10, ROD_Z), (hl, -0.10, ROD_Z), 0.018, verts=10)
        for sx in (-hl, hl):
            g("rods", m_brass).sphere(0.03, (sx, -0.10, ROD_Z))
        # ghirlanda de beculete, prinsa de bara, in "zorzoane" de ~0.55 m
        n = max(4, int(hl * 2 / 0.10))
        prev = None
        for i in range(n + 1):
            x = -hl + 2 * hl * i / n
            sw = max(1, round(2 * hl / 0.55))
            z = ROD_Z - 0.04 - 0.13 * abs(math.sin(math.pi * sw * i / n))
            p = (x, -0.15, z)
            if prev:
                g("xmas_wire", m_wire).segment(prev, p, 0.003, verts=4)
            prev = p
            if 0 < i < n:
                col = bulb_i % 4
                g("xmas_%d" % col, m_xmas[col]).sphere(0.016, (x, -0.155, z - 0.025), scale=(1, 1, 1.4))
                bulb_i += 1


def gold_frame(w, h, z, y=-0.16):
    """Rama aurie ornata: rama groasa + o treapta interioara + rozete in colturi."""
    gf = g("gold", m_gold)
    t = 0.07
    gf.box((w + 2 * t, 0.05, t), (0, y, z + h / 2 + t / 2))
    gf.box((w + 2 * t, 0.05, t), (0, y, z - h / 2 - t / 2))
    gf.box((t, 0.05, h), (-w / 2 - t / 2, y, z))
    gf.box((t, 0.05, h), (w / 2 + t / 2, y, z))
    for (sx, sz) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        gf.sphere(0.035, (sx * (w / 2 + t / 2), y - 0.03, z + sz * (h / 2 + t / 2)))
    gf.box((w + 0.02, 0.03, 0.015), (0, y - 0.02, z + h / 2 + 0.005))
    gf.box((w + 0.02, 0.03, 0.015), (0, y - 0.02, z - h / 2 - 0.005))
    # sfoara de care atarna tabloul, pana la bara cortinei
    for sx in (-1, 1):
        g("cord", m_iron).segment((sx * w * 0.3, y + 0.01, z + h / 2 + t), (sx * 0.05, -0.10, ROD_Z - 0.02), 0.003, verts=4)


# ---- tabloul cu calul: pe peretele din spate (primul lucru vazut cand intri), sub firma
with frame(WALLS[1][0], 0):
    g("painting_horse", m_horse, keep_uv=True).plane((0.80, 1.00), (0, -0.165, 1.45), rot=(R90, 0, 0))
    gold_frame(0.80, 1.00, 1.45)
    # firma "Welcome": scandura inchisa, scris de neon cald, chenar de becuri
    g("sign_board", m_sign_board).box((1.50, 0.05, 0.46), (0, -0.17, 2.70))
    g("glow_welcome", m_neon_warm).text3d("Welcome", 0.30, (0, -0.205, 2.68), font=F_SCRIPT, depth=0.008)
    for i in range(26):                                              # becurile din chenar
        t_ = i / 26
        per = 2 * (1.40 + 0.36)
        d = t_ * per
        if d < 1.40:   p = (-0.70 + d, 2.88)
        elif d < 1.76: p = (0.70, 2.88 - (d - 1.40))
        elif d < 3.16: p = (0.70 - (d - 1.76), 2.52)
        else:          p = (-0.70, 2.52 + (d - 3.16))
        g("glow_marquee", m_flame).sphere(0.018, (p[0], -0.20, p[1]))

# ---- tabloul cu clovnul: pe peretele din stanga
with frame(WALLS[0][0], 90):
    g("painting_clown", m_clown, keep_uv=True).plane((0.70, 0.875), (0, -0.165, 1.55), rot=(R90, 0, 0))
    gold_frame(0.70, 0.875, 1.55)

# ---- covorul
g("rug", m_rug, keep_uv=True).plane((1.90, 1.52), (1.55, 1.25, 0.022))

# ---- doua plante mari, in colturi (ghiveci de lut + frunze lungi)
for (px, py, h) in ((0.55, 0.55, 1.0), (2.50, 2.05, 1.2)):
    lathe(g("pots", m_pot), (px, py, 0.0), [(0.0, 0.0), (0.14, 0.0), (0.17, 0.36), (0.20, 0.38), (0.20, 0.42), (0.0, 0.42)], n=20)
    g("soil", m_soil).cyl(0.175, 0.02, (px, py, 0.40))
    leaf_cluster(g("leaves", m_leaf), (px, py, 0.42), 9, h * 0.55, 0.06, rnd, tilt=(10, 35))
    leaf_cluster(g("leaves", m_leaf), (px, py, 0.42), 11, h * 0.45, 0.055, rnd, tilt=(40, 75))

# ---- candelabrul de alama cu 5 lumanari
CH = Vector((1.50, 1.25, 2.95))
br = g("chandelier", m_brass)
br.segment((CH.x, CH.y, CEIL), (CH.x, CH.y, CH.z + 0.05), 0.010, verts=8)
br.cyl(0.07, 0.03, (CH.x, CH.y, CEIL - 0.015))
br.sphere(0.06, (CH.x, CH.y, CH.z), scale=(1, 1, 1.3))
br.sphere(0.025, (CH.x, CH.y, CH.z - 0.10))
br.torus(0.26, 0.012, (CH.x, CH.y, CH.z + 0.02))
for k in range(5):
    a = 2 * math.pi * k / 5
    tip = Vector((CH.x + math.cos(a) * 0.30, CH.y + math.sin(a) * 0.30, CH.z + 0.05))
    br.segment((CH.x, CH.y, CH.z), (tip.x * 0.6 + CH.x * 0.4, tip.y * 0.6 + CH.y * 0.4, CH.z - 0.05), 0.010, verts=6)
    br.segment((tip.x * 0.6 + CH.x * 0.4, tip.y * 0.6 + CH.y * 0.4, CH.z - 0.05), tip, 0.010, verts=6)
    br.cyl(0.035, 0.015, tip + Vector((0, 0, 0.005)))
    g("candles", m_wax).cyl(0.016, 0.10, tip + Vector((0, 0, 0.06)), verts=10)
    g("glow_flames", m_flame).sphere(0.014, tip + Vector((0, 0, 0.13)), scale=(1, 1, 1.8))
print("CHANDELIER_GL glm::vec3(%.2ff, %.2ff, %.2ff)" % (CH.x, CH.z + 0.1, -CH.y))

# =====================================================================
# 3. GEAMURILE
# =====================================================================
W = {}
def w_(name, mat, keep_uv=False):
    if name not in W:
        W[name] = Group(name, mat, keep_uv)
    return W[name]

def wavy_sheet(grp, x0, x1, z0, z1, y, amp=0.025, folds=14, flip=False):
    """Perdea: o foaie ondulata (sin pe x). flip = aceeasi foaie, vazuta din partea cealalta."""
    n = folds * 4
    verts, faces = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        dy = amp * math.sin(i / n * folds * 2 * math.pi)
        verts += [(x, y + dy, z0), (x, y + dy, z1)]
    for i in range(n):
        a, b, c_, d = 2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1
        faces.append((a, d, c_, b) if flip else (a, b, c_, d))
    me = bpy.data.meshes.new("sheet")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("sheet", me)
    bpy.context.scene.collection.objects.link(o)
    return grp._finish(o, smooth=True)

# ---- cele doua geamuri mari din fata (golurile din bar.obj: x 10..15 si 17.5..22.5, z 0.9..2.9)
for (x0, x1) in ((10.0, 15.0), (17.5, 22.5)):
    xc, wd = (x0 + x1) / 2, x1 - x0
    fr = w_("frame", m_frame)
    fr.box((0.09, 0.12, 2.0), (x0 + 0.045, 0, 1.9))
    fr.box((0.09, 0.12, 2.0), (x1 - 0.045, 0, 1.9))
    fr.box((wd, 0.12, 0.09), (xc, 0, 0.945))
    fr.box((wd, 0.12, 0.09), (xc, 0, 2.855))
    fr.box((wd - 0.18, 0.08, 0.06), (xc, 0, 2.30))                  # bara orizontala (oberlicht)
    for k in range(1, 4):                                            # 3 montanti -> 4 ochiuri
        fr.box((0.06, 0.08, 1.84), (x0 + wd * k / 4, 0, 1.90))
    gl = w_("glass", m_glass, keep_uv=True)
    gl.plane((wd, 2.0), (xc, -0.002, 1.9), rot=(R90, 0, 0))         # fata spre strada
    gl.plane((wd, 2.0), (xc, 0.002, 1.9), rot=(-R90, 0, 0))         # fata spre interior
    w_("sill_out", m_concrete).box((wd + 0.24, 0.22, 0.06), (xc, -0.24, 0.87))
    w_("sill_snow", m_snow).box((wd + 0.10, 0.17, 0.045), (xc, -0.25, 0.92))
    w_("sill_in", m_wood).box((wd + 0.10, 0.05, 0.035), (xc, 0.175, 0.895))
    # perdele scurte (pe jumatatea de jos), pe o bara de alama, in interior
    w_("rod", m_brass).segment((x0 + 0.05, 0.185, 1.76), (x1 - 0.05, 0.185, 1.76), 0.010)
    for half in ((x0 + 0.08, xc - 0.03), (xc + 0.03, x1 - 0.08)):
        wavy_sheet(w_("curtain", m_curtain), half[0], half[1], 1.0, 1.74, 0.172, amp=0.010, folds=10)
        wavy_sheet(w_("curtain", m_curtain), half[0], half[1], 1.0, 1.74, 0.176, amp=0.010, folds=10, flip=True)

# ---- geamuri mate pe pereti laterali si pe spate (doar pe dinafara, ca la orice cladire veche)
def frosted_window(loc, angle, w, h, lit, bars=False):
    """In cadrul local: peretele = planul y = 0, strada = -Y."""
    with frame(loc, angle):
        fr = w_("frame", m_frame)
        fr.box((w + 0.12, 0.06, 0.07), (0, -0.03, h / 2 + 0.035))
        fr.box((w + 0.12, 0.06, 0.07), (0, -0.03, -h / 2 - 0.035))
        fr.box((0.07, 0.06, h), (-w / 2 - 0.035, -0.03, 0))
        fr.box((0.07, 0.06, h), (w / 2 + 0.035, -0.03, 0))
        fr.box((0.04, 0.05, h), (0, -0.035, 0))                       # montantul din mijloc
        key = "glow_frost" if lit else "frost_dark"
        w_(key, m_frost_warm if lit else m_frost_dark, keep_uv=True).plane((w, h), (0, -0.012, 0), rot=(R90, 0, 0))
        w_("sill_out", m_concrete).box((w + 0.24, 0.16, 0.05), (0, -0.08, -h / 2 - 0.095))
        w_("sill_snow", m_snow).box((w + 0.10, 0.12, 0.04), (0, -0.09, -h / 2 - 0.05))
        if bars:
            for k in range(5):
                x = -w / 2 + w * (k + 0.5) / 5
                w_("bars", m_iron).segment((x, -0.10, -h / 2 - 0.05), (x, -0.10, h / 2 + 0.05), 0.010, verts=6)
            for z in (-h / 4, h / 4):
                w_("bars", m_iron).segment((-w / 2, -0.10, z), (w / 2, -0.10, z), 0.010, verts=6)

WALL = 0.15
frosted_window((-WALL, 4.0, 2.0), -90, 1.4, 1.2, lit=True)                      # sala principala
frosted_window((-WALL, 13.5, 2.1), -90, 1.2, 1.0, lit=True, bars=True)          # bucataria
frosted_window((24.0 + WALL, 3.0, 2.0), 90, 1.4, 1.2, lit=True)                 # lounge
frosted_window((24.0 + WALL, 10.0, 2.2), 90, 1.2, 0.8, lit=False, bars=True)    # sala de biliard
frosted_window((24.0 + WALL, 13.5, 2.2), 90, 1.2, 0.8, lit=False, bars=True)
frosted_window((3.0, 16.0 + WALL, 2.1), 180, 1.2, 1.0, lit=True, bars=True)     # bucataria, spate
frosted_window((8.0, 16.0 + WALL, 2.6), 180, 0.8, 0.5, lit=False, bars=True)    # magazia
frosted_window((11.5, 16.0 + WALL, 2.7), 180, 0.7, 0.45, lit=True)              # toalete
frosted_window((14.5, 16.0 + WALL, 2.7), 180, 0.7, 0.45, lit=True)


# =====================================================================
# 4. EXPORT
# =====================================================================
LIGHTS_A, LIGHTS_B = ("xmas_0", "xmas_1"), ("xmas_2", "xmas_3")
static = [k for k in G if not k.startswith("glow_") and k not in LIGHTS_A + LIGHTS_B]
export_obj([G[k].join() for k in static], os.path.join(OUT, "entrance.obj"))
export_obj([G[k].join() for k in G if k.startswith("glow_")], os.path.join(OUT, "entrance_glow.obj"))
export_obj([G[k].join() for k in LIGHTS_A], os.path.join(OUT, "entrance_lights_a.obj"))
export_obj([G[k].join() for k in LIGHTS_B], os.path.join(OUT, "entrance_lights_b.obj"))
export_obj([grp.join() for k, grp in W.items() if k not in ("glass", "glow_frost")], os.path.join(OUT, "windows.obj"))
export_obj([W["glow_frost"].join()], os.path.join(OUT, "windows_glow.obj"))
export_obj([W["glass"].join()], os.path.join(OUT, "windows_glass.obj"))
print("DONE")
