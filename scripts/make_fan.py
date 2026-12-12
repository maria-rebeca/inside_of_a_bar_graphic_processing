# =====================================================================
#  make_fan.py - Ventilatorul de tavan cu lustra, din sala principala
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_fan.py
#
#  Un ventilator vechi de bar: alama patata, palete de lemn prafuite,
#  o paleta reparata cu banda adeziva, una lasata in jos, o caciula de Mos
#  ramasa agatata pe o paleta (se invarte cu ea), 3 abajururi din sticla -
#  unul cu becul ars - si un lantisor de care atarna o halba mica de plastic.
#
#  Coordonate locale (Blender): originea = punctul de prindere din TAVAN,
#  totul atarna in jos (z negativ).
#
#  Export in proiect/objects/fan/:
#    fan_body.obj  - partea fixa (prindere, tija, motor, lustra, lantisoare)
#    fan_rotor.obj - elicea; ORIGINEA ESTE PE AXA DE ROTATIE, in centrul butucului,
#                    ca sa o putem roti din cod cu glm::rotate in jurul lui Y
#    fan_glow.obj  - cele 2 abajururi aprinse (se deseneaza "emisiv")
# =====================================================================
import bpy, math, os, sys, random
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

random.seed(5)
reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "fan")
os.makedirs(OUT, exist_ok=True)

ROTOR_Z = -0.60          # inaltimea butucului fata de tavan (o folosim si in main.cpp!)
N_BLADES = 5

# ------------------------------------------------------------- materiale
m_brass = solid("fan_brass", OUT, (0.30, 0.21, 0.08), (0.55, 0.42, 0.18), base=8, grime=0.5)
m_motor = solid("fan_motor", OUT, (0.08, 0.06, 0.04), (0.20, 0.14, 0.09), base=6, grime=0.4)
m_wood = solid("fan_wood", OUT, (0.20, 0.11, 0.05), (0.36, 0.21, 0.10), base=14, grime=0.55, size=256)
m_tape = solid("fan_tape", OUT, (0.33, 0.34, 0.35), (0.52, 0.53, 0.55), base=16, grime=0.2)
m_felt = solid("fan_felt", OUT, (0.42, 0.03, 0.03), (0.62, 0.06, 0.05), base=10, grime=0.3)
m_fur = solid("fan_fur", OUT, (0.70, 0.68, 0.62), (0.90, 0.88, 0.82), base=20, grime=0.35)
m_lit = solid("fan_glass_lit", OUT, (0.95, 0.72, 0.42), (1.00, 0.85, 0.60), base=5)
m_dead = solid("fan_glass_dead", OUT, (0.22, 0.18, 0.13), (0.34, 0.27, 0.19), base=5, grime=0.5)
m_beer = solid("fan_mug_beer", OUT, (0.70, 0.45, 0.08), (0.85, 0.60, 0.15))
m_foam = solid("fan_mug_foam", OUT, (0.85, 0.83, 0.75), (0.95, 0.93, 0.88))
m_dust = solid("fan_dust", OUT, (0.40, 0.38, 0.34), (0.55, 0.52, 0.47), base=20)

# =====================================================================
# 1. PARTEA FIXA
# =====================================================================
brass, motor = Group("fan_brass", m_brass), Group("fan_motor", m_motor)
dead, lit = Group("fan_glass_dead", m_dead), Group("fan_glass_lit", m_lit)
beer, foam = Group("fan_mug_beer", m_beer), Group("fan_mug_foam", m_foam)
dust = Group("fan_dust", m_dust)

brass.cone(0.05, 0.09, 0.08, (0, 0, -0.04))                         # capacul de pe tavan
brass.segment((0, 0, -0.08), (0.006, 0, -0.47), 0.013)              # tija (usor stramba :)
motor.sphere(0.155, (0, 0, -0.52), scale=(1, 1, 0.55))              # carcasa motorului
brass.torus(0.155, 0.012, (0, 0, -0.52))                            # inelul de alama
for k in range(12):                                                 # fantele de aerisire
    a = 2 * math.pi * k / 12
    brass.box((0.02, 0.004, 0.035), (math.cos(a) * 0.15, math.sin(a) * 0.15, -0.485), rot=(0, 0, a + R90))
motor.cyl(0.10, 0.08, (0, 0, -0.67))                                # cutia cu intrerupatorul
brass.torus(0.10, 0.008, (0, 0, -0.71))

# lustra: 3 brate cu abajururi-lalea; unul are becul ars (sticla inchisa, prafuita)
for k in range(3):
    a = 2 * math.pi * k / 3 + 0.3
    ca, sa = math.cos(a), math.sin(a)
    brass.segment((ca * 0.06, sa * 0.06, -0.70), (ca * 0.16, sa * 0.16, -0.74), 0.01)
    brass.segment((ca * 0.16, sa * 0.16, -0.74), (ca * 0.19, sa * 0.19, -0.76), 0.01)
    brass.cyl(0.03, 0.025, (ca * 0.19, sa * 0.19, -0.77))           # dulia
    shade = dead if k == 2 else lit
    shade.cone(0.075, 0.03, 0.12, (ca * 0.19, sa * 0.19, -0.84), verts=20)
    shade.torus(0.075, 0.006, (ca * 0.19, sa * 0.19, -0.90))         # buza abajurului
dust.blob((0.19 * math.cos(4.49), 0.19 * math.sin(4.49), -0.781), 0.025, wobble=0.3)  # o musca moarta :)

# lantisoarele (bile mici insirate)
def chain(x, y, z0, z1):
    n = int((z0 - z1) / 0.014)
    for i in range(n):
        brass.sphere(0.0045, (x, y, z0 - i * 0.014))

chain(0.05, 0.0, -0.71, -1.00)
chain(-0.04, 0.03, -0.71, -0.92)
brass.sphere(0.012, (-0.04, 0.03, -0.93))                           # bila de la capat
# halba mica de plastic, ca "maner" de lantisor
beer.cyl(0.018, 0.045, (0.05, 0, -1.03), verts=12)
foam.sphere(0.02, (0.05, 0, -1.007), scale=(1, 1, 0.45))
beer.torus(0.012, 0.004, (0.07, 0, -1.03), rot=(R90, 0, 0))

body = [g.join() for g in (brass, motor, dead, beer, foam, dust)]
glow = [lit.join()]
export_obj(body, os.path.join(OUT, "fan_body.obj"))
export_obj(glow, os.path.join(OUT, "fan_glow.obj"))
for o in body + glow:
    bpy.data.objects.remove(o)

# =====================================================================
# 2. ELICEA (rotorul) - construita in jurul originii (0,0,0) = centrul butucului
# =====================================================================
r_brass, r_motor = Group("fan_brass", m_brass), Group("fan_motor", m_motor)
wood, tape = Group("fan_wood", m_wood), Group("fan_tape", m_tape)
felt, fur = Group("fan_felt", m_felt), Group("fan_fur", m_fur)
r_dust = Group("fan_dust", m_dust)

r_motor.cyl(0.11, 0.04, (0, 0, 0))                                  # butucul
r_brass.torus(0.11, 0.008, (0, 0, -0.02))
PITCH = math.radians(12)                                            # inclinarea paletelor

for i in range(N_BLADES):
    with frame((0, 0, 0), 360 * i / N_BLADES):                      # fiecare paleta: aceeasi piesa, rotita
        droop = math.radians(5) if i == 1 else 0.0                  # paleta 1 e lasata in jos
        r_brass.segment((0.08, 0, -0.005), (0.20, 0, -0.025), 0.011)       # bratul de alama
        r_brass.box((0.15, 0.05, 0.01), (0.25, 0, -0.03))
        for s in (-1, 1):                                                  # suruburile
            r_brass.cyl(0.007, 0.006, (0.28, s * 0.015, -0.022))
        L = 0.52                                                           # paleta de lemn
        cx = 0.21 + L / 2
        wood.box((L, 0.13, 0.008), (cx, 0, -0.035 - math.sin(droop) * L / 2), rot=(PITCH, droop, 0))
        wood.cyl(0.065, 0.008, (0.21 + L, 0, -0.035 - math.sin(droop) * L), rot=(PITCH, droop, 0))  # varf rotunjit
        # praf adunat pe paleta (fasie mai deschisa, deasupra)
        r_dust.box((L * 0.8, 0.10, 0.002), (cx + 0.03, 0.005, -0.030 - math.sin(droop) * L / 2),
                   rot=(PITCH, droop, 0))
        if i == 3:                                                         # paleta reparata cu banda
            for dx in (-0.06, 0.0):
                tape.box((0.045, 0.14, 0.014), (cx + 0.12 + dx, 0, -0.035), rot=(PITCH, 0, 0.08 + dx))
        if i == 0:                                                         # caciula de Mos, uitata acolo
            hx, hz = 0.62, -0.030
            th = -0.55                                                     # cat de tare e indoita caciula
            d = Vector((math.sin(th), 0, math.cos(th)))                    # axa conului, dupa rotire
            base = Vector((hx, 0, hz + 0.008))
            felt.cone(0.055, 0.008, 0.15, base + d * 0.075, rot=(0, th, 0))
            fur.torus(0.055, 0.016, base)
            fur.sphere(0.022, base + d * 0.155)                            # motul, fix in varf

rotor = [g.join() for g in (r_brass, r_motor, wood, tape, felt, fur, r_dust)]
export_obj(rotor, os.path.join(OUT, "fan_rotor.obj"))

# pentru verificare in Blender: tot ventilatorul intr-un .blend
for f in ("fan_body.obj", "fan_glow.obj"):
    bpy.ops.wm.obj_import(filepath=os.path.join(OUT, f), forward_axis="NEGATIVE_Z", up_axis="Y")
for o in rotor:
    o.location.z = ROTOR_Z
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "fan.blend"))
print("DONE")
