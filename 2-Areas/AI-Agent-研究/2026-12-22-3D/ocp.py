import cadquery as cq,math,time,statistics
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
def cyl(r,h,x=0,y=0,z=0):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
pts=[(52,0),(-52,0),(0,52),(0,-52)]
for api in ('OCP','CQ'):
 for n in [0,4]:
  ts=[]
  for i in range(6):
   t=time.perf_counter()
   if api=='OCP':
    s=BRepAlgoAPI_Cut(cyl(60,20),cyl(45,40,z=-10)).Shape()
    for x,y in pts[:n]:s=BRepAlgoAPI_Cut(s,cyl(2.5,40,x,y,-10)).Shape()
    props=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,props)
    v=props.Mass()
   else:
    a=cq.Workplane("XY").circle(60).circle(45).extrude(20)
    if n:a=a.faces(">Z").workplane().pushPoints(pts).hole(5)
    s=a.val().wrapped;v=a.val().Volume()
   ts.append((time.perf_counter()-t)*1000)
  print(api,n,statistics.median(ts[1:]),v,abs(v-math.pi*(31500-n*125)),BRepCheck_Analyzer(s).IsValid())
  if api=='CQ' and n:a.val().exportStep('2026-12-22_step_R2cqflange.step')
