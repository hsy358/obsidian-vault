import bpy,bmesh,time,statistics
bpy.ops.wm.read_factory_settings(use_empty=True)
o=bpy.data.objects.new('ring',bpy.data.meshes.new('base'))
bpy.context.collection.objects.link(o)
g=bpy.data.node_groups.new('ring','GeometryNodeTree')
o.modifiers.new('ring','NODES').node_group=g
g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
out=g.nodes.new('NodeGroupOutput')
cut=g.nodes.new('GeometryNodeMeshBoolean')
cut.operation='DIFFERENCE'
g.links.new(cut.outputs[0],out.inputs[0])
for i in range(2):
 c=g.nodes.new('GeometryNodeMeshCylinder')
 c.inputs['Vertices'].default_value=96
 c.inputs['Radius'].default_value=[60,45][i]
 c.inputs['Depth'].default_value=[20,40][i]
 g.links.new(c.outputs[0],cut.inputs[i])
ts=[]
for i in range(12):
 t=time.perf_counter()
 c.inputs['Radius'].default_value=45+i%2
 mesh=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 b=bmesh.new();b.from_mesh(mesh);vol=b.calc_volume()
 ts.append((time.perf_counter()-t)*1000)
 if i>=10: print(i,vol,len(b.faces),all(e.is_manifold for e in b.edges))
 b.free()
print(statistics.median(ts[2:]))
