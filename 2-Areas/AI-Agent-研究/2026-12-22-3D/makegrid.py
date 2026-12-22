from pathlib import Path
s=Path('wide.cjs').read_text().replace('R2','R2Grid').replace("mesh=require('./mesh.json')","source=require('./mesh.json'),mesh=[source.at(-1)]")
s=s.replace("const med=", """for(let x=-2;x<=2;x++)for(let z=-2;z<=2;z++)for(let [c,p,f] of source.slice(0,-1)){
 mesh.push([c,p.map(([a,b,h])=>[a*.18+x*.57,b*.18,Math.min(h,1.7)*.18+z*.71-.34]),f])
}
console.log(mesh.length,mesh.reduce((n,o)=>n+o[2].length,0))
const med=""")
Path('grid.cjs').write_text(s)
