import json,time,statistics,sys,math,os
from math import sin,cos,pi
now=time.perf_counter
if sys.argv[1]=='make':
 import manifold3d as m
 M=m.Manifold
 ts=[]
 for i in range(11):
  t=now()
  a=M.cylinder(.2,.6,quality=96)-M.cylinder(.4,.45,quality=96).translate((0,0,-.1))
  v=a.volume()
  ts.append(1000*(now()-t))
 print('Manifold',statistics.median(ts[1:]),v,a.num_tri(),a.status())
 parts=[]
 def add(c,p,f):
  parts.append([c,p,f])
 def ring(c,h):
  mesh=a.to_mesh()
  add(c,[[float(x),float(y),float(z)+h] for x,y,z in mesh.vert_properties],mesh.tri_verts.tolist())
 gold='da933f'
 ring(gold,.88)
 ring(gold,-1.08)
 def lathe(c,profile,n=96,flute=0):
  p=[];f=[]
  for j,(r,z) in enumerate(profile):
   for k in range(n):
    u=k*2*pi/n;d=r*(1+flute*cos(16*u))
    p.append([d*cos(u),d*sin(u),z])
    if j:
     b=j*n+k;l=j*n+(k+1)%n
     f.extend([[b-n,l-n,b],[l-n,l,b]])
  add(c,p,f)
 lathe('c52115',[(1.18*cos(i*.06),1.04*sin(i*.06)) for i in range(-18,19)],128,.026)
 for s in [-1,1]:
  for i in [12,14,16]:
   u=s*i*.06
   lathe(gold,[(1.185*cos(v),1.04*sin(v)) for v in [u-.009,u+.009]],128,.026)
 lathe('431920',[(0,-1.11),(.46,-1.11),(.46,-.99)],64)
 lathe(gold,[(0,-1.37),(.108,-1.255),(0,-1.14)])
 lathe('981220',[(0,-1.93),(.136,-1.93),(.069,-1.35),(0,-1.33)],32,.1)
 lathe('39202a',[(.028,1),(.028,5)],16)
 add('384459',[[-20,-20,-2],[20,-20,-2],[20,20,-2],[-20,20,-2]],[[0,1,2],[0,2,3]])
 json.dump(parts,open('mesh.json','w'))
 print(sum(len(f) for c,p,f in parts))
 quit()
parts=json.load(open('mesh.json'))
eye=[3,-6,1.45];target=[0,0,-.34]
lights=[([-3,-4,4],700),([2,1,3],450),([3,-3,-1],170)]
def rgb(c):return [(b/255)**2.2 for b in bytes.fromhex(c)]
if sys.argv[1]=='mi':
 import mitsuba as mi,numpy as np
 mi.set_variant('scalar_rgb')
 T=mi.ScalarTransform4f
 d=dict(type='scene',integrator=dict(type='path',max_depth=9),sensor=dict(type='perspective',fov=32,to_world=T.look_at(origin=eye,target=target,up=[0,0,1]),film=dict(type='hdrfilm',width=640,height=640)))
 for i,(pos,e) in enumerate(lights):d['l'+str(i)]=dict(type='point',position=pos,intensity=e/(4*pi))
 for i,(c,p,f) in enumerate(parts):
  prop=mi.Properties()
  prop['bsdf']=mi.load_dict(dict(type='diffuse',reflectance=dict(type='rgb',value=rgb(c))))
  if c=='da933f':prop['bsdf']=mi.load_dict(dict(type='roughconductor',material='Au',alpha=.16))
  if c=='c52115':prop['bsdf']=mi.load_dict(dict(type='roughplastic',alpha=.16,diffuse_reflectance=dict(type='rgb',value=rgb(c))))
  mesh=mi.Mesh(str(i),len(p),len(f),prop,has_vertex_normals=False)
  par=mi.traverse(mesh);par['vertex_positions']=np.array(p,dtype='f').flatten();par['faces']=np.array(f,dtype='uint32').flatten();par.update()
  d['m'+str(i)]=mesh
 d['ball']=dict(type='sphere',center=[1.45,-.35,-1.54],radius=.46,bsdf=dict(type='dielectric',int_ior=1.5))
 d['sky']=dict(type='constant',radiance=.14)
 scene=mi.load_dict(d)
 t=now();im=mi.render(scene,spp=int(sys.argv[2]));print('mitsuba',now()-t)
 mi.util.write_bitmap('2026-12-22_png_R2Mitsuba'+sys.argv[2]+'.png',im,write_async=False)
else:
 import bpy,mathutils
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=int(sys.argv[2]);sc.cycles.max_bounces=8;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False
 sc.render.resolution_x=sc.render.resolution_y=640;sc.render.resolution_percentage=100
 sc.view_settings.view_transform='Standard'
 for c,p,f in parts:
  b=bpy.data.meshes.new(c);b.from_pydata(p,[],f);b.update()
  o=bpy.data.objects.new(c,b);sc.collection.objects.link(o)
  mat=bpy.data.materials.new(c);mat.use_nodes=True
  nodes=mat.node_tree.nodes;bs=nodes.new('ShaderNodeBsdfDiffuse');bs.inputs[0].default_value=rgb(c)+[1]
  if c in ['da933f','c52115']:
   bs=nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=rgb(c)+[1];bs.inputs['Metallic'].default_value=float(c=='da933f');bs.inputs['Roughness'].default_value=.3
  mat.node_tree.links.new(bs.outputs[0],nodes.get('Material Output').inputs[0]);b.materials.append(mat)
 sc.world=bpy.data.worlds.new('sky');sc.world.color=(.14,.14,.14)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=.46,location=(1.45,-.35,-1.54))
 bpy.ops.object.shade_smooth()
 mat=bpy.data.materials.new('glass');mat.use_nodes=True
 bs=mat.node_tree.nodes.new('ShaderNodeBsdfGlass');bs.inputs['IOR'].default_value=1.5;bs.inputs['Roughness'].default_value=0
 mat.node_tree.links.new(bs.outputs[0],mat.node_tree.nodes.get('Material Output').inputs[0]);bpy.context.object.data.materials.append(mat)
 for pos,e in lights:
  bpy.ops.object.light_add(type='POINT',location=pos);bpy.context.object.data.energy=e;bpy.context.object.data.shadow_soft_size=0
 bpy.ops.object.camera_add(location=eye);cam=sc.camera=bpy.context.object;cam.data.angle=math.radians(32)
 cam.rotation_euler=(mathutils.Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=os.path.abspath('2026-12-22_png_R2Warm'+sys.argv[2]+'.png')
 t=now();bpy.ops.render.render(write_still=True);print('EEVEE',bpy.app.version,now()-t)

 for i in range(2):
  cam.location.x+=.01
  t=now();bpy.ops.render.render(write_still=False);print('warm',i,now()-t)
