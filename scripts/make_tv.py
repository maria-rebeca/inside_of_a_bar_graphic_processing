# =====================================================================
#  make_tv.py - Televizor pe suport de perete, inclinat in jos
# ---------------------------------------------------------------------
#  Rulare:
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_tv.py
#
#  Imaginea de pe ecran: pune poza ta (cadrul din film) in folderul
#      assets\tv\   (.png sau .jpg; se ia cea mai recenta)
#  si ruleaza scriptul din nou. Daca nu exista, pune "purici" (fara semnal).
#  Ideal poza sa fie 16:9 (ex. 1920x1080) - o redimensionam la 1024x512.
#
#  Rezultat, in proiect/objects/tv/:
#    tv.obj        = carcasa neagra + suportul metalic   (iluminat normal)
#    tv_screen.obj = ecranul + LED-ul rosu de infrarosu  (emisiv: lumineaza singur)
#
#  Coordonate locale (Blender): peretele e planul y = 0, camera e spre -Y,
#  originea = centrul placii de prindere, pe perete.
# =====================================================================
import bpy, math, os, sys, glob
sys.path.append(os.path.dirname(__file__))
from pg_tools import *

reset_scene()
OUT = os.path.join(ROOT, "proiect", "objects", "tv")
os.makedirs(OUT, exist_ok=True)

USE_PHOTO = True                 # True = poza din assets\tv\ pe ecran; False = "purici"
TILT = math.radians(12)          # cat de mult e aplecat televizorul in jos
PIVOT = (0, -0.23, 0)            # unde se termina bratele = axa de inclinare

# ------------------------------------------------------------- texturi
plastic_img = save_png(mix((0.010, 0.010, 0.012), (0.045, 0.045, 0.05), noise(base=6) ** 2),
                       os.path.join(OUT, "tv_plastic.png"))
metal_img = save_png(dirt(mix((0.12, 0.12, 0.13), (0.30, 0.30, 0.32), noise(base=8)), 0.4),
                     os.path.join(OUT, "tv_metal.png"))
led = np.zeros((16, 16, 3)); led[...] = (1.0, 0.02, 0.02)
led_img = save_png(led, os.path.join(OUT, "tv_led.png"))

# ecranul: poza utilizatorului sau "purici"
user = sorted([f for f in glob.glob(os.path.join(ROOT, "assets", "tv", "*"))
              if f.lower().endswith((".png", ".jpg", ".jpeg"))], key=os.path.getmtime, reverse=True)   # cea mai noua poza din folder
screen_path = os.path.join(OUT, "tv_screen.png")
if USE_PHOTO and user:
    img = bpy.data.images.load(user[0])
    w, h = img.size
    print("SOURCE SIZE", (w, h))
    # Ecranul e 16:9, textura e 1024x512 (intinsa pe ecran). Ca poza sa nu fie
    # deformata, o micsoram pastrand proportiile si punem benzi negre pe laterale
    # (ca la un film vechi 4:3 pe un televizor lat).
    new_w = min(1024, int(round(512 * (w / h) * 1024 / (512 * 16 / 9))))
    img.scale(new_w, 512)
    src = np.array(img.pixels[:]).reshape(512, new_w, 4)[..., :3]
    canvas = np.zeros((512, 1024, 3))
    x0 = (1024 - new_w) // 2
    canvas[:, x0:x0 + new_w] = src
    screen_img = save_png(canvas, screen_path)
    print("SCREEN from", user[0])
else:
    static = rng.random((512, 1024)) * 0.55 + 0.1
    static *= (0.85 + 0.15 * (np.arange(512) % 3 == 0))[:, None]      # linii orizontale
    screen_img = save_png(np.repeat(static[..., None], 3, axis=2) * (0.9, 0.95, 1.0), screen_path)
    print("SCREEN placeholder (purici)")

m_plastic = material("tv_plastic", plastic_img)
m_metal = material("tv_metal", metal_img)
m_screen = material("tv_screen", screen_img)
m_led = material("tv_led", led_img)

# ------------------------------------------------------------- suportul fix (pe perete)
mount = Group("tv_mount", m_metal)
mount.box((0.36, 0.015, 0.26), (0, -0.0075, 0))                       # placa pe perete
for sx in (-1, 1):
    for sz in (-1, 1):
        mount.cyl(0.012, 0.01, (sx * 0.14, -0.018, sz * 0.10), rot=(R90, 0, 0), verts=12)  # suruburi
    mount.box((0.03, 0.21, 0.045), (sx * 0.08, -0.12, 0))               # brate
    mount.cyl(0.026, 0.05, (sx * 0.08, -0.12, 0), verts=16)             # articulatie la mijloc
mount.cyl(0.022, 0.26, PIVOT, rot=(0, R90, 0), verts=16)                # axul de inclinare

# ------------------------------------------------------------- partile inclinate
# construite in jurul PIVOTULUI (0,0,0), apoi rotite cu TILT si mutate la PIVOT
CZ = -0.06                                                               # centrul TV-ului, sub ax
bracket = Group("tv_bracket", m_metal)
bracket.box((0.42, 0.02, 0.32), (0, -0.02, CZ))                          # placa VESA
for sx in (-1, 1):
    bracket.box((0.03, 0.03, 0.08), (sx * 0.08, -0.005, 0))              # urechile de prindere

body = Group("tv_body", m_plastic)
body.box((0.72, 0.05, 0.44), (0, -0.055, CZ))                            # spatele bombat
body.box((1.25, 0.035, 0.725), (0, -0.0975, CZ))                         # panoul + rama
body.box((0.05, 0.012, 0.018), (0.535, -0.118, CZ - 0.345))               # fereastra senzorului IR

glow_screen = Group("tv_screen", m_screen, keep_uv=True)
glow_screen.plane((1.20, 0.675), (0, -0.1155, CZ), rot=(R90, 0, 0))      # ecranul (toata poza)
glow_led = Group("tv_led", m_led)
glow_led.sphere(0.006, (0.535, -0.1245, CZ - 0.345), scale=(1, 0.5, 1))   # punctul rosu

tilted = [bracket.join(), body.join(), glow_screen.join(), glow_led.join()]
for o in tilted:
    transform(o, rot=(TILT, 0, 0), loc=PIVOT)

# cablul de alimentare care atarna pe perete pana jos (podeaua e la -2.45 fata de suport)
cable = Group("tv_cable", m_plastic)
pts = [(0.45, -0.17, -0.42), (0.47, -0.08, -0.60), (0.48, -0.02, -0.85), (0.48, -0.012, -2.44),
       (0.60, -0.03, -2.445)]
for a, b in zip(pts, pts[1:]):
    cable.segment(a, b, 0.006, verts=8)
cable_obj = cable.join()

# piesele metalice intr-un singur obiect, carcasa+cablu in altul
mount_obj = mount.join()
bpy.ops.object.select_all(action="DESELECT")
mount_obj.select_set(True); tilted[0].select_set(True)
bpy.context.view_layer.objects.active = mount_obj
bpy.ops.object.join()
mount_obj.name = "tv_mount"

bpy.ops.object.select_all(action="DESELECT")
tilted[1].select_set(True); cable_obj.select_set(True)
bpy.context.view_layer.objects.active = tilted[1]
bpy.ops.object.join()
tilted[1].name = "tv_body"

export_obj([tilted[1], mount_obj], os.path.join(OUT, "tv.obj"))
export_obj([tilted[2], tilted[3]], os.path.join(OUT, "tv_screen.obj"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "tv.blend"))
print("DONE")
