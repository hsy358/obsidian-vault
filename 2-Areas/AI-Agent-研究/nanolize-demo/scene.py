import bpy, math
from mathutils import Vector

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

W, H, FPS, DUR = 640, 360, 24, 0.25
N_FRAMES = int(round(DUR * FPS))

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 16
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N_FRAMES
sc.render.filepath = "build/f"
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"

w = bpy.data.worlds.new("W"); w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.05, 0.06, 0.09, 1)
bg.inputs[1].default_value = 0.4
sc.world = w


def mat(name, col, rough=0.5, metal=0.0, trans=0.0, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    return m


def place(ob, x, y, z, rz=0.0):
    ob.location = (x, y, z); ob.rotation_euler = (0, 0, rz)
    return ob


bpy.ops.mesh.primitive_plane_add(size=40)
g = bpy.context.object; g.name = "desk"
g.data.materials.append(mat("desk", (0.16, 0.085, 0.04), 0.30))

bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4, 0))
wall = bpy.context.object; wall.name = "wall"
wall.rotation_euler = (math.radians(90), 0, 0)
wall.data.materials.append(mat("wall", (0.30, 0.27, 0.23), 0.95))

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, segments=32, ring_count=16)
marble = bpy.context.object; marble.name = "marble"
marble.data.materials.append(mat("glass", (0.85, 0.88, 0.92), 0.03, 0.0, 1.0, 1.48))

bpy.ops.mesh.primitive_cube_add(size=1)
book = bpy.context.object; book.name = "book"
book.scale = (0.36, 0.52, 0.07)
book.data.materials.append(mat("book", (0.22, 0.05, 0.05), 0.65))

bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=0.16, vertices=32)
cup = bpy.context.object; cup.name = "cup"
cup.data.materials.append(mat("cup", (0.62, 0.60, 0.56), 0.35))

bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.17, vertices=12)
pen = bpy.context.object; pen.name = "pen"
pen.data.materials.append(mat("pen", (0.55, 0.38, 0.10), 0.4))

place(marble, -0.6, 0.0, 0.085)
place(book, 0.80, 0.05, 0.035, 0.18)
place(cup, -0.62, 0.52, 0.08, 0.4)
place(pen, -0.85, 0.26, 0.008, 0.9)
pen.rotation_euler = (math.radians(90), 0, 0.9)

ld = bpy.data.lights.new("key", "AREA"); ld.energy = 220; ld.size = 1.6
ld.color = (1.0, 0.86, 0.66)
key = bpy.data.objects.new("key", ld); key.location = (-2.4, -1.1, 1.7)
key.rotation_euler = (math.radians(58), 0, math.radians(-52))
sc.collection.objects.link(key)

fd = bpy.data.lights.new("fill", "AREA"); fd.energy = 25; fd.size = 2.0
fd.color = (0.55, 0.66, 0.9)
fill = bpy.data.objects.new("fill", fd); fill.location = (2.6, -1.4, 1.4)
fill.rotation_euler = (math.radians(66), 0, math.radians(62))
sc.collection.objects.link(fill)

cd = bpy.data.cameras.new("cam"); cd.lens = 31; cd.sensor_width = 36
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam)
cam.location = (0.05, -1.45, 0.30)
cam.rotation_euler = (Vector((-0.05, 0.05, 0.09)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

cd.dof.use_dof = True
cd.dof.focus_object = marble
cd.dof.aperture_fstop = 2.0


def ease_out(t):
    return 1 - (1 - t) ** 2.2


X0, X1 = -0.6, 0.53
for i in range(1, N_FRAMES + 1):
    t = (i - 1) / max(1, N_FRAMES - 1)
    x = X0 + (X1 - X0) * ease_out(t)
    marble.location = (x, 0.0, 0.085)
    marble.keyframe_insert("location", frame=i)
    marble.rotation_euler = (0, 0, -(x - X0) / 0.085)
    marble.keyframe_insert("rotation_euler", frame=i)

print("scene ready: %d frames, %dx%d @%dfps" % (N_FRAMES, W, H, FPS))
