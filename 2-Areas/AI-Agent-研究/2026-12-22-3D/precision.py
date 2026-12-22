import math,time,statistics,sys,json,glob
from pathlib import Path
timer=time.perf_counter
if sys.argv[1]=='cad':
 import cadquery as cq; from OCP.BRepAdaptor import BRepAdaptor_Surface
 for r in [45,46]:
  times=[]
  for _ in range(11):
   t=timer()
   ring=cq.Workplane("XY").circle(60).circle(r).extrude(20)
   v=ring.val().Volume()
   times.append((timer()-t)*1000)
  print('cq',r,v,statistics.median(times[1:]),ring.val().isValid())
  ring.val().exportStep('2026-12-22_step_R2cq%d.step'%r)
 for path in glob.glob('*R2*.step'):
  a=cq.importers.importStep(path).val()
  print(path,a.isValid(),a.Volume(),a.BoundingBox().xlen,sorted(list(round(BRepAdaptor_Surface(f.wrapped).Cylinder().Radius(),9) for f in a.Faces() if f.geomType()=='CYLINDER')))
 quit()
import manifold3d as m,tiktoken,numpy as np
from PIL import Image
M=m.Manifold
for n in [32,96,384]:
 times=[]
 for _ in range(11):
  t=timer()
  ring=M.cylinder(20,60,quality=n)-M.cylinder(40,45,quality=n).translate((0,0,-10))
  v=ring.volume()
  times.append((timer()-t)*1000)
 print(n,statistics.median(times[1:]),v,100*(1-v/(31500*math.pi)),60*(1-math.cos(math.pi/n)),ring.num_tri())
for path in glob.glob('*R2*.png'):
 a=np.array(Image.open(path).convert('RGB'))
 print(path,a.shape,a.std().round(2),a.mean().round(2))
for k in ['Cycles','Mitsuba']:
 a,b=[np.array(Image.open('2026-12-22_png_R2'+k+str(n)+'.png').convert('RGB'),float) for n in [16,64]]
 print(k,'MAE',np.abs(a-b).mean(),'floor std',a[560:600,40:80].mean(2).std(),b[560:600,40:80].mean(2).std())
enc=tiktoken.get_encoding('o200k_base')
def count(s):return len(enc.encode(s))
for s in ['ring = cyl(60,20,segs=96) | cut(cyl(45,40,segs=96))','ring=cq.Workplane("XY").circle(60).circle(45).extrude(20)','ring=M.cylinder(20,60,quality=96)-M.cylinder(40,45,quality=96).translate((0,0,-10))','const ring=j.booleans.subtract(j.primitives.cylinder({radius:60,height:20,segments:96}),j.primitives.cylinder({radius:45,height:40,segments:96}))','{"outer":60,"inner":45,"height":20}','{"inner":46}']:
 print(count(s),s)
for f in ['wide.cjs','studio.py','gbench.gd','scR2.log','scMcp.json','mesh.json']:
 if Path(f).exists():print(f,count(Path(f).read_text(encoding='utf8')))
