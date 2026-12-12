# =====================================================================
#  make_santa.py - Manechin de Mos Craciun, ponosit, pentru barul de colt
# ---------------------------------------------------------------------
#  Rulare (din PowerShell, fara sa deschizi Blender):
#    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scripts\make_santa.py
#
#  Ce face, pe scurt:
#    1. picteaza din cod o textura-atlas 1024x1024 (santa_atlas.png):
#       16 "petice" de 256x256, fiecare cu un material: stofa rosie
#       decolorata si patata, blana murdara, piele de cizma zgariata,
#       plastic de manechin, par de barba, metal periat, bere etc.
#    2. construieste manechinul din forme simple (unitati = metri)
#    3. lipeste fiecare piesa pe peticul ei (proiectie pe cub -> UV)
#    4. uneste totul intr-un singur obiect "santa" si il exporta ca
#       proiect/objects/santa/santa.obj (+ .mtl + atlasul)
#    5. salveaza santa.blend, ca sa-l poti deschide si privi in Blender
#
#  Coordonate Blender: Z = sus, manechinul priveste spre -Y.
#  Originea (0,0,0) = centrul suportului, pe podea.
# =====================================================================
import bpy, math, os, random
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "proiect", "objects", "santa")
os.makedirs(OUT_DIR, exist_ok=True)
random.seed(7)
rng = np.random.default_rng(7)

bpy.ops.wm.read_factory_settings(use_empty=True)

# =====================================================================
# 1. TEXTURA-ATLAS, pictata din zgomot (numpy)
# =====================================================================
ATLAS, CELL, MARGIN = 1024, 256, 20

def noise(octaves=5, base=4, persistence=0.55):
    """Zgomot 'fractal' (fBm): pete mari + pete mici suprapuse, valori 0..1."""
    out = np.zeros((CELL, CELL))
    amp, total, freq = 1.0, 0.0, base
    for _ in range(octaves):
        grid = rng.random((freq + 1, freq + 1))
        x = np.linspace(0, freq, CELL, endpoint=False)
        i = x.astype(int); f = x - i
        f = f * f * (3 - 2 * f)                          # interpolare lina
        a = grid[np.ix_(i, i)];     b = grid[np.ix_(i, i + 1)]
        c = grid[np.ix_(i + 1, i)]; d = grid[np.ix_(i + 1, i + 1)]
        fx, fy = f[None, :], f[:, None]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        total += amp; amp *= persistence; freq *= 2
    return out / total

def streaks(vertical=True, density=90, softness=3):
    """Dungi fine (fire de par, metal periat)."""
    line = rng.random(density)
    line = np.repeat(line, int(math.ceil(CELL / density)))[:CELL]
    k = np.ones(softness) / softness
    line = np.convolve(line, k, mode="same")
    img = np.tile(line, (CELL, 1))
    return img if vertical else img.T

def mix(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(c1) * (1 - t) + np.array(c2) * t

def dirt(img, amount=0.35, scale=3):
    """Pete de murdarie inchise la culoare."""
    n = noise(octaves=4, base=scale)
    mask = np.clip((n - 0.55) * 4, 0, 1)[..., None] * amount
    return img * (1 - mask)

PATCHES = {}

def patch(name, rgb):
    PATCHES[name] = np.clip(rgb, 0, 1)

# stofa rosie, decolorata, cu fir textil si pete
n = noise(); weave = (np.sin(np.arange(CELL) * 1.6)[None, :] * np.sin(np.arange(CELL) * 1.6)[:, None])
patch("suit", dirt(mix((0.32, 0.04, 0.04), (0.55, 0.10, 0.08), n + 0.08 * weave), 0.45))
# blana alba, ingalbenita si murdara
patch("fur", dirt(mix((0.62, 0.58, 0.50), (0.85, 0.83, 0.78), noise(base=8) * 0.7 + streaks(True, 120) * 0.3), 0.4))
# cizme: piele neagra-maronie zgariata
patch("boot", mix((0.03, 0.025, 0.02), (0.16, 0.12, 0.09), noise(base=6) ** 2 + 0.25 * streaks(False, 60)))
# plastic de manechin: bej-cenusiu, mat, cu pete
patch("skin", dirt(mix((0.62, 0.50, 0.43), (0.74, 0.61, 0.53), noise(base=3)), 0.2, 5))
# barba: fire gri-albe, neingrijite
patch("beard", mix((0.45, 0.44, 0.42), (0.86, 0.85, 0.82), streaks(True, 140, 2) * 0.7 + noise(base=6) * 0.3))
patch("beard_dark", mix((0.28, 0.27, 0.26), (0.60, 0.59, 0.56), streaks(True, 140, 2) * 0.7 + noise(base=6) * 0.3))
# lentile ochelari
patch("lens", mix((0.01, 0.01, 0.015), (0.08, 0.08, 0.10), np.linspace(0, 1, CELL)[:, None] * np.ones((1, CELL))))
# metal periat, putin ruginit
patch("metal", dirt(mix((0.25, 0.25, 0.26), (0.50, 0.50, 0.52), streaks(False, 200, 2) * 0.6 + noise() * 0.4), 0.5))
# bere: chihlimbar, mai inchisa jos, cu bule
grad = np.linspace(0, 1, CELL)[:, None] * np.ones((1, CELL))
bubbles = (rng.random((CELL, CELL)) > 0.995).astype(float)
patch("beer", mix((0.35, 0.16, 0.02), (0.80, 0.50, 0.08), grad * 0.8 + noise(base=8) * 0.2 + bubbles))
patch("foam", mix((0.70, 0.64, 0.50), (0.93, 0.90, 0.80), noise(base=16)))
patch("glass", mix((0.45, 0.50, 0.48), (0.70, 0.75, 0.72), noise(base=4)))
patch("belt", mix((0.02, 0.02, 0.02), (0.10, 0.08, 0.06), noise(base=10) ** 2))
patch("brass", dirt(mix((0.35, 0.25, 0.08), (0.60, 0.45, 0.15), noise(base=6)), 0.5))
patch("wire", mix((0.02, 0.08, 0.03), (0.05, 0.16, 0.06), noise(base=8)))
patch("dark", mix((0.10, 0.08, 0.07), (0.20, 0.16, 0.14), noise(base=6)))   # sprancene, gura
# becuri: 4 culori stinse, cate un sfert de petic
q = np.zeros((CELL, CELL, 3)); h = CELL // 2
q[:h, :h] = (0.55, 0.08, 0.06); q[:h, h:] = (0.10, 0.40, 0.12)
q[h:, :h] = (0.12, 0.20, 0.55); q[h:, h:] = (0.65, 0.50, 0.10)
patch("bulbs", q)

NAMES = list(PATCHES.keys())
assert len(NAMES) <= 16
atlas = np.ones((ATLAS, ATLAS, 4))
for idx, name in enumerate(NAMES):
    cx, cy = idx % 4, idx // 4
    atlas[cy * CELL:(cy + 1) * CELL, cx * CELL:(cx + 1) * CELL, :3] = PATCHES[name]

img = bpy.data.images.new("santa_atlas", ATLAS, ATLAS, alpha=False)
img.pixels.foreach_set(atlas.astype(np.float32).ravel())
atlas_path = os.path.join(OUT_DIR, "santa_atlas.png")
img.filepath_raw = atlas_path
img.file_format = "PNG"
img.save()

def cell_rect(name):
    idx = NAMES.index(name)
    u0 = (idx % 4) * CELL + MARGIN
    v0 = (idx // 4) * CELL + MARGIN
    s = CELL - 2 * MARGIN
    return u0 / ATLAS, v0 / ATLAS, s / ATLAS

# un singur material cu atlasul -> la export devine "map_Kd santa_atlas.png"
mat = bpy.data.materials.new("santa_atlas")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = img
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.9        # mat, nu lucios

# =====================================================================
# 2. Functii ajutatoare pentru piese
# =====================================================================
PIECES = []

def project_uv(obj, name, bulb=None):
    """Proiectie pe cub: fiecare fata ia 2 coordonate (dupa normala ei),
    normalizate la marimea piesei si puse in interiorul peticului."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    u0, v0, s = cell_rect(name)
    if bulb is not None:                       # becurile: centrul unui sfert
        cu = u0 + s * (0.25 + 0.5 * (bulb % 2))
        cv = v0 + s * (0.25 + 0.5 * (bulb // 2))
        for l in uv:
            l.uv = (cu, cv)
        return
    co = [v.co for v in me.vertices]
    mn = Vector([min(c[i] for c in co) for i in range(3)])
    ext = max(max(c[i] for c in co) - mn[i] for i in range(3)) or 1.0
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (u0 + s * (c[a] - mn[a]) / ext, v0 + s * (c[b] - mn[b]) / ext)

def finish(obj, name, smooth=True, bulb=None):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    project_uv(obj, name, bulb)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    if smooth:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    PIECES.append(obj)
    return obj

def cyl(r, depth, loc, name, rot=(0, 0, 0), verts=24, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                        location=loc, rotation=rot, scale=scale)
    return finish(bpy.context.active_object, name)

def sphere(r, loc, name, scale=(1, 1, 1), seg=24, rings=12, bulb=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r,
                                         location=loc, scale=scale)
    return finish(bpy.context.active_object, name, bulb=bulb)

def torus(R, r, loc, name, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc,
                                     rotation=rot, major_segments=32, minor_segments=10)
    o = bpy.context.active_object
    o.scale = scale
    return finish(o, name)

def box(size, loc, name, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = size
    return finish(o, name, smooth=False)

def segment(a, b, r, name, verts=16, r2=None):
    """Cilindru (sau con, daca r2 e dat) intre punctele a si b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length,
                                            location=(a + b) / 2)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2,
                                        depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return finish(o, name)

def limb(a, b, r, name):
    """Brat/picior: cilindru + 'articulatii' sferice la capete (ca la manechin)."""
    segment(a, b, r, name)
    sphere(r, a, name); sphere(r, b, name)

R90 = math.radians(90)

# =====================================================================
# 3. SUPORTUL de manechin: disc metalic + bara in pulpa
# =====================================================================
cyl(0.30, 0.025, (0, 0, 0.0125), "metal", verts=40)
torus(0.30, 0.01, (0, 0, 0.025), "metal")
segment((0.0, 0.05, 0.025), (0.0, 0.05, 0.55), 0.015, "metal")   # bara din spate
cyl(0.03, 0.04, (0, 0.05, 0.045), "metal")

# =====================================================================
# 4. MANECHINUL (proportii de om, ~1.85 m cu tot cu caciula)
# =====================================================================
# cizme
for sx in (-1, 1):
    sphere(1, (sx * 0.11, -0.04, 0.085), "boot", scale=(0.075, 0.15, 0.065))
    cyl(0.068, 0.30, (sx * 0.11, 0.0, 0.22), "boot")
    torus(0.07, 0.022, (sx * 0.11, 0.0, 0.37), "fur")             # blanita de la cizma
    limb((sx * 0.11, 0.0, 0.38), (sx * 0.12, 0.0, 0.86), 0.078, "suit")  # pantaloni

# trunchi: burta + piept
BELLY_C, BELLY_R = Vector((0, -0.02, 1.02)), Vector((0.27, 0.25, 0.28))
sphere(1, BELLY_C, "suit", scale=BELLY_R)
sphere(1, (0, 0, 1.28), "suit", scale=(0.25, 0.18, 0.24))
torus(0.25, 0.045, (0, -0.015, 0.82), "fur", scale=(1, 0.95, 1))   # tivul hainei
torus(0.268, 0.028, (0, -0.02, 0.98), "belt", scale=(1, 0.93, 1))  # curea
box((0.10, 0.03, 0.075), (0, -0.265, 0.98), "brass")              # catarama
box((0.06, 0.035, 0.04), (0, -0.27, 0.98), "belt")
box((0.07, 0.02, 0.40), (0, -0.215, 1.30), "fur", rot=(-0.25, 0, 0))  # bordura alba piept

# gat + guler
cyl(0.055, 0.10, (0, 0, 1.52), "skin")
torus(0.085, 0.035, (0, 0, 1.49), "fur")

# bratul STANG: atarna teapan pe langa corp (palma de manechin, fara manusa)
L_SH, L_EL, L_HA = Vector((-0.27, 0, 1.42)), Vector((-0.31, 0.0, 1.16)), Vector((-0.30, -0.04, 0.92))
limb(L_SH, L_EL, 0.062, "suit"); limb(L_EL, L_HA + Vector((0, 0, 0.05)), 0.058, "suit")
torus(0.06, 0.02, L_HA + Vector((0, 0, 0.06)), "fur")
sphere(1, L_HA, "skin", scale=(0.035, 0.05, 0.07))

# bratul DREPT: cotul indoit, tine halba in dreptul burtii.
# E ANIMAT (ridica halba), deci il exportam separat, in 3 piese legate ierarhic:
#   brat (se roteste in umar) -> antebrat + mana (se roteste in cot) -> halba (ramane dreapta)
R_SH, R_EL, R_HA = Vector((0.27, 0, 1.42)), Vector((0.32, 0.02, 1.15)), Vector((0.24, -0.24, 1.13))
n0 = len(PIECES)
limb(R_SH, R_EL, 0.062, "suit")
n1 = len(PIECES)
limb(R_EL, R_HA + Vector((0.02, 0.05, 0)), 0.058, "suit")
torus(0.06, 0.02, R_HA + Vector((0.015, 0.04, 0)), "fur", rot=(R90, 0, 0.3))
sphere(1, R_HA, "skin", scale=(0.05, 0.06, 0.045))
n2 = len(PIECES)

# halba de bere (manerul spre mana)
MUG = R_HA + Vector((-0.06, -0.02, 0.04))
cyl(0.05, 0.15, MUG, "beer")
cyl(0.053, 0.012, MUG + Vector((0, 0, -0.075)), "glass")
cyl(0.054, 0.03, MUG + Vector((0, 0, 0.085)), "foam")
sphere(1, MUG + Vector((0.01, -0.01, 0.10)), "foam", scale=(0.05, 0.05, 0.02))
torus(0.035, 0.01, MUG + Vector((0.055, 0, 0)), "glass", rot=(R90, 0, 0))
n3 = len(PIECES)
UPPER_ARM, FOREARM, MUG_PARTS = PIECES[n0:n1], PIECES[n1:n2], PIECES[n2:n3]
del PIECES[n0:n3]

# cap de manechin: oval, neted, fara zambet
HEAD = Vector((0, -0.01, 1.66))
sphere(1, HEAD, "skin", scale=(0.105, 0.115, 0.135))
sphere(1, HEAD + Vector((0, -0.112, 0.0)), "skin", scale=(0.022, 0.03, 0.035))   # nas
for sx in (-1, 1):
    sphere(1, HEAD + Vector((sx * 0.105, 0.0, 0.0)), "skin", scale=(0.015, 0.03, 0.04))  # urechi

# ochelari de soare (lentile late, rame groase)
for sx in (-1, 1):
    cyl(0.032, 0.012, HEAD + Vector((sx * 0.046, -0.112, 0.025)), "lens",
        rot=(R90, 0, 0), scale=(1.25, 0.9, 1))
    box((0.008, 0.11, 0.008), HEAD + Vector((sx * 0.1, -0.06, 0.03)), "lens")
box((0.03, 0.008, 0.008), HEAD + Vector((0, -0.118, 0.03)), "lens")

# sprancene incruntate (coada sus, varful in jos spre nas) + gura stramba
for sx in (-1, 1):
    box((0.05, 0.014, 0.013), HEAD + Vector((sx * 0.045, -0.104, 0.072)), "beard_dark",
        rot=(0, sx * 0.35, 0))
box((0.05, 0.01, 0.007), HEAD + Vector((0.005, -0.108, -0.055)), "dark", rot=(0, -0.08, 0))

# barba NEINGRIJITA: o baza + zeci de suvite (conuri) in directii aleatoare
BEARD_C = HEAD + Vector((0, -0.055, -0.085))
sphere(1, BEARD_C, "beard", scale=(0.10, 0.07, 0.085))
for i in range(90):
    ang = random.uniform(-math.pi * 0.95, -math.pi * 0.05)   # jumatatea din fata
    h = random.uniform(-1.0, 0.35)
    start = BEARD_C + Vector((math.cos(ang) * 0.09, math.sin(ang) * 0.065, h * 0.07))
    out = Vector((math.cos(ang), math.sin(ang), 0)) * random.uniform(0.2, 0.6)
    down = Vector((random.uniform(-0.25, 0.25), random.uniform(-0.2, 0.1), -1.0))
    length = random.uniform(0.05, 0.13) * (1.3 if h < -0.3 else 1.0)
    end = start + (out + down).normalized() * length
    segment(start, end, random.uniform(0.014, 0.024), random.choice(["beard", "beard", "beard_dark"]),
            verts=6, r2=0.002)
# mustata zbarlita
for sx in (-1, 1):
    for k in range(5):
        st = HEAD + Vector((sx * 0.012, -0.115, -0.03))
        en = st + Vector((sx * random.uniform(0.05, 0.08), random.uniform(-0.02, 0.0),
                          random.uniform(-0.05, -0.015)))
        segment(st, en, 0.012, "beard", verts=6, r2=0.003)
# par zbarlit pe la urechi, sub caciula
for sx in (-1, 1):
    for k in range(6):
        st = HEAD + Vector((sx * 0.095, random.uniform(-0.03, 0.06), random.uniform(0.0, 0.07)))
        en = st + Vector((sx * random.uniform(0.03, 0.06), random.uniform(-0.02, 0.04),
                          random.uniform(-0.08, -0.02)))
        segment(st, en, 0.012, "beard_dark", verts=6, r2=0.002)

# caciula turtita, cazuta intr-o parte
torus(0.11, 0.03, HEAD + Vector((0, 0.0, 0.118)), "fur", rot=(0.05, 0.15, 0))
cap_a = HEAD + Vector((0.0, 0.01, 0.125))
cap_b = cap_a + Vector((0.09, 0.03, 0.14))
cap_c = cap_b + Vector((0.12, 0.02, -0.07))                  # varful cade
segment(cap_a, cap_b, 0.105, "suit", verts=20, r2=0.05)
segment(cap_b, cap_c, 0.05, "suit", verts=16, r2=0.02)
sphere(0.035, cap_c, "fur")

# instalatie de beculete, pusa ca o esarfa de pe umarul stang pe sold
A, B = Vector((-0.24, -0.08, 1.42)), Vector((0.26, -0.10, 0.92))
prev = None
for i in range(41):
    t = i / 40
    p = A.lerp(B, t)
    # se aseaza pe burta/piept: impingem punctul in fata pana iese din corp
    p.y = -0.03 - 0.22 * math.sin(math.pi * (0.2 + 0.6 * t)) - 0.02
    p.z -= 0.04 * math.sin(math.pi * t)                     # atarna putin
    if prev is not None:
        segment(prev, p, 0.004, "wire", verts=6)
    if i % 4 == 2:
        sphere(0.016, p + Vector((0, -0.01, -0.012)), "bulbs", scale=(1, 1, 1.4),
               seg=10, rings=6, bulb=(i // 4) % 4)
    prev = p

# =====================================================================
# 5. Unire intr-un singur obiect + export
# =====================================================================
def join_export(parts, name):
    """Uneste piesele intr-un obiect si il exporta (originea ramane cea a manechinului,
    pivotii - umar, cot, halba - ii aplicam din C++ cu translate-rotate-translate)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = ob.data.name = name
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.wm.obj_export(
        filepath=os.path.join(OUT_DIR, name + ".obj"),
        export_selected_objects=True,
        forward_axis="NEGATIVE_Z", up_axis="Y",       # Blender Z-sus -> OpenGL Y-sus
        export_uv=True, export_normals=True,
        export_materials=True, export_pbr_extensions=False,
        export_triangulated_mesh=True, apply_modifiers=True,
        path_mode="STRIP")                             # map_Kd santa_atlas.png
    return ob

santa = join_export(PIECES, "santa")
print("EXPORTED", len(santa.data.vertices), "varfuri, inaltime", round(santa.dimensions.z, 2))
join_export(UPPER_ARM, "santa_upper_arm")
join_export(FOREARM, "santa_forearm")
join_export(MUG_PARTS, "santa_mug")
gl = lambda v: "glm::vec3(%.3ff, %.3ff, %.3ff)" % (v.x, v.z, -v.y)
print("PIVOTS shoulder", gl(R_SH), "elbow", gl(R_EL), "mug", gl(MUG))

img.filepath = atlas_path
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "santa.blend"))
print("DONE")
