const j=require('@jscad/modeling'),fs=require('fs'),source=require('./mesh.json'),mesh=[source.at(-1)]
for(let x=-2;x<=2;x++)for(let z=-2;z<=2;z++)for(let [c,p,f] of source.slice(0,-1)){
 mesh.push([c,p.map(([a,b,h])=>[a*.18+x*.57,b*.18,Math.min(h,1.7)*.18+z*.71-.34]),f])
}
console.log(mesh.length,mesh.reduce((n,o)=>n+o[2].length,0))
const med=a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)]
let times=[],v
for(let i=0;i<11;i++){
 let t=performance.now(),c=(radius,height)=>j.primitives.cylinder({radius,height,segments:96})
 v=j.measurements.measureVolume(j.booleans.subtract(c(.6,.2),c(.45,.4)))
 if(i)times.push(performance.now()-t)
}
console.log('JSCAD',med(times),v)
;(async()=>{
let browser=await require('playwright-core').chromium.launch({channel:'chrome',headless:true})
try{
for(let three of [true,false]){
let page=await browser.newPage()
if(three){
let core=await page.evaluate(s=>URL.createObjectURL(new Blob([s],{type:'text/javascript'})),fs.readFileSync('D:/Obsidian/EngineLab-20261222/node_modules/three/build/three.core.js','utf8'))
await page.evaluate(async s=>window.T=await import(URL.createObjectURL(new Blob([s],{type:'text/javascript'}))).then(m=>{window.lib=m;return true}),fs.readFileSync('D:/Obsidian/EngineLab-20261222/node_modules/three/build/three.module.js','utf8').replaceAll('./three.core.js',core))
}else await page.addScriptTag({path:'D:/Obsidian/EngineLab-20261222/node_modules/babylonjs/babylon.js'})
let [gpu,ts,png]=await page.evaluate(({three,mesh})=>{
let canvas=document.createElement('canvas');canvas.width=1280;canvas.height=720;document.body.append(canvas)
let draw,gl=canvas.getContext('webgl2',{antialias:true,preserveDrawingBuffer:true})
let lights=[[[-3,-4,4],700],[[2,1,3],450],[[3,-3,-1],170]]
if(three){
let T=lib,r=new T.WebGLRenderer({canvas,context:gl}),s=new T.Scene(),c=new T.PerspectiveCamera(32,1280/720,.1,100)
c.position.set(3,-6,1.45);c.up.set(0,0,1);c.lookAt(0,0,-.34)
for(let [hex,p,f] of mesh){
let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p.flat(),3));g.setIndex(f.flat());g.computeVertexNormals();s.add(new T.Mesh(g,new T.MeshLambertMaterial({color:parseInt(hex,16),flatShading:p.length===384,side:T.DoubleSide})))}
for(let [pos,e] of lights){let l=new T.PointLight(0xffffff,e/(4*Math.PI));l.position.set(...pos);s.add(l)}
draw=i=>{c.position.x=3+.01*i;c.lookAt(0,0,-.34);r.render(s,c)}
}else{
let B=BABYLON,V=B.Vector3,r=new B.Engine(gl,true),s=new B.Scene(r);s.useRightHandedSystem=true
let c=new B.FreeCamera('c',new V(3,-6,1.45),s);c.upVector=new V(0,0,1);c.fov=32*Math.PI/180
for(let [hex,p,f] of mesh){
let m=new B.Mesh(hex,s),d=new B.VertexData();d.positions=p.flat();d.indices=f.flat();d.normals=[];B.VertexData.ComputeNormals(d.positions,d.indices,d.normals,{useRightHandedSystem:true});d.applyToMesh(m)
let mat=m.material=new B.StandardMaterial(hex,s);mat.diffuseColor=B.Color3.FromHexString('#'+hex);mat.specularColor=B.Color3.Black();mat.backFaceCulling=false;if(p.length===384)m.convertToFlatShadedMesh()}
for(let [pos,e] of lights){let l=new B.PointLight('l',new V(...pos),s);l.intensity=e/750}
draw=i=>{c.position.x=3+.01*i;c.setTarget(new V(0,0,-.34));s.render()}
}
let ext=gl.getExtension('WEBGL_debug_renderer_info'),a=[]
return (async()=>{for(let i=-6;i<90;i++){if(i<0)await new Promise(r=>setTimeout(r,150));let t=performance.now();draw(i);gl.readPixels(240,240,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));if(i>=0)a.push(performance.now()-t)}
draw(0);return [ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),a,canvas.toDataURL()]})()
},{three,mesh})
console.log(three,gpu,med(ts),ts[85],JSON.stringify(ts));fs.writeFileSync('2026-12-22_png_R2Grid'+(three?'Three':'Babylon')+'.png',Buffer.from(png.split(',')[1],'base64'));await page.close()
}
}finally{await browser.close()}
})()
