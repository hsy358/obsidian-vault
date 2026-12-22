extends SceneTree
func _initialize():
 run.call_deferred()
func run():
 var scene=Node3D.new()
 root.add_child(scene)
 var cam=Camera3D.new()
 scene.add_child(cam)
 cam.fov=32
 var parts=JSON.parse_string(FileAccess.get_file_as_string("D:/Obsidian/EngineLab-20261222/grid.json"))
 for part in parts:
  var st=SurfaceTool.new()
  st.begin(Mesh.PRIMITIVE_TRIANGLES)
  for tri in part[2]:
   for k in [0,2,1]:
    var q=part[1][tri[k]]
    st.add_vertex(Vector3(q[0],q[2],-q[1]))
  st.generate_normals()
  var o=MeshInstance3D.new()
  o.mesh=st.commit()
  var mat=StandardMaterial3D.new()
  mat.albedo_color=Color.from_string("#"+part[0],Color.WHITE)
  mat.cull_mode=BaseMaterial3D.CULL_DISABLED
  o.material_override=mat
  scene.add_child(o)
 for pos in [Vector3(-3,4,4),Vector3(2,3,-1),Vector3(3,-1,3)]:
  var l=OmniLight3D.new()
  scene.add_child(l)
  l.position=pos
  l.omni_range=12
  l.light_energy=5
 var times=[]
 for i in range(-15,90):
  var t=Time.get_ticks_usec()
  cam.position=Vector3(3+.01*i,1.45,6)
  cam.look_at(Vector3(0,-.34,0))
  await RenderingServer.frame_post_draw
  if i==0:
   root.get_texture().get_image().save_png("2026-12-22_png_R2GridGodot.png")
  if i>=0:times.append((Time.get_ticks_usec()-t)/1000.)
 times.sort()
 print("meshes ",parts.size()," p50 ",times[45]," p95 ",times[85]," ",root.size)
 quit()
