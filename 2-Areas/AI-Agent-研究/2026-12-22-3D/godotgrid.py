import json
s=json.load(open('mesh.json'))
a=[s[-1]]
for i in range(-2,3):
 for j in range(-2,3):
  for c,p,f in s[:-1]:
   a.append([c,[[x*.18+i*.57,y*.18,min(z,1.7)*.18+j*.71-.34] for x,y,z in p],f])
json.dump(a,open('D:/Obsidian/EngineLab-20261222/grid.json','w'))
