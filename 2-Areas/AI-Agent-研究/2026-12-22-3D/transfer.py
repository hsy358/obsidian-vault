import bpy,bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=__import__('os').path.abspath('2026-12-22_glb_R2flange.glb'))
for o in bpy.context.scene.objects:
 if o.type=='MESH':
  b=bmesh.new();b.from_mesh(o.data)
  print(o.name,list(o.dimensions),len(b.faces),b.calc_volume()*1e9)
