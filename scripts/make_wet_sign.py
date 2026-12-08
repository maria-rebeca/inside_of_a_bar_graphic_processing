# =====================================================================
#  make_wet_sign.py - Semnul galben "Wet floor", cazut pe jos
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_wet_sign.py
#
#  Doi pasi:
#   A. DESENUL de pe semn: construim din cod o mica "scena 2D" (text + un
#      omulet din linii care vomita), o fotografiem de sus cu o camera
#      ortografica si salvam poza ca textura: wet_sign_art.png (512x1024).
#   B. SEMNUL 3D: un "A" de plastic deschis, in picioare, cu desenul
#      pe ambele fete.
#
#  Rezultat: proiect/objects/wet_sign/wet_sign.obj (+ .mtl + texturi)
#  Coordonate: originea = centrul semnului, pe podea; Z = sus.
# =====================================================================
import bpy, math, os, sys
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "wet_sign")
os.makedirs(OUT, exist_ok=True)
ART = os.path.join(OUT, "wet_sign_art.png")

# =====================================================================
# A. Desenul: panoul are latimea 1 si inaltimea 2 (x: -0.5..0.5, y: -1..1)
# =====================================================================
YELLOW = (1.0, 0.78, 0.0, 1)
BLACK = (0.02, 0.02, 0.02, 1)

def flat(obj, color):
    obj.color = color

def text(body, y, size, color=BLACK):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = body
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.size = size
    o = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = (0, y, 0.01)
    flat(o, color)
    return o

def line(a, b, w=0.035, color=BLACK):
    """Linie groasa = cilindru culcat in planul desenului."""
    a, b = Vector((a[0], a[1], 0.01)), Vector((b[0], b[1], 0.01))
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=w / 2, depth=d.length,
                                        location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    flat(o, color)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=w / 2, location=b)   # capete rotunde
    flat(bpy.context.active_object, color)

def polyline(pts, w=0.035):
    for p, q in zip(pts, pts[1:]):
        line(p, q, w)

def disc(c, r, sx=1, sy=1, color=BLACK, z=0.01):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=0.01,
                                        location=(c[0], c[1], z))
    o = bpy.context.active_object
    o.scale = (sx, sy, 1)
    flat(o, color)

# fundalul galben
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
bg = bpy.context.active_object
bg.scale = (1.2, 2.2, 1)
flat(bg, YELLOW)

# chenar negru
polyline([(-0.45, -0.95), (0.45, -0.95), (0.45, 0.95), (-0.45, 0.95), (-0.45, -0.95)], 0.025)

# textul
text("CAUTION", 0.78, 0.20)
line((-0.36, 0.64), (0.36, 0.64), 0.02)
text("WET FLOOR", -0.66, 0.14)
text("(IT'S NOT WATER)", -0.82, 0.075)

# --- omuletul aplecat, care vomita (doar linii) ---
floor_y = -0.48
polyline([(-0.42, floor_y), (0.42, floor_y)], 0.02)                   # podeaua
hip, shoulder = (0.14, -0.06), (-0.12, 0.17)
disc((-0.20, 0.12), 0.075)                                            # capul
disc((-0.20, 0.12), 0.048, color=YELLOW, z=0.03)                      # (cerc gol)
line(hip, shoulder, 0.04)                                             # spatele, aplecat
polyline([hip, (0.06, -0.27), (0.08, floor_y)], 0.035)                 # piciorul 1
polyline([hip, (0.22, -0.27), (0.26, floor_y)], 0.035)                 # piciorul 2
polyline([shoulder, (-0.06, -0.06), (0.04, -0.20)], 0.03)              # mana pe genunchi
# jetul: 3 linii curbe din gura spre balta
mouth = (-0.26, 0.07)
for k, dx in enumerate((-0.05, 0.0, 0.05)):
    pts = []
    for i in range(9):
        t = i / 8
        x = mouth[0] - 0.07 * math.sin(t * math.pi * 0.9) + dx * t
        y = mouth[1] + (floor_y + 0.03 - mouth[1]) * t * t
        pts.append((x, y))
    polyline(pts, 0.018)
disc((-0.28, floor_y + 0.012), 0.12, sy=0.18)                         # balta
for p in ((-0.41, -0.40), (-0.14, -0.42), (-0.36, -0.30)):
    disc(p, 0.014)                                                    # stropi

# camera de sus, ortografica, fix peste panou
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.0
cam.location = (0, 0, 5)
sc = bpy.context.scene
sc.camera = cam
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "FLAT"
sc.display.shading.color_type = "OBJECT"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 512, 1024
sc.render.filepath = ART
bpy.ops.render.render(write_still=True)

# murdarim putin desenul (zgarieturi, pete) - semnul e vechi
art = bpy.data.images.load(ART)
px = np.array(art.pixels[:]).reshape(1024, 512, 4)[..., :3]
grime = np.kron(noise(256, base=6), np.ones((4, 2)))                  # 1024 x 512
scratches = (rng.random((1024, 512)) > 0.997).astype(float)
px = px * (0.78 + 0.22 * grime)[..., None]
px = px * (1 - 0.5 * scratches[..., None])
art_img = save_png(px, ART)

# =====================================================================
# B. Semnul 3D, intr-o scena curata
# =====================================================================
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

plastic = np.zeros((256, 256, 3))
plastic[...] = mix((0.75, 0.55, 0.0), (0.95, 0.74, 0.02), noise(base=6))
plastic_img = save_png(dirt(plastic, 0.35), os.path.join(OUT, "wet_sign_plastic.png"))
m_plastic = material("wet_sign_plastic", plastic_img)
m_art = material("wet_sign_art", art_img)

# Semn in forma de "A", deschis, in picioare: doua panouri unite sus (balama),
# fiecare inclinat cu ANGLE fata de verticala. Desenul e pe ambele fete exterioare.
from mathutils import Matrix
W, H, T = 0.46, 0.92, 0.022            # latime, inaltime panou, grosime
ANGLE = math.radians(12)
HINGE = Vector((0, 0, H * math.cos(ANGLE)))   # balamaua de sus (panourile ating podeaua)

body = Group("wet_sign_body", m_plastic)
face = Group("wet_sign_face", m_art, keep_uv=True)

for side in (-1, 1):                   # -1 = panoul din fata (spre -Y), +1 = cel din spate
    tilt = Matrix.Rotation(side * ANGLE, 4, "X")
    center = HINGE + (tilt @ Vector((0, 0, -H / 2, 0))).to_3d()
    normal = (tilt @ Vector((0, side, 0, 0))).to_3d()
    body.box((W, T, H), center, rot=tilt.to_euler())                 # panoul de plastic
    # desenul: plan intors spre exterior; pe panoul din spate il rotim si cu 180
    # de grade in jurul verticalei, ca textul sa nu apara in oglinda
    turn = Matrix.Rotation(math.pi, 4, "Z") if side == 1 else Matrix.Identity(4)
    rot = tilt @ turn @ Matrix.Rotation(R90, 4, "X")
    face.plane((W - 0.04, H - 0.08), center + normal * (T / 2 + 0.002), rot=rot.to_euler())
    bottom = HINGE + (tilt @ Vector((0, 0, -H, 0))).to_3d()
    for sx in (-1, 1):
        body.box((0.05, 0.05, 0.015), (sx * (W / 2 - 0.04), bottom.y, 0.0075))  # picioruse

body.box((W + 0.02, 0.06, 0.03), HINGE + Vector((0, 0, 0.005)))        # balamaua
body.box((0.14, 0.03, 0.025), HINGE + Vector((0, 0, 0.075)))           # manerul
body.box((0.03, 0.03, 0.07), HINGE + Vector((-0.055, 0, 0.04)))
body.box((0.03, 0.03, 0.07), HINGE + Vector((0.055, 0, 0.04)))

objs = [body.join(), face.join()]
export_obj(objs, os.path.join(OUT, "wet_sign.obj"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "wet_sign.blend"))
print("DONE")
