# =====================================================================
#  pg_tools.py - unelte comune pentru scripturile care genereaza obiecte
#  (televizor, semn "Wet floor" etc.). Se importa din celelalte scripturi.
# ---------------------------------------------------------------------
#  Ideea: fiecare piesa are UN material = O textura PNG. La export, fiecare
#  piesa devine un "o nume" separat in .obj, iar Model3D o citeste ca un
#  Mesh separat, cu textura ei (map_Kd din .mtl).
# =====================================================================
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
rng = np.random.default_rng(11)
R90 = math.radians(90)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- texturi
def noise(size=256, octaves=5, base=4, persistence=0.55):
    """Zgomot fractal (pete mari + pete mici), valori 0..1, matrice size x size."""
    out = np.zeros((size, size))
    amp, total, freq = 1.0, 0.0, base
    for _ in range(octaves):
        grid = rng.random((freq + 1, freq + 1))
        x = np.linspace(0, freq, size, endpoint=False)
        i = x.astype(int); f = x - i
        f = f * f * (3 - 2 * f)
        a = grid[np.ix_(i, i)];     b = grid[np.ix_(i, i + 1)]
        c = grid[np.ix_(i + 1, i)]; d = grid[np.ix_(i + 1, i + 1)]
        fx, fy = f[None, :], f[:, None]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        total += amp; amp *= persistence; freq *= 2
    return out / total


def mix(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(c1) * (1 - t) + np.array(c2) * t


def dirt(rgb, amount=0.35, scale=3):
    n = noise(rgb.shape[0], octaves=4, base=scale)
    mask = np.clip((n - 0.55) * 4, 0, 1)[..., None] * amount
    return rgb * (1 - mask)


def save_png(rgb, path):
    """Salveaza o matrice (inaltime x latime x 3, valori 0..1) ca PNG.
    Randul 0 al matricei = JOSUL imaginii (asa lucreaza Blender)."""
    h, w = rgb.shape[:2]
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(rgb, 0, 1)
    name = os.path.splitext(os.path.basename(path))[0]
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


def material(name, image):
    """Material cu imaginea pe Base Color -> in .mtl devine map_Kd <imagine>."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


# ---------------------------------------------------------------- piese
def _cube_uv(obj):
    """Proiectie pe cub, normalizata la marimea piesei (UV intre 0 si 1)."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    co = [v.co for v in me.vertices]
    mn = Vector([min(c[i] for c in co) for i in range(3)])
    ext = max(max(c[i] for c in co) - mn[i] for i in range(3)) or 1.0
    for p in me.polygons:
        ax = max(range(3), key=lambda i: abs(p.normal[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((c[a] - mn[a]) / ext, (c[b] - mn[b]) / ext)


# "Cadrul" curent: o matrice aplicata tuturor pieselor create. Ne lasa sa
# construim un obiect (ex. o chiuveta) in coordonatele LUI - cu fata spre -Y si
# peretele in spate - si apoi sa-l asezam oriunde, rotit (exact ca o matrice model).
FRAME = Matrix.Identity(4)


class frame:
    """with frame((x, y, z), unghi_grade): ... -> piesele din bloc sunt mutate si rotite."""

    def __init__(self, loc, angle_deg=0.0, scale=1.0):
        self.m = (Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(angle_deg), 4, "Z")
                  @ Matrix.Scale(scale, 4))

    def __enter__(self):
        global FRAME
        self.old = FRAME
        FRAME = FRAME @ self.m

    def __exit__(self, *a):
        global FRAME
        FRAME = self.old


def solid(name, out_dir, c1, c2=None, base=6, grime=0.0, size=128):
    """Textura mica: o culoare (sau amestec de 2 culori cu zgomot) + murdarie optionala."""
    c2 = c2 or c1
    rgb = mix(c1, c2, noise(size, base=base))
    if grime:
        rgb = dirt(rgb, grime)
    return material(name, save_png(rgb, os.path.join(out_dir, name + ".png")))


class Group:
    """O colectie de piese cu acelasi material; la final devin UN obiect."""

    def __init__(self, name, mat, keep_uv=False):
        self.name, self.mat, self.keep_uv, self.parts = name, mat, keep_uv, []

    def _finish(self, obj, smooth=True):
        # asezam piesa in cadrul curent (matrix_basis = pozitie*rotatie*scala, calculata
        # direct din valorile piesei; matrix_world s-ar actualiza abia mai tarziu)
        obj.matrix_basis = FRAME @ obj.matrix_basis
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        if not self.keep_uv:
            _cube_uv(obj)
        obj.data.materials.clear()
        obj.data.materials.append(self.mat)
        if smooth:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        self.parts.append(obj)
        return obj

    def box(self, size, loc, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.scale = size
        return self._finish(o, smooth=False)

    def cyl(self, r, depth, loc, rot=(0, 0, 0), verts=24):
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                            location=loc, rotation=rot)
        return self._finish(bpy.context.active_object)

    def sphere(self, r, loc, scale=(1, 1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r,
                                             location=loc, scale=scale)
        return self._finish(bpy.context.active_object)

    def plane(self, size, loc, rot=(0, 0, 0)):
        """Dreptunghi plat; pastreaza UV-urile 0..1 (toata imaginea pe el)."""
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.scale = (size[0], size[1], 1)
        return self._finish(o, smooth=False)

    def segment(self, a, b, r, verts=12):
        a, b = Vector(a), Vector(b)
        d = b - a
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length,
                                            location=(a + b) / 2)
        o = bpy.context.active_object
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        return self._finish(o)

    def cone(self, r1, r2, depth, loc, rot=(0, 0, 0), scale=(1, 1, 1), verts=24):
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                        location=loc, rotation=rot)
        o = bpy.context.active_object
        o.scale = scale
        return self._finish(o)

    def torus(self, R, r, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc,
                                         rotation=rot, major_segments=32, minor_segments=10)
        o = bpy.context.active_object
        o.scale = scale
        return self._finish(o)

    def scaled_cyl(self, r, depth, loc, scale, rot=(0, 0, 0), verts=24):
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                            location=loc, rotation=rot)
        o = bpy.context.active_object
        o.scale = scale
        return self._finish(o)

    def blob(self, loc, r, rot=(0, 0, 0), wobble=0.4, n=24, stretch=(1, 1)):
        """Pata cu margini neregulate (murdarie, balti), in planul XY al piesei."""
        k = rng.random(5) * 2 * math.pi
        pts = [(0, 0, 0)]
        for i in range(n):
            a = 2 * math.pi * i / n
            f = 1 + wobble * 0.5 * (math.sin(2 * a + k[0]) + 0.6 * math.sin(3 * a + k[1])
                                    + 0.4 * math.sin(5 * a + k[2]))
            pts.append((math.cos(a) * r * f * stretch[0], math.sin(a) * r * f * stretch[1], 0))
        faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
        me = bpy.data.meshes.new("blob")
        me.from_pydata(pts, [], faces)
        o = bpy.data.objects.new("blob", me)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler = loc, rot
        return self._finish(o, smooth=False)

    def text3d(self, body, size, loc, rot=(R90, 0, 0), font=None, depth=0.0015, align="CENTER"):
        """Text 3D (litere ca geometrie). Implicit sta pe un perete si priveste spre -Y."""
        cu = bpy.data.curves.new("txt", "FONT")
        cu.body, cu.size, cu.extrude = body, size, depth
        cu.align_x, cu.align_y = align, "CENTER"
        if font:
            cu.font = font
        o = bpy.data.objects.new("txt", cu)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler = loc, rot
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target="MESH")
        return self._finish(bpy.context.active_object, smooth=False)

    def join(self):
        bpy.ops.object.select_all(action="DESELECT")
        for o in self.parts:
            o.select_set(True)
        bpy.context.view_layer.objects.active = self.parts[0]
        if len(self.parts) > 1:
            bpy.ops.object.join()
        o = bpy.context.active_object
        o.name = o.data.name = self.name
        # originea obiectului = originea lumii (0,0,0)
        bpy.context.scene.cursor.location = (0, 0, 0)
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        return o


def transform(obj, rot=(0, 0, 0), loc=(0, 0, 0)):
    """Roteste obiectul in jurul originii lumii, apoi il muta, si 'coace' rezultatul."""
    obj.rotation_euler = rot
    obj.location = loc
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def export_obj(objects, path):
    """Exporta obiectele date intr-un singur .obj (+ .mtl), cu setarile proiectului."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.wm.obj_export(
        filepath=path, export_selected_objects=True,
        forward_axis="NEGATIVE_Z", up_axis="Y",       # Blender Z-sus -> OpenGL Y-sus
        export_uv=True, export_normals=True,
        export_materials=True, export_pbr_extensions=False,
        export_triangulated_mesh=True, apply_modifiers=True,
        path_mode="STRIP")                             # map_Kd doar cu numele fisierului
    print("EXPORTED", path)


# ---------------------------------------------------------------- desene 2D
FONT_DIR = "C:/Windows/Fonts"


def font(file):
    """Incarca un font din Windows (ex. 'impact.ttf'); daca lipseste, fontul implicit."""
    path = os.path.join(FONT_DIR, file)
    return bpy.data.fonts.load(path, check_existing=True) if os.path.exists(path) else None


class Card:
    """Un desen 2D (poster, semn, coperta): text, linii, cercuri, poligoane colorate,
    'fotografiat' de sus cu o camera ortografica si salvat ca PNG.
    Coordonate: latimea = 1 (x de la -0.5 la 0.5), inaltimea = aspect (y centrat in 0)."""

    def __init__(self, aspect, bg):
        self.aspect, self.objs, self.z = aspect, [], 0.0
        self.rect((0, 0), (1.3, aspect * 1.3), bg)

    def _add(self, o, color):
        o.color = (*color, 1.0)
        self.objs.append(o)
        return o

    def _nz(self):
        self.z += 0.002
        return self.z

    def rect(self, c, size, color, rot=0.0):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(c[0], c[1], self._nz()),
                                         rotation=(0, 0, rot))
        o = bpy.context.active_object
        o.scale = (size[0], size[1], 1)
        return self._add(o, color)

    def poly(self, pts, color):
        me = bpy.data.meshes.new("poly")
        z = self._nz()
        me.from_pydata([(x, y, z) for x, y in pts], [], [tuple(range(len(pts)))])
        o = bpy.data.objects.new("poly", me)
        bpy.context.scene.collection.objects.link(o)
        return self._add(o, color)

    def disc(self, c, r, color, sx=1.0, sy=1.0):
        bpy.ops.mesh.primitive_circle_add(vertices=40, radius=r, fill_type="NGON",
                                          location=(c[0], c[1], self._nz()))
        o = bpy.context.active_object
        o.scale = (sx, sy, 1)
        return self._add(o, color)

    def line(self, a, b, w, color):
        a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
        d = b - a
        if d.length < 1e-6:
            return
        n = Vector((-d.y, d.x, 0)).normalized() * w / 2
        self.poly([(a + n).xy, (b + n).xy, (b - n).xy, (a - n).xy], color)
        self.disc(b.xy, w / 2, color)

    def polyline(self, pts, w, color):
        self.disc(pts[0], w / 2, color)
        for p, q in zip(pts, pts[1:]):
            self.line(p, q, w, color)

    def text(self, body, c, size, color, fnt=None, rot=0.0, align="CENTER"):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size = body, size
        cu.align_x, cu.align_y = align, "CENTER"
        if fnt:
            cu.font = fnt
        o = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(o)
        o.location = (c[0], c[1], self._nz())
        o.rotation_euler = (0, 0, rot)
        return self._add(o, color)

    def render(self, path, width_px, grime=0.25, scratches=True, post=None):
        """post = functie optionala px -> px (efecte pe imagine: fotocopie, puncte de tipar...)"""
        sc = bpy.context.scene
        cam = bpy.data.objects.new("cardcam", bpy.data.cameras.new("cardcam"))
        sc.collection.objects.link(cam)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = max(1.0, self.aspect)
        cam.location = (0, 0, 5)
        sc.camera = cam
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.display.shading.light = "FLAT"
        sc.display.shading.color_type = "OBJECT"
        sc.view_settings.view_transform = "Standard"
        w, h = width_px, int(round(width_px * self.aspect))
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.resolution_percentage = 100
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        for o in self.objs + [cam]:
            bpy.data.objects.remove(o)
        # imbatranim desenul: pete + zgarieturi
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:]).reshape(h, w, 4)[..., :3]
        n = noise(256, base=5)
        n = n[np.ix_(np.linspace(0, 255, h).astype(int), np.linspace(0, 255, w).astype(int))]
        if post:
            px = post(px)
        px = px * (1 - grime + grime * n)[..., None]
        if scratches:
            px = px * (1 - 0.4 * (rng.random((h, w)) > 0.996))[..., None]
        bpy.data.images.remove(img)
        # dimensiuni putere a lui 2 (cerinta Model3D): intindem imaginea; pe obiect
        # UV-urile acopera toata imaginea, deci proportiile raman corecte
        p2 = lambda v: 1 << int(round(math.log2(v)))
        H2, W2 = p2(h), p2(w)
        if (H2, W2) != (h, w):
            px = px[np.ix_(np.linspace(0, h - 1, H2).astype(int), np.linspace(0, w - 1, W2).astype(int))]
        name = os.path.splitext(os.path.basename(path))[0]
        return material(name, save_png(px, path))
