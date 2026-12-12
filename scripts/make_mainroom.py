# =====================================================================
#  make_mainroom.py - Mobila si decorul salii mari (x 0 .. 16, y 0 .. 11)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_mainroom.py
#
#  Ce adauga:
#    - o scena mica (langa peretele din fata, x 7.4 .. 9.95): cortina neagra, tobe complete,
#      chitara electrica pe suport, microfon pe stativ, amplificatoare, monitoare, doua
#      proiectoare pe o bara sub tavan si firma de neon "LIVE MUSIC"
#    - 4 mese cu scaune nepotrivite (lumanari, halbe, scrumiere), 3 butoaie-masa cu scaune inalte
#    - doi stalpi de lemn cu o grinda sub tavan
#    - 3 lampi suspendate deasupra tejghelei, firma de neon "COLD BEER", tabla cu meniul
#    - un pinball cu becuri care clipesc
#
#  Rezultat, in proiect/objects/mainroom/:
#    mainroom.obj        - tot ce e static
#    mainroom_glow.obj   - ce lumineaza singur (becuri, neoane, lumanari, ecrane)
#    pinball_a.obj       } becurile pinball-ului: doua seturi care se aprind pe rand
#    pinball_b.obj       }
# =====================================================================
import bpy, math, os, sys, random
sys.path.append(os.path.dirname(__file__))
from pg_tools import *
from room_tools import *

reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "mainroom")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")
F_IMPACT, F_BOLD = font("impact.ttf"), font("arialbd.ttf")
F_CHALK = font("segoepr.ttf") or F_BOLD
rnd = random.Random(8)

# =====================================================================
# 1. MATERIALE
# =====================================================================
S = lambda name, c1, c2=None, base=6, grime=0.0: solid(name, OUT, c1, c2, base=base, grime=grime)
m_table = S("table_wood", (0.20, 0.11, 0.05), (0.34, 0.20, 0.10), 14, 0.35)
m_dark = S("dark_wood", (0.08, 0.05, 0.03), (0.16, 0.10, 0.06), 12, 0.3)
m_beam = S("beam_wood", (0.14, 0.08, 0.04), (0.26, 0.16, 0.08), 18, 0.45)
m_black = S("black_paint", (0.02, 0.02, 0.02), (0.06, 0.06, 0.06), 10, 0.3)
m_green_chair = S("green_paint", (0.08, 0.16, 0.12), (0.14, 0.24, 0.18), 10, 0.5)
m_grey = S("grey_metal", (0.28, 0.29, 0.30), (0.40, 0.41, 0.42), 10, 0.3)
m_chrome = S("chrome", (0.55, 0.56, 0.58), (0.82, 0.83, 0.85), 10)
m_iron = S("iron", (0.05, 0.05, 0.05), (0.12, 0.12, 0.13), 10, 0.4)
m_brass = S("cymbal_brass", (0.55, 0.40, 0.12), (0.80, 0.62, 0.25), 20, 0.15)
m_shell = S("drum_shell", (0.25, 0.03, 0.05), (0.42, 0.06, 0.08), 30)
m_head = S("drum_head", (0.80, 0.78, 0.70), (0.92, 0.90, 0.84), 8, 0.2)
m_tolex = S("amp_tolex", (0.02, 0.02, 0.02), (0.07, 0.07, 0.07), 32)
m_seat = S("stool_seat", (0.03, 0.03, 0.03), (0.10, 0.08, 0.07), 10, 0.3)
m_stage = S("stage_floor", (0.04, 0.035, 0.03), (0.10, 0.09, 0.08), 16, 0.5)
m_beer = S("beer", (0.55, 0.30, 0.04), (0.85, 0.55, 0.10), 8)
m_foam = S("foam", (0.90, 0.86, 0.75), (0.98, 0.95, 0.88), 12)
m_ash = S("ashtray", (0.10, 0.10, 0.11), (0.25, 0.25, 0.27), 8)
m_bottle = S("bottle_green", (0.04, 0.16, 0.06), (0.08, 0.28, 0.10), 8)
m_enamel = S("lamp_enamel", (0.06, 0.16, 0.10), (0.12, 0.26, 0.16), 10, 0.3)
m_bulb = S("bulb_warm", (1.0, 0.85, 0.55), (1.0, 0.92, 0.70))
m_candle = S("candle_glass", (0.85, 0.25, 0.10), (1.0, 0.55, 0.20))
m_cabinet = S("pinball_cabinet", (0.30, 0.03, 0.05), (0.45, 0.06, 0.08), 10, 0.3)
m_red_lamp = S("lamp_red", (1.0, 0.15, 0.10), (1.0, 0.35, 0.25))
m_neon_amber = S("neon_amber", (1.0, 0.65, 0.20), (1.0, 0.78, 0.40))
m_neon_pink = S("neon_pink", (1.0, 0.25, 0.55), (1.0, 0.45, 0.70))
m_lens = S("par_lens", (1.0, 0.80, 0.55), (1.0, 0.90, 0.70))
m_xmas = [S("pin_%d" % i, c, c) for i, c in
          enumerate([(1.0, 0.20, 0.15), (1.0, 0.85, 0.25), (0.25, 0.90, 1.0), (1.0, 0.40, 0.90)])]
N = 256
yy, xx = np.mgrid[0:N, 0:N] / (N - 1)
# stejarul butoaielor: doage verticale (dungi) + noduri
staves = mix((0.22, 0.13, 0.06), (0.40, 0.25, 0.12), 0.55 + 0.35 * (np.abs(np.sin(xx * math.pi * 10)) ** 0.2 - 0.6) + noise(N, base=10) * 0.4)
m_oak = material("barrel_oak", save_png(dirt(staves, 0.3), P("barrel_oak")))
# catifeaua neagra din spatele scenei
velvet = mix((0.02, 0.02, 0.03), (0.09, 0.08, 0.10), 0.5 + 0.5 * np.sin(xx * 2 * math.pi * 6) * 0.6 + noise(N, base=10) * 0.3)
m_velvet = material("stage_velvet", save_png(velvet, P("stage_velvet")))
# panza de difuzor (tesatura)
weave = 0.5 + 0.25 * np.sin(xx * N * 0.9) * np.sin(yy * N * 0.9)
m_grille = material("speaker_grille", save_png(mix((0.05, 0.05, 0.05), (0.20, 0.19, 0.17), weave), P("speaker_grille")))


def card(name, aspect, bg, draw, px=512, grime=0.2):
    c = Card(aspect, bg)
    draw(c)
    return c.render(P(name), px, grime=grime, scratches=False)


def sunburst(c):
    for k in range(12):
        t = k / 11
        c.disc((0, 0), 0.50 * (1 - t) + 0.05, tuple(a * (1 - t) + b * t for a, b in zip((0.12, 0.04, 0.02), (0.95, 0.62, 0.15))))
m_sunburst = card("guitar_sunburst", 1.0, (0.05, 0.02, 0.01), sunburst, px=256)


def chalk_menu(c):
    c.rect((0, 0), (0.98, 0.74), (0.32, 0.20, 0.10)); c.rect((0, 0), (0.92, 0.68), (0.08, 0.10, 0.09))
    W_ = (0.90, 0.90, 0.85)
    c.text("TONIGHT", (0, 0.25), 0.085, (0.95, 0.85, 0.45), F_CHALK)
    c.text("live music from 9 PM", (0, 0.16), 0.045, (0.70, 0.85, 0.95), F_CHALK)
    items = [("Draft beer", "2.50"), ("House wine", "3.00"), ("Whiskey", "4.00"), ("Hot tea with rum", "3.50"), ("Nachos", "5.00")]
    for i, (a, b) in enumerate(items):
        y = 0.06 - i * 0.075
        c.text(a, (-0.38, y), 0.048, W_, F_CHALK, align="LEFT")
        c.text(b, (0.38, y), 0.048, W_, F_CHALK, align="RIGHT")
        c.line((-0.02, y - 0.01), (0.24, y - 0.01), 0.004, (0.55, 0.55, 0.52))
m_chalk = card("chalkboard", 0.75, (0.08, 0.10, 0.09), chalk_menu, grime=0.35)


def backglass(c):
    c.rect((0, 0.02), (1.0, 0.70), (0.05, 0.03, 0.15))
    for _ in range(40):
        c.disc((rnd.uniform(-0.48, 0.48), rnd.uniform(-0.15, 0.40)), rnd.uniform(0.004, 0.010), (0.95, 0.95, 1.0))
    c.disc((0.28, 0.22), 0.14, (0.90, 0.45, 0.15)); c.disc((0.25, 0.25), 0.10, (0.98, 0.65, 0.25))
    c.text("STAR RIDER", (-0.08, 0.12), 0.14, (0.98, 0.85, 0.20), F_IMPACT, rot=0.05)
    c.rect((0, -0.30), (0.80, 0.12), (0.02, 0.02, 0.02))
    c.text("0 0 4 2 1 5 0", (0, -0.30), 0.075, (1.0, 0.55, 0.10), F_BOLD)
m_backglass = card("pinball_backglass", 0.833, (0.05, 0.03, 0.15), backglass)


def playfield(c):
    c.rect((0, 0), (1.0, 1.9), (0.10, 0.12, 0.35))
    c.poly([(-0.5, -0.95), (-0.5, -0.55), (-0.12, -0.80)], (0.85, 0.20, 0.20))
    c.poly([(0.5, -0.95), (0.5, -0.55), (0.12, -0.80)], (0.85, 0.20, 0.20))
    for (x, y, col) in ((-0.2, 0.45, (0.95, 0.80, 0.20)), (0.2, 0.45, (0.25, 0.85, 0.95)), (0.0, 0.25, (0.95, 0.40, 0.80))):
        c.disc((x, y), 0.10, (0.95, 0.95, 0.95)); c.disc((x, y), 0.08, col)
    for k in range(5):
        c.disc((-0.30 + k * 0.15, -0.20), 0.03, (1.0, 0.6, 0.1))
    for k in range(4):
        c.rect((-0.30 + k * 0.2, 0.78), (0.04, 0.22), (0.95, 0.95, 0.95))
    c.line((-0.12, -0.80), (-0.02, -0.86), 0.04, (0.95, 0.95, 0.95)); c.line((0.12, -0.80), (0.02, -0.86), 0.04, (0.95, 0.95, 0.95))
    c.text("STAR RIDER", (0, -0.45), 0.10, (0.98, 0.85, 0.20), F_IMPACT)
m_playfield = card("pinball_playfield", 1.9, (0.10, 0.12, 0.35), playfield)

def drum_logo(c):
    c.disc((0, 0), 0.49, (0.85, 0.82, 0.74))
    c.disc((0, 0), 0.30, (0.45, 0.06, 0.08)); c.disc((0, 0), 0.27, (0.85, 0.82, 0.74))
m_kick = card("kick_head", 1.0, (0.85, 0.82, 0.74), drum_logo, px=256)

# =====================================================================
# 2. AJUTOARE
# =====================================================================
G = {}
def g(name, mat, keep_uv=False):
    if name not in G:
        G[name] = Group(name, mat, keep_uv)
    return G[name]

def face_angle(p, target):
    """Unghiul (grade) pentru frame(), ca -Y local sa priveasca spre target."""
    dx, dy = target[0] - p[0], target[1] - p[1]
    return math.degrees(math.atan2(dx, -dy))

def cymbal(center, r, tilt=(0.0, 0.0)):
    with mframe(Matrix.Translation(Vector(center)) @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y")):
        lathe(g("cymbals", m_brass), (0, 0, 0), [(0.0, 0.028), (0.035, 0.024), (0.05, 0.008), (r, -0.004),
                                                 (r, 0.0), (0.05, 0.012), (0.035, 0.030), (0.0, 0.036)], n=28)

def stand(base, top, legs=3, spread=0.22):
    st = g("stands", m_chrome)
    st.segment(base[:2] + (base[2] + 0.18,), top, 0.012, verts=8)
    for k in range(legs):
        a = 2 * math.pi * k / legs + 0.4
        st.segment((base[0], base[1], base[2] + 0.18), (base[0] + math.cos(a) * spread, base[1] + math.sin(a) * spread, base[2]), 0.010, verts=6)

def drum(center, r, depth, axis="z", tilt=0.0):
    """Toba: corp (cilindru) + fete + cercuri cromate. axis z = in sus, y = culcata (toba mare)."""
    rot = (R90, 0, 0) if axis == "y" else (tilt, 0, 0)
    m = Matrix.Translation(Vector(center)) @ Matrix.Rotation(rot[0], 4, "X")
    with mframe(m):
        g("drum_shells", m_shell).cyl(r, depth, (0, 0, 0), verts=28)
        for s_ in (-1, 1):
            g("drum_heads", m_head).cyl(r * 0.98, 0.004, (0, 0, s_ * depth / 2), verts=28)
            g("drum_hoops", m_chrome).torus(r, 0.010, (0, 0, s_ * depth / 2))

# =====================================================================
# 3. SCENA (x 7.4 .. 9.95, y 0.15 .. 2.25, inalta de 0.30)
# =====================================================================
SX0, SX1, SY0, SY1, Z0 = 7.4, 9.95, 0.15, 2.25, 0.30
g("stage", m_stage).box((SX1 - SX0, SY1 - SY0, Z0), ((SX0 + SX1) / 2, (SY0 + SY1) / 2, Z0 / 2))
g("stage_trim", m_chrome).box((SX1 - SX0, 0.02, 0.03), ((SX0 + SX1) / 2, SY1 + 0.005, Z0 - 0.015))
g("stage", m_stage).box((0.60, 0.30, 0.15), (9.55, SY1 + 0.15, 0.075))                   # treapta
# cortina neagra pe peretele din spatele scenei (fata spre +Y)
with frame(((SX0 + SX1) / 2, 0.15, 0.0), 180):
    hl = (SX1 - SX0) / 2
    drape(g("stage_velvet", m_velvet), -hl, hl, Z0, 3.42, -0.09, amp=0.05, pleat=0.16)
    g("stage_rod", m_iron).segment((-hl, -0.10, 3.44), (hl, -0.10, 3.44), 0.016)
    # firma de neon "LIVE MUSIC", pe o placa neagra prinsa de cortina
    g("stage_rod", m_iron).box((1.70, 0.03, 0.34), (0, -0.17, 2.95))
    g("glow_neon_pink", m_neon_pink).text3d("LIVE MUSIC", 0.24, (0, -0.19, 2.93), font=F_IMPACT, depth=0.012)

# covor sub tobe
g("drum_rug", m_dark).box((1.70, 1.10, 0.01), (8.45, 0.85, Z0 + 0.005))
ZK = Z0 + 0.01
# toba mare, culcata, cu fata (cu logo) spre public
drum((8.45, 1.05, ZK + 0.28), 0.28, 0.40, axis="y")
g("kick_head", m_kick).cyl(0.272, 0.006, (8.45, 1.255, ZK + 0.28), rot=(R90, 0, 0), verts=32)
for sx in (-1, 1):
    g("stands", m_chrome).segment((8.45 + sx * 0.22, 1.15, ZK + 0.12), (8.45 + sx * 0.32, 1.30, ZK), 0.010, verts=6)
# tobele de pe toba mare (inclinate spre tobosar) + toba de podea + toba mica
g("stands", m_chrome).segment((8.45, 1.0, ZK + 0.55), (8.45, 0.98, ZK + 0.68), 0.015)
drum((8.28, 0.95, ZK + 0.74), 0.13, 0.17, tilt=0.35)
drum((8.62, 0.95, ZK + 0.74), 0.14, 0.18, tilt=0.35)
drum((8.98, 0.68, ZK + 0.42), 0.19, 0.36)
for k in range(3):
    a = 2 * math.pi * k / 3
    g("stands", m_chrome).segment((8.98 + math.cos(a) * 0.20, 0.68 + math.sin(a) * 0.20, ZK + 0.40),
                                  (8.98 + math.cos(a) * 0.24, 0.68 + math.sin(a) * 0.24, ZK), 0.009, verts=6)
stand((8.02, 0.78, ZK), (8.02, 0.78, ZK + 0.52))
drum((8.02, 0.78, ZK + 0.58), 0.17, 0.13, tilt=0.12)
# cinele: hi-hat (doua talere), crash, ride
stand((7.75, 0.62, ZK), (7.75, 0.62, ZK + 0.90))
cymbal((7.75, 0.62, ZK + 0.84), 0.18)
cymbal((7.75, 0.62, ZK + 0.875), 0.18)
stand((7.95, 1.12, ZK), (7.98, 1.05, ZK + 1.28))
cymbal((7.98, 1.05, ZK + 1.30), 0.22, tilt=(0.30, -0.20))
stand((9.10, 1.10, ZK), (9.08, 1.02, ZK + 1.08))
cymbal((9.08, 1.02, ZK + 1.10), 0.25, tilt=(0.25, 0.25))
# scaunul tobosarului
stand((8.45, 0.50, ZK), (8.45, 0.50, ZK + 0.48))
g("stool_seats", m_seat).cyl(0.17, 0.08, (8.45, 0.50, ZK + 0.52), verts=20)
# bete pe toba mica
for dx in (-0.03, 0.03):
    g("sticks", m_table).segment((8.0 + dx, 0.70, ZK + 0.66), (8.12 + dx, 0.95, ZK + 0.67), 0.007, verts=6)

# --- chitara electrica pe suport (dreapta scenei), cu fata spre public
GX, GY = 9.55, 1.35
with frame((GX, GY, Z0), 180):
    st = g("stands", m_iron)
    st.segment((0, 0.32, 0.0), (0, 0.27, 0.95), 0.012, verts=6)                         # stalpul din spate
    for sx in (-1, 1):
        st.segment((sx * 0.20, -0.15, 0.0), (sx * 0.12, 0.02, 0.12), 0.010, verts=6)     # picioarele din fata
        st.segment((sx * 0.12, 0.02, 0.12), (0, 0.32, 0.02), 0.010, verts=6)
    st.segment((-0.14, 0.02, 0.12), (0.14, 0.02, 0.12), 0.012, verts=6)                 # leaganul
    st.box((0.10, 0.03, 0.03), (0, 0.27, 0.95))                                           # furca de sus
    with mframe(Matrix.Rotation(math.radians(-15), 4, "X")):                             # chitara se lasa pe spate
        gb = g("guitar_body", m_sunburst)
        gb.cyl(0.170, 0.045, (0, 0, 0.30), rot=(R90, 0, 0), verts=32)
        gb.cyl(0.135, 0.045, (0.01, 0, 0.53), rot=(R90, 0, 0), verts=32)
        gb.box((0.20, 0.045, 0.16), (0.005, 0, 0.42))
        g("pickguard", m_head).cyl(0.095, 0.004, (0.035, -0.024, 0.40), rot=(R90, 0, 0), verts=24)
        for z in (0.36, 0.47):
            g("pickups", m_black).box((0.085, 0.012, 0.028), (0, -0.028, z))
        g("guitar_hw", m_chrome).box((0.09, 0.012, 0.025), (0, -0.028, 0.26))            # puntea
        for k in range(3):
            g("guitar_hw", m_chrome).cyl(0.012, 0.015, (0.10 - k * 0.012, -0.028, 0.24 + k * 0.05), rot=(R90, 0, 0), verts=10)
        g("guitar_neck", m_table).box((0.052, 0.025, 0.47), (0, 0.004, 0.85))
        g("guitar_fret", m_dark).box((0.050, 0.006, 0.47), (0, -0.012, 0.85))
        g("guitar_neck", m_table).box((0.085, 0.018, 0.17), (0, 0.006, 1.17))
        for k in range(6):
            sx = -0.05 if k < 3 else 0.05
            g("guitar_hw", m_chrome).cyl(0.007, 0.03, (sx, 0.0, 1.11 + (k % 3) * 0.05), rot=(0, R90, 0), verts=8)
        for k in range(6):
            x = -0.018 + k * 0.0072
            g("strings", m_chrome).segment((x, -0.034, 0.26), (x * 0.8, -0.018, 1.10), 0.0012, verts=3)

# --- microfonul pe stativ, in fata scenei, indreptat spre solist
MX, MY = 8.70, 1.90
g("stands", m_chrome).cyl(0.13, 0.02, (MX, MY, Z0 + 0.01), verts=24)
g("stands", m_chrome).segment((MX, MY, Z0 + 0.02), (MX, MY, Z0 + 1.42), 0.011, verts=8)
g("stands", m_black).cyl(0.016, 0.03, (MX, MY, Z0 + 1.43))
g("mic", m_black).segment((MX, MY - 0.01, Z0 + 1.45), (MX, MY - 0.15, Z0 + 1.50), 0.018, verts=10)
g("mic_grille", m_grey).sphere(0.028, (MX, MY - 0.17, Z0 + 1.505))
prev = (MX, MY - 0.01, Z0 + 1.44)
for k, p in enumerate([(MX + 0.02, MY + 0.02, Z0 + 1.0), (MX + 0.03, MY + 0.04, Z0 + 0.03), (MX + 0.4, MY - 0.2, Z0 + 0.012),
                       (9.0, 0.9, Z0 + 0.012), (9.5, 0.75, Z0 + 0.012)]):
    g("cables", m_black).segment(prev, p, 0.006, verts=5)                                 # cablul microfonului
    prev = p

# --- amplificatoare: combo de chitara (dreapta) si "stack" de bas (stanga)
def amp(x, y, w, d, h, z, knobs=6):
    g("amps", m_tolex).box((w, d, h), (x, y, z + h / 2))
    g("amp_grille", m_grille, keep_uv=True).plane((w - 0.06, h - 0.12), (x, y + d / 2 + 0.002, z + h / 2 - 0.03), rot=(-R90, 0, 0))
    g("amp_panel", m_chrome).box((w - 0.04, 0.01, 0.05), (x, y + d / 2 + 0.004, z + h - 0.045))
    for k in range(knobs):
        g("amp_knobs", m_black).cyl(0.012, 0.018, (x - w / 2 + 0.08 + k * (w - 0.16) / max(1, knobs - 1), y + d / 2 + 0.012, z + h - 0.045),
                                    rot=(R90, 0, 0), verts=10)
    g("glow_amp_led", m_red_lamp).sphere(0.008, (x + w / 2 - 0.04, y + d / 2 + 0.01, z + h - 0.045))
amp(9.50, 0.45, 0.62, 0.30, 0.50, Z0)
amp(7.72, 0.45, 0.58, 0.38, 0.72, Z0, knobs=0)
amp(7.72, 0.45, 0.58, 0.32, 0.20, Z0 + 0.72, knobs=5)
# monitoare de scena (pana inclinata, cu fata spre muzicieni)
for mx in (7.95, 9.35):
    with mframe(Matrix.Translation((mx, 2.03, Z0 + 0.13)) @ Matrix.Rotation(-0.55, 4, "X")):
        g("amps", m_tolex).box((0.46, 0.30, 0.22), (0, 0, 0))
        g("amp_grille", m_grille, keep_uv=True).plane((0.40, 0.18), (0, -0.152, 0), rot=(R90, 0, 0))

# --- bara de lumini sub tavan + doua proiectoare indreptate spre microfon
TY = 2.55
g("truss", m_iron).segment((SX0 - 0.1, TY, 3.25), (SX1 + 0.1, TY, 3.25), 0.025)
for x in (SX0 + 0.2, SX1 - 0.2):
    g("truss", m_iron).segment((x, TY, 3.25), (x, TY, 3.6), 0.012)
MIC = Vector((MX, MY - 0.2, Z0 + 1.35))
for x in (7.85, 9.55):
    p0 = Vector((x, TY, 3.12))
    d = (MIC - p0).normalized()
    g("truss", m_iron).segment((x, TY, 3.25), p0, 0.010)
    g("par_cans", m_black).segment(p0 - d * 0.12, p0 + d * 0.12, 0.10, verts=16)
    g("glow_par", m_lens).segment(p0 + d * 0.12, p0 + d * 0.125, 0.085, verts=16)
    print("SPOT_GL pos glm::vec3(%.2ff, %.2ff, %.2ff) dir glm::vec3(%.3ff, %.3ff, %.3ff)" % (p0.x, p0.z, -p0.y, d.x, d.z, -d.y))

# =====================================================================
# 4. MESE CU SCAUNE NEPOTRIVITE
# =====================================================================
def chair(p, target, style):
    with frame((p[0], p[1], 0.0), face_angle(p, target) + rnd.uniform(-12, 12)):
        if style == "bentwood":                         # scaun "Thonet", negru
            m_ = g("chair_black", m_black)
            m_.cyl(0.21, 0.035, (0, 0, 0.45), verts=24)
            for (lx, ly) in ((-0.15, -0.15), (0.15, -0.15), (-0.13, 0.15), (0.13, 0.15)):
                m_.segment((lx * 1.15, ly * 1.15, 0.0), (lx, ly, 0.44), 0.014, verts=6)
            m_.torus(0.16, 0.008, (0, 0, 0.20))
            for sx in (-1, 1):
                m_.segment((sx * 0.13, 0.15, 0.45), (sx * 0.15, 0.20, 0.90), 0.012, verts=6)
            with mframe(Matrix.Translation((0, 0.19, 0.74)) @ Matrix.Rotation(R90, 4, "X")):
                m_.torus(0.15, 0.011, (0, 0, 0), scale=(1, 1.1, 1))
        elif style == "ladder":                          # scaun de lemn cu spatar din sipci
            w_ = g("chair_wood", m_table)
            w_.box((0.42, 0.42, 0.04), (0, 0, 0.45))
            for (lx, ly) in ((-0.18, -0.18), (0.18, -0.18)):
                w_.box((0.035, 0.035, 0.43), (lx, ly, 0.215))
            for sx in (-1, 1):
                w_.box((0.035, 0.035, 0.92), (sx * 0.18, 0.18, 0.46))
            for z in (0.62, 0.74, 0.86):
                w_.box((0.36, 0.02, 0.06), (0, 0.18, z))
        else:                                            # scaun pliant de metal, verde ros
            m_ = g("chair_green", m_green_chair)
            m_.box((0.40, 0.38, 0.03), (0, 0, 0.45))
            m_.box((0.38, 0.03, 0.18), (0, 0.20, 0.80))
            mt = g("chair_tubes", m_grey)
            for sx in (-1, 1):
                mt.segment((sx * 0.18, -0.20, 0.0), (sx * 0.18, 0.21, 0.90), 0.011, verts=6)
                mt.segment((sx * 0.18, 0.20, 0.0), (sx * 0.18, -0.15, 0.45), 0.011, verts=6)

def table_props(cx, cy, top_z, n_glasses):
    g("glow_candles", m_candle).cyl(0.035, 0.07, (cx + 0.05, cy - 0.04, top_z + 0.035), verts=12)
    for k in range(n_glasses):
        a = rnd.uniform(0, 2 * math.pi)
        x, y = cx + math.cos(a) * 0.22, cy + math.sin(a) * 0.22
        fill = rnd.uniform(0.3, 0.9)
        g("beer", m_beer).cyl(0.04, 0.15 * fill, (x, y, top_z + 0.075 * fill), verts=12)
        g("foam", m_foam).cyl(0.041, 0.015, (x, y, top_z + 0.15 * fill + 0.007), verts=12)
    lathe(g("ashtrays", m_ash), (cx - 0.15, cy + 0.12, top_z), [(0.0, 0.0), (0.07, 0.0), (0.075, 0.03), (0.06, 0.03), (0.05, 0.012), (0.0, 0.012)], n=16)
    if rnd.random() < 0.6:
        lathe(g("bottles", m_bottle), (cx + 0.18, cy + 0.15, top_z),
              [(0.0, 0.0), (0.035, 0.0), (0.036, 0.16), (0.014, 0.21), (0.012, 0.27), (0.0, 0.27)], n=12)

TABLES = [  # (x, y, tip, numar scaune)
    (3.5, 3.6, "round", 3),
    (6.5, 4.3, "square", 4),
    (9.4, 4.5, "round", 3),
    (3.0, 6.1, "round", 2),
]
styles = ["bentwood", "ladder", "metal"]
for ti, (tx, ty, kind, nch) in enumerate(TABLES):
    tw = g("tables", m_table)
    if kind == "round":
        tw.cyl(0.42, 0.04, (tx, ty, 0.74), verts=32)
        g("table_base", m_iron).segment((tx, ty, 0.03), (tx, ty, 0.72), 0.035, verts=10)
        g("table_base", m_iron).cyl(0.24, 0.03, (tx, ty, 0.015), verts=20)
    else:
        tw.box((0.80, 0.80, 0.04), (tx, ty, 0.74))
        for (sx, sy) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            tw.box((0.05, 0.05, 0.72), (tx + sx * 0.34, ty + sy * 0.34, 0.36))
    table_props(tx, ty, 0.76, rnd.randint(1, 3))
    for k in range(nch):
        a = 2 * math.pi * k / nch + ti * 0.7 + rnd.uniform(-0.25, 0.25)
        r = 0.62 + rnd.uniform(-0.03, 0.10)
        chair((tx + math.cos(a) * r, ty + math.sin(a) * r), (tx, ty), styles[(ti + k) % 3])

# --- butoaie folosite ca mese inalte, cu cate doua scaune de bar
for (bx, by) in ((12.2, 3.0), (12.6, 5.4), (12.9, 7.9)):
    lathe(g("barrels", m_oak), (bx, by, 0.0), [(0.0, 0.0), (0.27, 0.0), (0.31, 0.25), (0.32, 0.45), (0.31, 0.65), (0.27, 0.90), (0.0, 0.90)], n=28)
    for z, r in ((0.10, 0.285), (0.30, 0.315), (0.60, 0.315), (0.80, 0.285)):
        g("hoops", m_iron).torus(r + 0.004, 0.012, (bx, by, z))
    g("tables", m_table).cyl(0.40, 0.045, (bx, by, 1.05), verts=32)
    g("table_base", m_iron).segment((bx, by, 0.90), (bx, by, 1.03), 0.03)
    table_props(bx, by, 1.075, rnd.randint(1, 2))
    for sx in (-1, 1):
        x = bx + sx * 0.62
        stand((x, by, 0.0), (x, by, 0.72), legs=4, spread=0.20)
        g("stools_ring", m_chrome).torus(0.16, 0.010, (x, by, 0.30))
        g("stool_seats", m_seat).cyl(0.18, 0.07, (x, by, 0.76), verts=20)

# =====================================================================
# 5. STALPI SI GRINDA
# =====================================================================
BY = 5.6
g("beams", m_beam).box((15.9, 0.22, 0.22), (8.0, BY, 3.49))
for px in (5.0, 10.8):
    g("beams", m_beam).box((0.24, 0.24, 3.38), (px, BY, 1.69))
    g("beams", m_beam).box((0.30, 0.30, 0.12), (px, BY, 0.06))
    for s_ in (-1, 1):
        g("beams", m_beam).box((0.10, 0.10, 0.80), (px + s_ * 0.30, BY, 3.12), rot=(0, s_ * math.radians(45), 0))
g("beams", m_beam).box((0.16, 0.24, 2.38), (16.0, BY, 2.19))                                 # pe peretele scund spre lounge

# =====================================================================
# 6. LAMPI SUSPENDATE DEASUPRA TEJGHELEI
# =====================================================================
for lx in (2.6, 5.0, 7.4):
    ly, lz = 8.85, 2.62
    g("lamp_cords", m_black).segment((lx, ly, 3.6), (lx, ly, lz + 0.22), 0.005, verts=5)
    g("lamp_cords", m_black).cyl(0.03, 0.05, (lx, ly, 3.585))
    lathe(g("lamp_shades", m_enamel), (lx, ly, lz), [(0.03, 0.20), (0.185, 0.005), (0.20, 0.0), (0.035, 0.22)], n=24)
    g("lamp_cords", m_black).cyl(0.025, 0.06, (lx, ly, lz + 0.17))
    g("glow_bulbs", m_bulb).sphere(0.05, (lx, ly, lz + 0.08), scale=(1, 1, 1.2))

# =====================================================================
# 7. PERETI: firma "COLD BEER" si tabla cu meniul
# =====================================================================
with frame((0.15, 4.2, 0.0), 90):                     # peretele din stanga, deasupra cabinei de telefon
    g("sign_boards", m_black).box((1.10, 0.03, 0.34), (0, -0.02, 3.05))
    g("glow_neon_amber", m_neon_amber).text3d("COLD BEER", 0.20, (0, -0.045, 3.03), font=F_IMPACT, depth=0.012)
with frame((13.1, 10.93, 0.0), 0):                     # peretele din spate, intre brad si usa
    g("chalk_frame", m_dark).box((1.36, 0.03, 1.04), (0, -0.015, 1.75))
    g("chalkboard", m_chalk, keep_uv=True).plane((1.28, 0.96), (0, -0.032, 1.75), rot=(R90, 0, 0))

# =====================================================================
# 8. PINBALL (lipit de peretele din stanga, cu fata spre sala)
# =====================================================================
with frame((0.15, 6.85, 0.0), 90):
    cab = g("pinball", m_cabinet)
    for (lx, ly, top) in ((-0.30, -0.30, 0.80), (0.30, -0.30, 0.80), (-0.30, -1.30, 0.74), (0.30, -1.30, 0.74)):
        g("pinball_legs", m_chrome).segment((lx, ly, 0.0), (lx, ly, top), 0.02, verts=8)
        g("pinball_legs", m_chrome).cyl(0.03, 0.02, (lx, ly, 0.01))
    with mframe(Matrix.Translation((0, -0.80, 0.88)) @ Matrix.Rotation(0.06, 4, "X")):
        cab.box((0.68, 1.25, 0.24), (0, 0, 0))
        g("glow_playfield", m_playfield, keep_uv=True).plane((0.62, 1.18), (0, 0, 0.125))
        for sx in (-1, 1):                                                                   # rama cromata (doar marginile)
            g("pinball_rails", m_chrome).box((0.03, 1.25, 0.02), (sx * 0.325, 0, 0.13))
            g("pinball_rails", m_chrome).box((0.68, 0.03, 0.02), (0, sx * 0.61, 0.13))
        for sx in (-1, 1):
            g("pinball_rails", m_chrome).cyl(0.018, 0.02, (sx * 0.345, -0.52, 0.03), rot=(0, R90, 0), verts=10)
        g("pinball_rails", m_chrome).segment((0.26, -0.62, -0.03), (0.26, -0.72, -0.03), 0.008, verts=6)    # arcul (plunger)
    cab.box((0.68, 0.22, 0.72), (0, -0.16, 1.62))
    g("glow_backglass", m_backglass, keep_uv=True).plane((0.60, 0.50), (0, -0.272, 1.64), rot=(R90, 0, 0))
    g("pinball_rails", m_chrome).box((0.32, 0.012, 0.26), (0, -1.43, 0.60))                                 # usita de monede
    for sx in (-0.06, 0.06):
        g("glow_coin", m_red_lamp).box((0.035, 0.01, 0.05), (sx, -1.44, 0.64))
    # becurile din jurul geamului de sus: doua seturi care clipesc pe rand
    pts = [(-0.31 + 0.62 * i / 11, 1.93) for i in range(12)] + [(0.31, 1.93 - 0.58 * i / 6) for i in range(1, 6)] + \
          [(-0.31, 1.93 - 0.58 * i / 6) for i in range(1, 6)]
    for i, (x, z) in enumerate(pts):
        col = i % 4
        g("pin_%d" % col, m_xmas[col]).sphere(0.016, (x, -0.275, z))
print("PINBALL_GL glm::vec3(%.2ff, %.2ff, %.2ff)" % (1.0, 1.6, -6.85))

# =====================================================================
# 9. EXPORT
# =====================================================================
SET_A, SET_B = ("pin_0", "pin_1"), ("pin_2", "pin_3")
export_obj([G[k].join() for k in G if not k.startswith("glow_") and k not in SET_A + SET_B], os.path.join(OUT, "mainroom.obj"))
export_obj([G[k].join() for k in G if k.startswith("glow_")], os.path.join(OUT, "mainroom_glow.obj"))
export_obj([G[k].join() for k in SET_A], os.path.join(OUT, "pinball_a.obj"))
export_obj([G[k].join() for k in SET_B], os.path.join(OUT, "pinball_b.obj"))
print("DONE")
