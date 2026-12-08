# =====================================================================
#  make_bathrooms.py - Cele doua bai ale barului (QUEENS si DUDES)
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_bathrooms.py
#
#  Ce face:
#   A. DESENE 2D (postere, semnele de pe usi, oglinzi, coperti de reviste),
#      'fotografiate' de sus si salvate ca texturi (clasa Card din pg_tools).
#   B. OBIECTELE 3D, construite direct la locul lor din bar (coordonate Blender):
#      wc-uri, pisoare, chiuvete, perii de wc, hartie igienica, cos de gunoi
#      plin, reviste, desen pe pereti (text 3D), pete pe jos si pe pereti.
#   C. Export, in proiect/objects/wc/:
#      wc.obj            - tot ce e static (se deseneaza cu matricea scenei)
#      wc_glow_women.obj - tubul de neon din baia femeilor (emisiv)
#      wc_glow_men.obj   - tubul din baia barbatilor (emisiv, palpaie din cod)
#      wc_door_women.obj, wc_door_men.obj - usile, cu originea in BALAMA,
#                          ca sa le putem roti din cod (se deschid cand te apropii)
#
#  Unde sunt baile (din bar.blend): perete cu usile la y = 13, peretele din
#  spate la y = 16, perete despartitor la x = 13.
#     QUEENS (femei):  x 10 .. 13, usa centrata la x = 11.5
#     DUDES (barbati): x 13 .. 16, usa centrata la x = 14.5
# =====================================================================
import bpy, math, os, sys, random
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

random.seed(3)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "wc")
os.makedirs(OUT, exist_ok=True)
P = lambda name: os.path.join(OUT, name + ".png")

# fetele interioare ale peretilor (peretii au 15 cm grosime, cel din spate 30 cm)
Y_DOOR, Y_BACK = 13.075, 15.85
ROOMS = {"women": (10.075, 12.925, 11.5), "men": (13.075, 15.925, 14.5)}

F_IMPACT, F_MARKER = font("impact.ttf"), font("segoepr.ttf")
F_COMIC, F_BOLD, F_SERIF = font("comicbd.ttf"), font("arialbd.ttf"), font("georgiab.ttf")
F_INK = font("Inkfree.ttf")

WHITE, BLACK = (0.92, 0.90, 0.84), (0.03, 0.03, 0.03)
PAPER = (0.86, 0.83, 0.74)

# =====================================================================
# A. DESENELE 2D
# =====================================================================
def man_figure(c, cx, cy, s, col):
    """Omulet cu burta de bere si halba in mana."""
    c.disc((cx, cy + 0.30 * s), 0.075 * s, col)                       # cap
    c.disc((cx, cy + 0.02 * s), 0.17 * s, col, sx=1.0, sy=1.15)       # burta
    c.line((cx - 0.07 * s, cy - 0.12 * s), (cx - 0.09 * s, cy - 0.42 * s), 0.07 * s, col)
    c.line((cx + 0.07 * s, cy - 0.12 * s), (cx + 0.09 * s, cy - 0.42 * s), 0.07 * s, col)
    c.line((cx - 0.14 * s, cy + 0.12 * s), (cx - 0.22 * s, cy - 0.10 * s), 0.055 * s, col)
    c.line((cx + 0.14 * s, cy + 0.12 * s), (cx + 0.26 * s, cy + 0.10 * s), 0.055 * s, col)
    c.rect((cx + 0.30 * s, cy + 0.16 * s), (0.09 * s, 0.13 * s), col)  # halba
    c.polyline([(cx + 0.345 * s, cy + 0.20 * s), (cx + 0.38 * s, cy + 0.17 * s),
                (cx + 0.345 * s, cy + 0.12 * s)], 0.02 * s, col)

def woman_figure(c, cx, cy, s, col):
    """Omuleta cu coroana si pahar de vin."""
    c.disc((cx, cy + 0.30 * s), 0.075 * s, col)
    c.poly([(cx - 0.05 * s, cy + 0.38 * s), (cx - 0.07 * s, cy + 0.47 * s), (cx - 0.03 * s, cy + 0.42 * s),
            (cx, cy + 0.49 * s), (cx + 0.03 * s, cy + 0.42 * s), (cx + 0.07 * s, cy + 0.47 * s),
            (cx + 0.05 * s, cy + 0.38 * s)], col)                     # coroana
    c.poly([(cx - 0.06 * s, cy + 0.20 * s), (cx + 0.06 * s, cy + 0.20 * s),
            (cx + 0.18 * s, cy - 0.20 * s), (cx - 0.18 * s, cy - 0.20 * s)], col)  # rochia
    c.line((cx - 0.06 * s, cy - 0.20 * s), (cx - 0.06 * s, cy - 0.42 * s), 0.06 * s, col)
    c.line((cx + 0.06 * s, cy - 0.20 * s), (cx + 0.06 * s, cy - 0.42 * s), 0.06 * s, col)
    c.line((cx - 0.07 * s, cy + 0.17 * s), (cx - 0.20 * s, cy - 0.05 * s), 0.05 * s, col)
    c.line((cx + 0.07 * s, cy + 0.17 * s), (cx + 0.22 * s, cy + 0.20 * s), 0.05 * s, col)
    c.poly([(cx + 0.20 * s, cy + 0.36 * s), (cx + 0.32 * s, cy + 0.36 * s),
            (cx + 0.26 * s, cy + 0.26 * s)], col)                     # cupa de vin
    c.line((cx + 0.26 * s, cy + 0.26 * s), (cx + 0.26 * s, cy + 0.17 * s), 0.018 * s, col)
    c.line((cx + 0.22 * s, cy + 0.17 * s), (cx + 0.30 * s, cy + 0.17 * s), 0.018 * s, col)

# --- semnele de pe usi
c = Card(1.4, (0.10, 0.10, 0.11))
c.rect((0, 0), (0.92, 1.32), (0.80, 0.70, 0.45))
c.rect((0, 0), (0.86, 1.26), (0.10, 0.10, 0.11))
c.text("QUEENS", (0, 0.50), 0.24, (0.85, 0.20, 0.35), F_IMPACT)
woman_figure(c, -0.02, 0.0, 0.85, (0.85, 0.78, 0.65))
c.text("THE LINE STARTS HERE.", (0, -0.46), 0.065, (0.85, 0.78, 0.65), F_BOLD)
c.text("AND ENDS NEVER.", (0, -0.55), 0.065, (0.85, 0.78, 0.65), F_BOLD)
m_door_sign_w = c.render(P("sign_queens"), 512, grime=0.3)

c = Card(1.4, (0.10, 0.10, 0.11))
c.rect((0, 0), (0.92, 1.32), (0.80, 0.70, 0.45))
c.rect((0, 0), (0.86, 1.26), (0.10, 0.10, 0.11))
c.text("DUDES", (0, 0.50), 0.26, (0.25, 0.55, 0.85), F_IMPACT)
man_figure(c, -0.06, 0.0, 0.85, (0.85, 0.78, 0.65))
c.text("AIM.", (0, -0.45), 0.09, (0.85, 0.78, 0.65), F_BOLD)
c.text("IT'S NOT A SUGGESTION.", (0, -0.55), 0.06, (0.85, 0.78, 0.65), F_BOLD)
m_door_sign_m = c.render(P("sign_dudes"), 512, grime=0.3)

# --- efecte de imagine (aplicate dupa "fotografiere")
def photocopy(px):
    """Fotocopie: alb-negru, contrast mare, puncte de toner."""
    g = px.mean(axis=2, keepdims=True)
    g = np.clip((g - 0.45) * 2.2 + 0.5, 0, 1)
    g = g - 0.55 * (rng.random(g.shape) > 0.985)
    return np.clip(np.repeat(g, 3, axis=2), 0, 1) * np.array((0.96, 0.95, 0.91))

def halftone(px, cell=5, amount=0.35):
    """Puncte de tipar (ca la afisele vechi tiparite ieftin)."""
    h, w = px.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx % cell) - cell / 2) ** 2 + ((yy % cell) - cell / 2) ** 2) / (cell / 2)
    lum = px.mean(axis=2)
    dots = (d < (1 - lum) * 1.25).astype(float)
    return px * (1 - amount * dots[..., None])

def faded(px, amount=0.3):
    """Culori decolorate (poster stat ani de zile pe perete)."""
    g = px.mean(axis=2, keepdims=True)
    return px * (1 - amount) + (g * 0.8 + 0.15) * amount

def glow_text(c, body, pos, size, color, fnt, spread=0.006, rot=0.0, align="CENTER"):
    """Text 'de neon': copii decalate, intunecate, in jurul textului = halou."""
    dim = tuple(v * 0.35 for v in color)
    for k in range(12):
        a = 2 * math.pi * k / 12
        c.text(body, (pos[0] + math.cos(a) * spread, pos[1] + math.sin(a) * spread), size, dim, fnt,
               rot=rot, align=align)
    c.text(body, pos, size, tuple(min(1, v * 1.15 + 0.15) for v in color), fnt, rot=rot, align=align)

F_COURIER, F_SCRIPT, F_CONSOLAS = font("courbd.ttf"), font("segoescb.ttf"), font("consolab.ttf")
F_GEORGIA_I = font("georgiai.ttf")
CREAM, DARK_RED, BROWN = (0.93, 0.87, 0.72), (0.55, 0.08, 0.07), (0.25, 0.14, 0.08)

# 1. Reclama retro la bere, anii '50: raze de soare, insigna rotunda, panglica
c = Card(1.42, CREAM)
for k in range(28):                                                  # razele
    a0, a1 = 2 * math.pi * k / 28, 2 * math.pi * (k + 0.5) / 28
    c.poly([(0, 0.12), (math.cos(a0) * 1.5, 0.12 + math.sin(a0) * 1.5),
            (math.cos(a1) * 1.5, 0.12 + math.sin(a1) * 1.5)], (0.93, 0.62, 0.22))
c.text("THE OFFICIAL DRINK OF", (0, 0.60), 0.055, BROWN, F_BOLD)
c.text("BAD DECISIONS", (0, 0.50), 0.10, DARK_RED, F_IMPACT)
c.disc((0, 0.12), 0.27, (0.95, 0.90, 0.78)); c.disc((0, 0.12), 0.25, DARK_RED)
c.disc((0, 0.12), 0.235, (0.95, 0.90, 0.78)); c.disc((0, 0.12), 0.22, DARK_RED)
c.text("BEER", (0, 0.13), 0.17, (0.98, 0.93, 0.80), F_SERIF)
c.text("* EST. 1862 *", (0, 0.0), 0.04, (0.98, 0.85, 0.55), F_BOLD)
c.poly([(-0.42, -0.17), (-0.32, -0.22), (-0.42, -0.27), (-0.48, -0.22)], (0.35, 0.05, 0.04))  # coada panglicii
c.poly([(0.42, -0.17), (0.32, -0.22), (0.42, -0.27), (0.48, -0.22)], (0.35, 0.05, 0.04))
c.rect((0, -0.20), (0.72, 0.10), DARK_RED)
c.text("ice cold & questionable", (0, -0.20), 0.05, CREAM, F_GEORGIA_I)
c.rect((0, -0.50), (1.0, 0.42), (0.95, 0.90, 0.78))
c.text("because no great story", (0, -0.41), 0.065, BROWN, F_SERIF)
c.text("ever started with a salad.", (0, -0.51), 0.065, BROWN, F_SERIF)
c.text("drink responsibly. or at least creatively.", (0, -0.64), 0.032, BROWN, F_GEORGIA_I)
m_poster_beer = c.render(P("poster_beer"), 512, grime=0.35, post=lambda p: faded(halftone(p, 4, 0.2), 0.25))

# 2. Afis de concert punk, fotocopiat: litere decupate din reviste ("ransom note")
c = Card(1.42, (0.95, 0.95, 0.95))
fonts = [F_IMPACT, F_SERIF, F_COMIC, F_COURIER, F_BOLD]
def ransom(word, y, size):
    n = len(word)
    for i, ch in enumerate(word):
        x = (i - (n - 1) / 2) * size * 0.78
        dark = random.random() < 0.5
        rot = random.uniform(-0.25, 0.25)
        c.rect((x, y), (size * 0.72, size * random.uniform(0.95, 1.2)), BLACK if dark else (0.75, 0.75, 0.75), rot=rot)
        c.text(ch, (x, y), size * random.uniform(0.75, 0.95), WHITE if dark else BLACK, random.choice(fonts), rot=rot)
ransom("DRUNK", 0.47, 0.17)
ransom("SANTAS", 0.26, 0.15)
GRAY, DY = (0.55, 0.55, 0.55), -0.13                                 # DY = cat coboram desenul
c.disc((0, -0.02 + DY), 0.20, BLACK); c.disc((0, -0.02 + DY), 0.185, WHITE)   # craniu cu caciula de Mos
c.rect((0, -0.21 + DY), (0.20, 0.12), BLACK); c.rect((0, -0.21 + DY), (0.17, 0.10), WHITE)
for x in (-0.06, -0.02, 0.02, 0.06):
    c.line((x, -0.27 + DY), (x, -0.16 + DY), 0.008, BLACK)           # dintii
c.disc((-0.075, -0.01 + DY), 0.055, BLACK); c.disc((0.075, -0.01 + DY), 0.055, BLACK)
c.poly([(-0.02, -0.10 + DY), (0.02, -0.10 + DY), (0, -0.06 + DY)], BLACK)   # nasul
c.poly([(-0.24, 0.10 + DY), (0.24, 0.10 + DY), (0.30, 0.28 + DY), (0.05, 0.25 + DY)], BLACK)  # caciula
c.rect((0, 0.09 + DY), (0.52, 0.07), GRAY, rot=-0.05)
c.disc((0.33, 0.27 + DY), 0.045, GRAY)
c.text("LIVE!", (-0.33, -0.50), 0.12, BLACK, F_IMPACT, rot=0.12)
c.text("EVERY TUESDAY", (0.20, -0.50), 0.055, BLACK, F_COURIER)
c.text("NO COVER - NO TALENT - NO REFUNDS", (0, -0.59), 0.04, BLACK, F_COURIER)
c.text("back room. bring earplugs.", (0, -0.66), 0.045, BLACK, F_MARKER, rot=-0.04)
m_poster_band = c.render(P("poster_band"), 512, grime=0.25, post=photocopy)

# 3. Fluturas "LOST", batut la masina de scris, cu bilete de rupt
c = Card(1.41, (0.97, 0.96, 0.92))
c.text("LOST", (0, 0.57), 0.17, BLACK, F_COURIER)
for (x0, y0, x1, y1) in [(-0.22, 0.43, 0.22, 0.43), (-0.22, 0.13, 0.22, 0.13),
                         (-0.22, 0.13, -0.22, 0.43), (0.22, 0.13, 0.22, 0.43)]:
    c.line((x0, y0), (x1, y1), 0.008, BLACK)                         # rama "fotografiei"
c.disc((0, 0.30), 0.07, BLACK); c.disc((0, 0.30), 0.06, (0.97, 0.96, 0.92))
c.disc((-0.022, 0.315), 0.008, BLACK); c.disc((0.022, 0.315), 0.008, BLACK)
c.polyline([(-0.03, 0.27), (0, 0.28), (0.03, 0.27)], 0.006, BLACK)  # gura trista
c.line((0.0, 0.24), (0.0, 0.16), 0.01, BLACK)
c.text("MY DIGNITY", (0, 0.04), 0.085, BLACK, F_COURIER)
for i, t in enumerate(["last seen: this bathroom,", "friday, around 2 AM.", "answers to: 'one more round'",
                       "REWARD: 1 free shot"]):
    c.text(t, (0, -0.06 - i * 0.07), 0.048, BLACK, F_COURIER)
for i in range(8):
    x = -0.4375 + i * 0.125
    c.line((x - 0.0625, -0.36), (x - 0.0625, -0.71), 0.004, BLACK)
    c.text("555-0199 dignity", (x, -0.535), 0.03, BLACK, F_COURIER, rot=math.radians(90))
c.line((-0.5, -0.36), (0.5, -0.36), 0.004, BLACK)
m_poster_lost = c.render(P("poster_lost"), 512, grime=0.25,
                         post=lambda p: photocopy(p) * 0.4 + p * 0.6)

# 4. "Regulile" baii fetelor, ca o firma de neon pe perete inchis
c = Card(1.40, (0.05, 0.03, 0.07))
for k in range(9):                                                   # caramizi abia vizibile
    for j in range(5):
        c.rect(((j - 2) * 0.22 + (k % 2) * 0.11, 0.62 - k * 0.155), (0.2, 0.13), (0.08, 0.05, 0.09))
glow_text(c, "Girls' Room", (0, 0.50), 0.12, (1.0, 0.25, 0.65), F_SCRIPT)
glow_text(c, "RULES", (0, 0.35), 0.11, (1.0, 0.25, 0.65), F_IMPACT)
for i, rule in enumerate(["1. compliment strangers", "2. share your lipstick", "3. hold the door",
                          "4. never ask about", "    the stain"]):
    glow_text(c, rule, (-0.40, 0.17 - i * 0.12), 0.06, (0.35, 0.85, 1.0), F_INK, spread=0.004, align="LEFT")
glow_text(c, "<3", (0.30, -0.47), 0.12, (1.0, 0.25, 0.65), F_BOLD, rot=0.2)
m_poster_rules = c.render(P("poster_rules"), 512, grime=0.15, scratches=False)

# 5. Afis de film SF ieftin, anii '50: "ATTACK OF THE 50 FT HANGOVER"
c = Card(1.43, (0.05, 0.15, 0.18))
c.rect((0, 0.35), (1.3, 0.8), (0.85, 0.45, 0.15))                    # cer apus
c.rect((0, 0.05), (1.3, 0.3), (0.65, 0.25, 0.15))
GLASS = (0.10, 0.22, 0.22)
c.poly([(-0.42, 0.46), (0.42, 0.46), (0.02, 0.02), (-0.02, 0.02)], GLASS)   # paharul de martini, urias
c.poly([(-0.35, 0.40), (0.35, 0.40), (0.0, 0.06)], (0.55, 0.75, 0.25))      # bautura verde, suspecta
c.disc((-0.10, 0.31), 0.03, (0.95, 0.95, 0.8)); c.disc((0.10, 0.31), 0.03, (0.95, 0.95, 0.8))  # ochii monstrului
c.disc((-0.095, 0.30), 0.014, BLACK); c.disc((0.105, 0.30), 0.014, BLACK)
c.rect((0.0, -0.17), (0.03, 0.38), GLASS); c.rect((0, -0.36), (0.30, 0.03), GLASS)
c.line((0.15, 0.30), (0.34, 0.56), 0.012, (0.6, 0.6, 0.5)); c.disc((0.17, 0.32), 0.04, (0.30, 0.55, 0.15))  # maslina
for i in range(14):                                                  # orasul mic, la picioare
    h = random.uniform(0.06, 0.2)
    c.rect((-0.65 + i * 0.1, -0.35 + h / 2), (0.085, h), (0.03, 0.08, 0.09))
    for _ in range(3):
        c.rect((-0.65 + i * 0.1 + random.uniform(-0.025, 0.025), -0.35 + random.uniform(0.02, h - 0.02)),
               (0.012, 0.012), (0.95, 0.85, 0.4))
c.text("ATTACK OF THE", (0, 0.64), 0.07, (0.98, 0.95, 0.85), F_IMPACT)
c.text("50 FT", (-0.15, -0.46), 0.17, (0.98, 0.85, 0.15), F_IMPACT, rot=0.08)
c.text("HANGOVER", (0.05, -0.58), 0.15, (0.85, 0.12, 0.10), F_IMPACT, rot=0.08)
c.text("IT CAME FROM THE BOTTOM OF THE BOTTLE!", (0, 0.545), 0.036, (0.98, 0.95, 0.85), F_BOLD)
c.text("starring YOU  -  tomorrow morning  -  rated ARGH", (0, -0.68), 0.026, (0.8, 0.8, 0.75), F_BOLD)
m_poster_movie = c.render(P("poster_movie"), 512, grime=0.3, post=lambda p: faded(halftone(p, 4, 0.3), 0.2))

# 6. Afis de box, litere de lemn pe benzi colorate
c = Card(1.5, CREAM)
bands = [(0.62, 0.10, BLACK, "FRIDAY", CREAM, F_IMPACT, 0.09),
         (0.47, 0.16, DARK_RED, "FIGHT NIGHT", CREAM, F_IMPACT, 0.13),
         (0.22, 0.30, CREAM, "SANTA", BLACK, F_IMPACT, 0.27),
         (0.03, 0.08, CREAM, "- vs -", DARK_RED, F_SERIF, 0.07),
         (-0.17, 0.30, CREAM, "RUDOLPH", DARK_RED, F_IMPACT, 0.22),
         (-0.40, 0.10, BLACK, "12 ROUNDS  -  NO REINDEER GAMES", CREAM, F_BOLD, 0.045),
         (-0.55, 0.12, CREAM, "back room - 10 PM - bets at the bar", BLACK, F_SERIF, 0.045)]
for y, hgt, bg, txt, fg, fnt, size in bands:
    c.rect((0, y), (1.0, hgt), bg)
    c.text(txt, (0, y), size, fg, fnt)
for x in (-0.40, 0.40):
    c.text("*", (x, 0.03), 0.08, BLACK, F_BOLD)
c.rect((0, -0.69), (1.0, 0.04), DARK_RED)
m_poster_fight = c.render(P("poster_fight"), 512, grime=0.35, post=lambda p: faded(halftone(p, 5, 0.15), 0.3))

# 7. Anunt oficial, plastifiat: nu mancati pastilele din pisoar
c = Card(0.72, (0.96, 0.96, 0.94))
c.rect((0, 0.27), (1.0, 0.18), (0.75, 0.06, 0.05))
c.text("NOTICE", (0, 0.27), 0.12, WHITE, F_BOLD)
c.poly([(-0.40, -0.12), (-0.24, -0.12), (-0.32, 0.03)], BLACK)       # triunghi de avertizare
c.poly([(-0.385, -0.11), (-0.255, -0.11), (-0.32, 0.005)], (0.98, 0.80, 0.10))
c.text("!", (-0.32, -0.065), 0.08, BLACK, F_BOLD)
c.text("Please do NOT eat", (0.10, 0.08), 0.065, BLACK, F_BOLD)
c.text("the urinal cakes.", (0.10, 0.0), 0.065, BLACK, F_BOLD)
c.text("They are not mints.", (0.10, -0.10), 0.05, BLACK, F_SERIF)
c.text("We checked.", (0.10, -0.17), 0.05, BLACK, F_SERIF)
c.text("- The Management", (0.22, -0.29), 0.04, (0.3, 0.3, 0.3), F_GEORGIA_I)
m_sign_cakes = c.render(P("sign_cakes"), 512, grime=0.2)

# 8. "Out of order" scris de mana pe o foaie de caiet
c = Card(0.75, (0.96, 0.96, 0.93))
for k in range(12):
    c.line((-0.6, 0.34 - k * 0.062), (0.6, 0.34 - k * 0.062), 0.004, (0.55, 0.70, 0.88))
c.line((-0.36, -0.5), (-0.36, 0.5), 0.005, (0.90, 0.40, 0.40))
for k in range(3):
    c.disc((-0.44, 0.22 - k * 0.22), 0.025, (0.80, 0.80, 0.78))      # gaurile de inele
c.text("OUT OF ORDER", (0.08, 0.15), 0.12, BLACK, F_MARKER, rot=0.04)
c.text("(since 2009)", (0.10, -0.03), 0.07, BLACK, F_INK, rot=0.03)
c.text("use your jeans", (0.12, -0.20), 0.06, (0.05, 0.12, 0.45), F_INK, rot=-0.03)
m_sign_ooo = c.render(P("sign_out_of_order"), 256, grime=0.2)

# 9. Fata automatului de prezervative (vintage): "PARTY HATS 50c"
c = Card(1.5, (0.80, 0.78, 0.72))
c.rect((0, 0.52), (1.0, 0.30), (0.12, 0.30, 0.55))
c.text("PARTY", (0, 0.58), 0.14, WHITE, F_IMPACT)
c.text("HATS", (0, 0.45), 0.12, (0.98, 0.85, 0.20), F_IMPACT)
c.text("(not for your head)", (0, 0.31), 0.045, BLACK, F_GEORGIA_I)
for i, (lbl, col) in enumerate([("CLASSIC", (0.7, 0.1, 0.1)), ("GLOW!", (0.2, 0.6, 0.2)),
                                ("XXL (lol)", (0.4, 0.2, 0.6))]):
    y = 0.12 - i * 0.22
    c.rect((0, y), (0.85, 0.17), (0.25, 0.25, 0.27))
    c.rect((-0.18, y), (0.45, 0.12), col)
    c.text(lbl, (-0.18, y), 0.05, WHITE, F_BOLD)
    c.text("50c", (0.28, y), 0.07, (0.98, 0.85, 0.20), F_IMPACT)
c.rect((0, -0.60), (0.35, 0.10), (0.15, 0.15, 0.15)); c.rect((0, -0.60), (0.08, 0.02), BLACK)
m_condom = c.render(P("condom_machine"), 256, grime=0.4)

# 10. Benzi de "label maker" (litere albe in relief pe banda neagra) lipite pe faianta
c = Card(0.45, (0.42, 0.44, 0.42))
for k in range(5):                                                   # rosturile faiantei
    c.line((-0.6, -0.2 + k * 0.1), (0.6, -0.2 + k * 0.1), 0.004, (0.30, 0.31, 0.29))
    c.line((-0.5 + k * 0.25, -0.3), (-0.5 + k * 0.25, 0.3), 0.004, (0.30, 0.31, 0.29))
for y, txt, rot in [(0.09, "WE AIM TO PLEASE.", 0.03), (-0.08, "YOU AIM TOO, PLEASE.", -0.025)]:
    c.rect((0, y), (0.86, 0.11), (0.05, 0.05, 0.06), rot=rot)
    c.text(txt, (0, y), 0.07, (0.93, 0.93, 0.90), F_CONSOLAS, rot=rot)
m_sign_aim = c.render(P("sign_aim"), 512, grime=0.15, scratches=False)

# --- oglinzi sparte, cu mesaje
def mirror_card(path, lines, color, fnt, heart=False):
    c = Card(1.3, (0.20, 0.23, 0.26))
    for _ in range(3):                                               # reflexe vagi
        x = random.uniform(-0.3, 0.3)
        c.rect((x, 0), (0.05, 1.6), (0.26, 0.29, 0.32), rot=0.5)
    hit = (0.22, 0.35)                                               # punctul de impact
    for i in range(11):
        a = random.uniform(0, 2 * math.pi)
        pts = [hit]
        p = Vector(hit)
        for k in range(4):
            a += random.uniform(-0.4, 0.4)
            p = p + Vector((math.cos(a), math.sin(a))) * random.uniform(0.08, 0.2)
            pts.append(tuple(p))
        c.polyline(pts, 0.006, (0.75, 0.78, 0.80))
    for r in (0.05, 0.11):
        n = 14
        c.polyline([(hit[0] + math.cos(2 * math.pi * i / n) * r * random.uniform(0.8, 1.2),
                     hit[1] + math.sin(2 * math.pi * i / n) * r * random.uniform(0.8, 1.2))
                    for i in range(n + 1)], 0.005, (0.7, 0.72, 0.75))
    if heart:
        c.disc((-0.09, -0.02), 0.09, color); c.disc((0.09, -0.02), 0.09, color)
        c.poly([(-0.175, -0.05), (0.175, -0.05), (0, -0.27)], color)
        c.disc((-0.09, -0.02), 0.07, (0.20, 0.23, 0.26)); c.disc((0.09, -0.02), 0.07, (0.20, 0.23, 0.26))
        c.poly([(-0.15, -0.05), (0.15, -0.05), (0, -0.23)], (0.20, 0.23, 0.26))
    for i, (txt, size) in enumerate(lines):
        c.text(txt, (0, -0.34 - i * 0.15), size, color, fnt, rot=0.05)
    return c.render(P(path), 512, grime=0.25, scratches=True)

m_mirror_w = mirror_card("mirror_women", [("U LOOK GREAT", 0.15), ("(it's the beer)", 0.10)],
                         (0.95, 0.10, 0.20), F_COMIC, heart=True)
m_mirror_m = mirror_card("mirror_men", [("objects in mirror are less", 0.075),
                                        ("attractive than they appear", 0.075)],
                         (0.01, 0.01, 0.01), F_COMIC)

# --- coperti de reviste
def magazine(path, bg, title, sub, accent):
    c = Card(1.33, bg)
    c.text(title, (0, 0.52), 0.16, accent, F_IMPACT)
    c.disc((0.05, 0.0), 0.28, (bg[0] * 0.6 + 0.2, bg[1] * 0.6 + 0.2, bg[2] * 0.6 + 0.2))
    c.disc((0.05, 0.20), 0.10, (0.9, 0.75, 0.6))
    c.text(sub, (0, -0.48), 0.07, WHITE, F_BOLD)
    return c.render(P(path), 256, grime=0.35)

m_mag1 = magazine("mag_fishing", (0.15, 0.35, 0.45), "FISHING", "IS IT A FISH? (p.12)", (0.95, 0.85, 0.2))
m_mag2 = magazine("mag_gossip", (0.85, 0.2, 0.5), "GOSSIP!", "WHO WORE IT DRUNKER", WHITE)
m_mag3 = magazine("mag_bar", (0.12, 0.12, 0.12), "BAR WEEKLY", "TOP 10 STAINS OF 2009", (0.9, 0.3, 0.2))

# =====================================================================
# B. OBIECTELE 3D
# =====================================================================
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# materiale (cate o textura mica, generata cu zgomot)
m_porcelain = solid("porcelain", OUT, (0.62, 0.60, 0.52), (0.85, 0.84, 0.78), base=5, grime=0.45, size=256)
m_steel = solid("steel", OUT, (0.25, 0.25, 0.26), (0.50, 0.50, 0.52), base=12, grime=0.4)
m_black = solid("black_plastic", OUT, (0.02, 0.02, 0.02), (0.08, 0.08, 0.08))
m_paper = solid("paper", OUT, (0.70, 0.68, 0.60), (0.85, 0.83, 0.76), base=10, grime=0.25)
m_door = solid("door_paint", OUT, (0.10, 0.20, 0.18), (0.20, 0.30, 0.26), base=8, grime=0.55, size=256)
m_wood = solid("wood_handle", OUT, (0.35, 0.22, 0.10), (0.50, 0.33, 0.16), base=16)
m_rubber = solid("rubber_red", OUT, (0.35, 0.03, 0.03), (0.55, 0.06, 0.05))
m_water = solid("dirty_water", OUT, (0.28, 0.26, 0.15), (0.40, 0.36, 0.20))
m_grime = solid("grime", OUT, (0.20, 0.17, 0.12), (0.30, 0.26, 0.19), base=10)
m_pee = solid("puddle_yellow", OUT, (0.45, 0.38, 0.10), (0.60, 0.52, 0.18), base=10)
m_cake = solid("urinal_cake", OUT, (0.15, 0.35, 0.70), (0.30, 0.55, 0.85))
m_bristle = solid("bristles", OUT, (0.30, 0.25, 0.15), (0.55, 0.50, 0.40), base=20)
m_bag = solid("trash_bag", OUT, (0.02, 0.02, 0.02), (0.10, 0.10, 0.11))
m_dryer = solid("dryer_plastic", OUT, (0.55, 0.55, 0.50), (0.70, 0.70, 0.65), grime=0.4)
m_marker_k = solid("marker_black", OUT, (0.02, 0.02, 0.02))
m_marker_r = solid("marker_red", OUT, (0.55, 0.03, 0.05))
m_marker_b = solid("marker_blue", OUT, (0.05, 0.12, 0.45))
m_tube = solid("neon_tube", OUT, (0.80, 0.95, 0.85))
# wc-urile si pisoarele: portelan CURAT (cineva chiar le spala... uneori)
m_clean = solid("porcelain_clean", OUT, (0.84, 0.84, 0.80), (0.95, 0.95, 0.92), base=5, grime=0.08, size=256)
m_clean_water = solid("clean_water", OUT, (0.52, 0.64, 0.68), (0.66, 0.76, 0.80), base=8)
m_tape = solid("tape", OUT, (0.72, 0.68, 0.52), (0.82, 0.78, 0.62), base=12, grime=0.2)
m_pin = solid("pin_red", OUT, (0.60, 0.05, 0.05), (0.80, 0.10, 0.08))
m_freshener = solid("freshener_pink", OUT, (0.75, 0.35, 0.55), (0.90, 0.50, 0.70), grime=0.2)
m_urinal_in = solid("urinal_inside", OUT, (0.60, 0.64, 0.64), (0.72, 0.76, 0.76), base=6, grime=0.15)

G = {}
def g(name, mat, keep_uv=False):
    """Grupul cu acest nume (il creeaza daca nu exista)."""
    if name not in G:
        G[name] = Group(name, mat, keep_uv)
    return G[name]

# ---------------------------------------------------------- piese refolosite
def toilet(seat_up=False):
    """WC in cadrul curent: lipit de perete (y=0), cu fata spre -Y.
    Se apeleaza intr-un frame(..., scale=1.15), deci iese cu 15% mai mare."""
    por = g("porcelain_clean", m_clean)
    por.cone(0.15, 0.11, 0.26, (0, -0.33, 0.13), scale=(1, 1.25, 1))          # piciorul
    por.cone(0.13, 0.20, 0.15, (0, -0.38, 0.325), scale=(1, 1.3, 1))          # vasul
    por.torus(0.18, 0.035, (0, -0.38, 0.40), scale=(1, 1.3, 1))               # buza
    g("clean_water", m_clean_water).scaled_cyl(0.155, 0.004, (0, -0.38, 0.403), (1, 1.3, 1))
    por.box((0.44, 0.19, 0.38), (0, -0.10, 0.62))                             # rezervorul
    por.box((0.47, 0.22, 0.04), (0, -0.10, 0.83), rot=(0, 0, 0.06 if seat_up else 0))
    por.box((0.40, 0.04, 0.04), (0, -0.02, 0.43))                             # legatura vas-rezervor
    st = g("steel", m_steel)
    st.box((0.06, 0.02, 0.015), (-0.17, -0.205, 0.76))                        # manerul de tras apa
    st.cyl(0.012, 0.03, (-0.09, -0.24, 0.43), rot=(R90, 0, 0))                # balamalele colacului
    st.cyl(0.012, 0.03, (0.09, -0.24, 0.43), rot=(R90, 0, 0))
    st.segment((0.15, 0, 0.12), (0.15, -0.06, 0.12), 0.008)                   # teava de apa + robinet
    st.segment((0.15, -0.06, 0.12), (0.15, -0.06, 0.45), 0.008)
    seat = g("black_plastic", m_black)
    if seat_up:                                                              # colacul ridicat :)
        seat.torus(0.18, 0.022, (0, -0.215, 0.66), rot=(R90 - 0.15, 0, 0), scale=(1, 1.3, 0.5))
        seat.scaled_cyl(0.20, 0.02, (0, -0.235, 0.66), (1, 1.3, 1), rot=(R90 - 0.15, 0, 0))
    else:
        seat.torus(0.18, 0.022, (0, -0.39, 0.445), scale=(1, 1.3, 0.5))
        seat.scaled_cyl(0.20, 0.02, (0, -0.235, 0.66), (1, 1.3, 1), rot=(R90 - 0.15, 0, 0))  # capacul

def brush():
    """Peria de wc in suportul ei (cadrul = locul de pe podea)."""
    g("black_plastic", m_black).cyl(0.055, 0.16, (0, 0, 0.08))
    g("steel", m_steel).segment((0, 0, 0.1), (0.04, 0.02, 0.45), 0.009)
    g("black_plastic", m_black).sphere(0.018, (0.04, 0.02, 0.46))
    g("bristles", m_bristle).sphere(0.05, (0, 0, 0.17), scale=(1, 1, 0.6))

def tp_holder(trail=False):
    """Suport de hartie pe perete (cadrul = punctul de pe perete, la podea)."""
    g("steel", m_steel).box((0.16, 0.06, 0.02), (0, -0.03, 0.75))
    g("steel", m_steel).segment((-0.07, -0.06, 0.74), (0.07, -0.06, 0.74), 0.006)
    if trail:                                                                # rola desfasurata pe jos
        p = g("paper", m_paper)
        p.cyl(0.035, 0.11, (0, -0.06, 0.74), rot=(0, R90, 0))
        pts = [(0, -0.10, 0.70), (0.02, -0.12, 0.35), (0.03, -0.14, 0.004), (0.15, -0.35, 0.004),
               (0.05, -0.60, 0.004), (0.22, -0.85, 0.004)]
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b)
            d = b - a
            ang = math.atan2(d.y, d.x)
            if abs(d.z) > 0.05:
                p.box((0.10, 0.002, d.length), (a + b) / 2, rot=(0.05, 0, 0))
            else:
                p.box((d.length, 0.10, 0.002), (a + b) / 2, rot=(0, 0, ang))
    else:
        g("paper", m_paper).cyl(0.055, 0.11, (0, -0.06, 0.74), rot=(0, R90, 0))

def poster(mat_name, mat, w, h, z, tilt=0.0, x=0.0, deco="tape"):
    """Poster lipit pe perete (cadrul = peretele).
    deco: 'tape' = bucati de banda adeziva la colturi, 'pins' = pioneze, None = nimic."""
    g(mat_name, mat, keep_uv=True).plane((w, h), (x, -0.004, z), rot=(R90, tilt, 0))
    for i, (sx, sz) in enumerate([(-1, 1), (1, 1), (1, -1), (-1, -1)]):
        lx, lz = sx * (w / 2 - 0.015), sz * (h / 2 - 0.015)
        # coltul posterului, rotit cu 'tilt' in planul peretelui
        cx_ = x + lx * math.cos(tilt) + lz * math.sin(tilt)
        cz_ = z - lx * math.sin(tilt) + lz * math.cos(tilt)
        if deco == "tape":
            if i == 2 and random.random() < 0.6:                              # una s-a dezlipit
                continue
            g("tape", m_tape).plane((0.09, 0.035), (cx_, -0.0055, cz_),
                                    rot=(R90, tilt + sx * sz * 0.785 + random.uniform(-0.2, 0.2), 0))
        elif deco == "pins":
            g("pin_red", m_pin).sphere(0.009, (cx_, -0.010, cz_))

def graffiti(text, size, x, z, color_mat, tilt=0.0, fnt=None):
    g(color_mat.name, color_mat).text3d(text, size, (x, -0.003, z), rot=(R90, tilt, 0),
                                        font=fnt or F_MARKER)

def wall_grime(x, z, r, stretch=(1, 1)):
    g("grime", m_grime).blob((x, -0.002, z), r, rot=(R90, 0, 0), stretch=stretch)

def floor_stain(mat_name, mat, x, y, r, stretch=(1, 1), z=0.003):
    g(mat_name, mat).blob((x, y, z), r, rot=(0, 0, random.uniform(0, 3)), stretch=stretch)

def mags(stack, x, y, z=0.0, ang=0.0):
    """Teanc de reviste (cadrul = podeaua sau capacul rezervorului)."""
    covers = [("mag_fishing", m_mag1), ("mag_gossip", m_mag2), ("mag_bar", m_mag3)]
    for i in range(stack):
        a = ang + random.uniform(-0.4, 0.4)
        zz = z + 0.004 + i * 0.008
        g("paper", m_paper).box((0.21, 0.28, 0.007), (x, y, zz), rot=(0, 0, a))
        name, mat = covers[(i + stack) % 3]
        g(name, mat, keep_uv=True).plane((0.205, 0.275), (x, y, zz + 0.0036), rot=(0, 0, a))

def ceiling_light(room):
    x0, x1, cx = ROOMS[room]
    cy = (Y_DOOR + Y_BACK) / 2
    g("steel", m_steel).box((1.25, 0.16, 0.06), (cx, cy, 3.56))
    g("glow_" + room, m_tube).cyl(0.018, 1.15, (cx, cy, 3.51), rot=(0, R90, 0), verts=12)

def trash_bin(x, y):
    g("steel", m_steel).cone(0.15, 0.17, 0.45, (x, y, 0.225), verts=20)
    g("trash_bag", m_bag).torus(0.17, 0.02, (x, y, 0.45))
    for i in range(14):                                                      # hartii mototolite
        a = random.uniform(0, 2 * math.pi)                                   # (jumatate ratate, pe jos)
        rr = random.uniform(0, 0.12) if i < 6 else random.uniform(0.2, 0.55)
        zz = random.uniform(0.47, 0.55) if i < 6 else 0.035
        g("paper", m_paper).sphere(random.uniform(0.03, 0.045), (x + math.cos(a) * rr, y + math.sin(a) * rr, zz),
                                   scale=(1, random.uniform(0.7, 1.2), 0.8))
    for i in range(3):                                                       # prosoape de hartie, plate
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(0.25, 0.5)
        g("paper", m_paper).box((0.12, 0.09, 0.003), (x + math.cos(a) * rr, y + math.sin(a) * rr, 0.004),
                                rot=(random.uniform(-0.1, 0.1), 0, random.uniform(0, 3)))

def towel_dispenser(x, z):
    """Dispenser de prosoape de hartie, cu un prosop atarnand (cadrul = peretele)."""
    g("dryer_plastic", m_dryer).box((0.30, 0.12, 0.38), (x, -0.06, z))
    g("black_plastic", m_black).box((0.22, 0.02, 0.06), (x, -0.12, z + 0.08))   # fereastra
    g("paper", m_paper).box((0.20, 0.004, 0.16), (x + 0.01, -0.10, z - 0.26), rot=(0.25, 0.06, 0))

def freshener(x, y, z):
    """Spray de camera, pus pe rezervor (ca sa para ca s-a facut ceva)."""
    g("freshener_pink", m_freshener).cyl(0.03, 0.17, (x, y, z + 0.085))
    g("black_plastic", m_black).cyl(0.026, 0.03, (x, y, z + 0.185))
    g("steel", m_steel).cyl(0.031, 0.008, (x, y, z + 0.004))

def condom_machine(x, z):
    """Automat vintage pe perete: cutie metalica + fata desenata (cadrul = peretele)."""
    g("steel", m_steel).box((0.32, 0.13, 0.48), (x, -0.065, z))
    g("condom_machine", m_condom, keep_uv=True).plane((0.28, 0.42), (x, -0.1305, z), rot=(R90, 0, 0))
    for k in range(3):                                                          # manetele
        g("black_plastic", m_black).cyl(0.012, 0.03, (x + 0.11, -0.145, z + 0.04 - k * 0.092), rot=(R90, 0, 0))

# =====================================================================
# QUEENS - baia femeilor (x 10.075 .. 12.925)
# =====================================================================
x0, x1, cx = ROOMS["women"]
with frame((cx, Y_BACK, 0)):                       # peretele din spate
    with frame((0, 0, 0), 0, 1.15):                # wc-ul, cu 15% mai mare
        toilet(seat_up=False)
        with frame((0, -0.10, 0.85)):
            mags(2, 0.05, 0, 0.0, 0.3)              # reviste pe rezervor
            freshener(-0.15, 0.0, 0.0)              # spray "Lavanda de Alpi"
    poster("poster_rules", m_poster_rules, 0.62, 0.87, 1.72, tilt=-0.04, x=-0.85, deco="pins")
    graffiti("Brenda wuz here", 0.10, 0.62, 1.25, m_paper, tilt=0.1)
    graffiti("call 555-0199\nfor a good time", 0.08, 0.70, 1.62, m_marker_k, tilt=-0.06)
    wall_grime(0.0, 0.25, 0.20, (2.0, 0.6))
with frame((cx - 0.50, Y_BACK - 0.25, 0)):
    brush()
with frame((cx + 0.52, Y_BACK, 0)):                # hartia, in dreapta wc-ului, desfasurata pe jos
    tp_holder(trail=True)
with frame((x0, 15.35, 0), 90):                    # peretele din stanga (x local -> spre usa e negativ)
    poster("poster_movie", m_poster_movie, 0.64, 0.92, 1.62, tilt=0.02, x=-0.55)
    poster("poster_beer", m_poster_beer, 0.58, 0.82, 1.58, tilt=-0.035, x=-1.55)
    graffiti("K + R\n4EVER <3", 0.11, -2.05, 1.30, m_marker_r, tilt=0.08)
    graffiti("hangover = 0/10\nwould not recommend", 0.065, -0.55, 1.02, m_marker_k, tilt=-0.04, fnt=F_INK)
    wall_grime(0.0, 0.15, 0.25, (2.5, 0.5))
with frame((x1, 14.55, 0), -90):                   # peretele din dreapta: chiuveta + oglinda
    por = g("porcelain", m_porcelain)
    por.box((0.50, 0.40, 0.14), (0, -0.20, 0.80))
    g("dirty_water", m_water).box((0.40, 0.28, 0.005), (0, -0.21, 0.873))
    por.cone(0.09, 0.06, 0.73, (0, -0.15, 0.365))
    st = g("steel", m_steel)
    st.segment((0, -0.03, 0.87), (0, -0.03, 1.0), 0.015)
    st.segment((0, -0.03, 1.0), (0, -0.14, 1.0), 0.013)
    st.box((0.08, 0.05, 0.12), (0.30, -0.03, 1.15))                         # sapunul (gol, bineinteles)
    g("mirror_women", m_mirror_w, keep_uv=True).plane((0.55, 0.715), (0, -0.006, 1.60), rot=(R90, 0, 0))
    st.box((0.59, 0.01, 0.755), (0, -0.002, 1.60))                          # rama
    towel_dispenser(-0.62, 1.30)
    graffiti("you're pretty!", 0.08, 0.62, 1.50, m_marker_b, tilt=0.1, fnt=F_INK)
    graffiti("(he's not)", 0.06, 0.66, 1.36, m_marker_k, tilt=-0.05, fnt=F_INK)
with frame((0, 0, 0)):
    trash_bin(x1 - 0.30, Y_DOOR + 0.35)
    floor_stain("grime", m_grime, cx + 0.3, 14.3, 0.30, (1.5, 1.0))
    floor_stain("dirty_water", m_water, cx - 0.1, 14.7, 0.22, (1.6, 1.0))
    floor_stain("grime", m_grime, x0 + 0.4, 14.0, 0.18)
    with frame((x0 + 0.55, 14.55, 0)):
        mags(1, 0, 0, 0.0, 1.0)                     # revista uitata pe jos
ceiling_light("women")
with frame((cx, Y_DOOR, 0), 180):                  # peretele cu usa (pe interior)
    graffiti("NO BOYS\n(except Kevin)", 0.085, 0.95, 1.55, m_marker_k, tilt=0.05)

# =====================================================================
# DUDES - baia barbatilor (x 13.075 .. 15.925)
# =====================================================================
x0, x1, cx = ROOMS["men"]
with frame((cx - 0.15, Y_BACK, 0)):                # WC-ul, pe peretele din spate
    with frame((0, 0, 0), 0, 1.15):
        toilet(seat_up=True)
        with frame((0, -0.10, 0.85)):
            mags(1, 0.0, 0.0, 0.0, -0.2)
    poster("poster_band", m_poster_band, 0.62, 0.88, 1.72, tilt=0.05, x=-0.88)
    graffiti("I came, I saw,\nI forgot to flush", 0.085, 0.62, 1.45, m_paper, tilt=-0.08)
    wall_grime(0.0, 0.3, 0.25, (2.0, 0.7))
with frame((cx + 0.40, Y_BACK - 0.20, 0)):
    brush()
with frame((cx - 0.68, Y_BACK - 0.15, 0)):         # desfundatorul, sprijinit de perete
    g("rubber_red", m_rubber).cone(0.075, 0.035, 0.07, (0, 0, 0.035))
    g("wood_handle", m_wood).segment((0, 0, 0.07), (0.02, 0.10, 0.62), 0.011)
for i, uy in enumerate((14.15, 14.95)):            # doua pisoare pe peretele din dreapta
    with frame((x1, uy, 0), -90):
        por = g("porcelain_clean", m_clean)
        por.sphere(1.0, (0, -0.06, 0.78), scale=(0.21, 0.19, 0.33))
        g("urinal_inside", m_urinal_in).blob((0, -0.250, 0.70), 0.085, rot=(R90, 0, 0), stretch=(1.0, 1.5), wobble=0.05)
        g("steel", m_steel).scaled_cyl(0.012, 0.004, (0, -0.255, 0.60), (1, 1, 1), rot=(R90, 0, 0))   # scurgerea
        g("urinal_cake", m_cake).scaled_cyl(0.03, 0.02, (0.03, -0.258, 0.62), (1, 1, 1), rot=(R90, 0, 0))
        g("steel", m_steel).segment((0, -0.02, 1.10), (0, -0.02, 1.35), 0.012)
        g("steel", m_steel).box((0.05, 0.05, 0.05), (0, -0.03, 1.36))
        if i == 0:                                   # despartitorul dintre pisoare
            g("steel", m_steel).box((0.03, 0.40, 0.80), (-0.40, -0.20, 0.95))
    floor_stain("puddle_yellow", m_pee, x1 - 0.38, uy + random.uniform(-0.05, 0.05), 0.20, (1.0, 1.4))
with frame((x1, 14.55, 0), -90):
    poster("sign_aim", m_sign_aim, 0.80, 0.36, 1.95, tilt=0.0, deco=None)
    poster("sign_cakes", m_sign_cakes, 0.42, 0.30, 1.56, tilt=-0.05, x=0.0)
    wall_grime(-0.4, 0.4, 0.22, (1.0, 1.8))
    wall_grime(0.4, 0.4, 0.22, (1.0, 1.8))
with frame((x0, 14.45, 0), 90):                    # peretele din stanga: uscator + oglinda
    g("dryer_plastic", m_dryer).box((0.26, 0.16, 0.30), (-0.45, -0.08, 1.20))
    g("steel", m_steel).segment((-0.45, -0.12, 1.05), (-0.45, -0.17, 0.99), 0.03)
    g("sign_out_of_order", m_sign_ooo, keep_uv=True).plane((0.24, 0.18), (-0.45, -0.162, 1.25),
                                                           rot=(R90, 0.12, 0))
    g("tape", m_tape).plane((0.08, 0.03), (-0.45, -0.165, 1.34), rot=(R90, 0.1, 0))
    g("mirror_men", m_mirror_m, keep_uv=True).plane((0.50, 0.65), (0.40, -0.006, 1.62), rot=(R90, 0, 0))
    g("steel", m_steel).box((0.54, 0.01, 0.69), (0.40, -0.002, 1.62))
    graffiti("SANTA WAS HERE", 0.10, 0.35, 1.18, m_marker_r, tilt=-0.05, fnt=F_IMPACT)
    poster("poster_lost", m_poster_lost, 0.50, 0.70, 1.58, tilt=-0.03, x=1.06, deco="pins")
with frame((0, 0, 0)):
    trash_bin(x0 + 0.30, Y_BACK - 0.35)
    floor_stain("grime", m_grime, cx, 14.2, 0.35, (1.4, 1.0))
    floor_stain("dirty_water", m_water, cx - 0.5, 14.6, 0.25, (1.3, 1.0))
    with frame((cx + 0.15, 15.0, 0)):
        g("paper", m_paper).cyl(0.055, 0.11, (0, 0, 0.055), rot=(0, R90, 0.7))   # rola cazuta
ceiling_light("men")
with frame((cx, Y_DOOR, 0), 180):                  # peretele cu usa (pe interior)
    poster("poster_fight", m_poster_fight, 0.56, 0.84, 1.62, tilt=0.03, x=0.88)
    condom_machine(-0.90, 1.30)
    graffiti("Toilet paper: 0\nMe: 1", 0.085, -0.95, 1.95, m_marker_b, tilt=0.06, fnt=F_INK)
    graffiti("RUDOLPH\nIN 3", 0.07, 0.70, 0.98, m_marker_r, tilt=-0.1)

# =====================================================================
# Usile: construite cu BALAMAUA in origine, foaia de usa spre +X
# =====================================================================
def door(name, sign_mat_name, sign_mat):
    W, H, T = 0.88, 2.15, 0.04
    d = Group(name + "_leaf", m_door)
    d.box((W, T, H), (W / 2 + 0.01, 0, H / 2 + 0.01))
    st = Group(name + "_steel", m_steel)
    for side in (-1, 1):
        st.segment((W - 0.08, side * 0.02, 1.0), (W - 0.08, side * 0.06, 1.0), 0.01)
        st.segment((W - 0.08, side * 0.06, 1.0), (W - 0.20, side * 0.06, 1.0), 0.012)
    st.box((W - 0.04, 0.004, 0.25), (W / 2 + 0.01, -0.022, 0.14))        # placa de jos, lovita
    sign = Group(name + "_sign", sign_mat, keep_uv=True)
    sign.plane((0.30, 0.42), (W / 2 + 0.01, -0.0215, 1.55), rot=(R90, 0, 0))
    grime = Group(name + "_grime", m_grime)
    grime.blob((W - 0.10, -0.0212, 1.05), 0.08, rot=(R90, 0, 0), stretch=(1, 1.6))
    grime.blob((W / 2, 0.0212, 0.35), 0.15, rot=(-R90, 0, 0), stretch=(2.0, 0.8))
    objs = [d.join(), st.join(), sign.join(), grime.join()]
    export_obj(objs, os.path.join(OUT, name + ".obj"))
    for o in objs:
        bpy.data.objects.remove(o)

# =====================================================================
# C. Export
# =====================================================================
static, glow = [], {}
for name, grp in G.items():
    o = grp.join()
    if name.startswith("glow_"):
        glow[name] = o
    else:
        static.append(o)
export_obj(static, os.path.join(OUT, "wc.obj"))
export_obj([glow["glow_women"]], os.path.join(OUT, "wc_glow_women.obj"))
export_obj([glow["glow_men"]], os.path.join(OUT, "wc_glow_men.obj"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "wc.blend"))

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
door("wc_door_women", "sign_queens", m_door_sign_w)
door("wc_door_men", "sign_dudes", m_door_sign_m)
print("DONE")
