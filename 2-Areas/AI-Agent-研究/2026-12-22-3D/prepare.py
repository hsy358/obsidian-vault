from pathlib import Path
s=Path('lamp.py').read_text()
s=s.replace('2026-12-22_png_', '2026-12-22_png_R2').replace('480','640').replace('max_depth=5','max_depth=9').replace('max_bounces=4','max_bounces=8')
s=s.replace(' mesh=mi.Mesh',""" if c=='da933f':prop['bsdf']=mi.load_dict(dict(type='roughconductor',material='Au',alpha=.16))
  if c=='c52115':prop['bsdf']=mi.load_dict(dict(type='roughplastic',alpha=.16,diffuse_reflectance=dict(type='rgb',value=rgb(c))))
  mesh=mi.Mesh""")
s=s.replace(" scene=mi.load_dict", """ d['ball']=dict(type='sphere',center=[1.45,-.35,-1.54],radius=.46,bsdf=dict(type='dielectric',int_ior=1.5))
 d['sky']=dict(type='constant',radiance=.14)
 scene=mi.load_dict""")
s=s.replace("  mat.node_tree.links", """  if c in ['da933f','c52115']:
   bs=nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=rgb(c)+[1];bs.inputs['Metallic'].default_value=float(c=='da933f');bs.inputs['Roughness'].default_value=.3
  mat.node_tree.links""")
s=s.replace(' for pos,e in lights:',""" sc.world=bpy.data.worlds.new('sky');sc.world.color=(.14,.14,.14)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=.46,location=(1.45,-.35,-1.54))
 bpy.ops.object.shade_smooth()
 mat=bpy.data.materials.new('glass');mat.use_nodes=True
 bs=mat.node_tree.nodes.new('ShaderNodeBsdfGlass');bs.inputs['IOR'].default_value=1.5;bs.inputs['Roughness'].default_value=0
 mat.node_tree.links.new(bs.outputs[0],mat.node_tree.nodes.get('Material Output').inputs[0]);bpy.context.object.data.materials.append(mat)
 for pos,e in lights:""")
s=s.replace('spp=64','spp=int(sys.argv[2])').replace('samples=64','samples=int(sys.argv[2])').replace(".png'", "'+sys.argv[2]+'.png'")
Path('studio.py').write_text(s)
b=Path('bench.cjs').read_text().replace('canvas.width=canvas.height=480','canvas.width=1280;canvas.height=720').replace('32,1,.1','32,1280/720,.1').replace('i<30','i<90').replace('ts[28]','ts[85],JSON.stringify(ts)').replace('2026-12-22_png_', '2026-12-22_png_R2')
Path('wide.cjs').write_text(b)
