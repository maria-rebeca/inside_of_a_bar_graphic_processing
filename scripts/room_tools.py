# =====================================================================
#  room_tools.py - unelte comune pentru antreu si sala mare
#  (cortine drapate, obiecte "strunjite" (lathe), cadre rotite oricum)
# =====================================================================
import bpy, math
import pg_tools
from pg_tools import Group
from mathutils import Matrix, Vector


class mframe:
    """Ca pg_tools.frame, dar cu o matrice oarecare (ex. inclinare in jurul lui X)."""
    def __init__(self, m):
        self.m = m

    def __enter__(self):
        self.old = pg_tools.FRAME
        pg_tools.FRAME = self.old @ self.m

    def __exit__(self, *a):
        pg_tools.FRAME = self.old


def mesh_obj(verts, faces):
    me = bpy.data.meshes.new("m")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def drape(grp, x0, x1, z0, z1, y, amp=0.05, pleat=0.18, flip=False):
    """Cortina: foaie cu falduri verticale (sinus pe x), in planul y; fata spre -Y.
    Jos faldurile se deschid putin (amplitudine mai mare), ca la o draperie grea."""
    folds = max(2, int(round((x1 - x0) / pleat)))
    n, rows = folds * 6, 4
    verts, faces = [], []
    for j in range(rows + 1):
        z = z0 + (z1 - z0) * j / rows
        a = amp * (1.25 - 0.25 * j / rows)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            verts.append((x, y + a * math.sin(i / n * folds * 2 * math.pi), z))
    w = n + 1
    for j in range(rows):
        for i in range(n):
            a, b, c, d = j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i
            faces.append((a, d, c, b) if flip else (a, b, c, d))
    return grp._finish(mesh_obj(verts, faces), smooth=True)


def lathe(grp, center, profile, n=24, smooth=True):
    """Obiect 'strunjit': profilul [(raza, z), ...] (de jos in sus) rotit in jurul axei Z."""
    cx, cy, cz = center
    verts, faces = [], []
    for (r, z) in profile:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), cz + z))
    for j in range(len(profile) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            c, d = (j + 1) * n + (i + 1) % n, (j + 1) * n + i
            faces.append((a, b, c, d))
    o = mesh_obj(verts, faces)
    me = o.data
    me.validate()
    return grp._finish(o, smooth=smooth)


def leaf_cluster(grp, base, count, length, width, rng, tilt=(25, 70), droop=0.0):
    """Frunze lungi (elipsoide turtite) pornind dintr-un punct, in toate directiile."""
    for k in range(count):
        az = 360.0 * k / count + rng.uniform(-15, 15)
        tl = rng.uniform(*tilt)
        L = length * rng.uniform(0.75, 1.1)
        m = (Matrix.Translation(Vector(base)) @ Matrix.Rotation(math.radians(az), 4, "Z")
             @ Matrix.Rotation(math.radians(tl), 4, "X") @ Matrix.Translation((0, 0, L * 0.5)))
        with mframe(m):
            grp.sphere(1.0, (0, 0, 0), scale=(width, width * 0.15, L * 0.5))
