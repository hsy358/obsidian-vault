import * as THREE from 'three';

// 1. 建场景、相机和渲染器
const canvas = document.querySelector('#view');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 100);
camera.position.set(0, 0.65, 6);
camera.lookAt(0, -0.15, 0);
const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));

// 2. 组合球体、圆柱和细线，得到一盏灯笼
const lamp = new THREE.Group();
scene.add(lamp);
function part(shape, material, y) {
  const object = new THREE.Mesh(shape, material);
  object.position.y = y;
  lamp.add(object);
  return object;
}
const red = new THREE.MeshStandardMaterial({color:0xef321b, roughness:0.48});
const gold = new THREE.MeshStandardMaterial({color:0xffbd54, metalness:0.42});
const shade = part(new THREE.SphereGeometry(1, 64, 40), red, 0);
for (const y of [0.98, -0.98]) {
  part(new THREE.CylinderGeometry(0.39, 0.39, 0.17, 48), gold, y);
}
part(new THREE.CylinderGeometry(0.018,0.018,2), gold, 2);
part(new THREE.SphereGeometry(0.09), gold, -1.15);
part(new THREE.CylinderGeometry(0.045,0.11,0.42,32), red, -1.43);
for(let i=0; i<16; i++){
  const points=[];
  for(let j=0;j<=32;j++){
    const a=0.36+j*(Math.PI-0.72)/32;
    points.push(new THREE.Vector3(1.002*Math.sin(a),Math.cos(a),0));
  }
  const rib = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points),40,0.008,6),gold);
  rib.rotation.y=i*Math.PI/8;
  shade.add(rib);
}

// 3. 加灯光
scene.add(new THREE.HemisphereLight(0xfff4df,0x76605a,1.6));
const light = new THREE.DirectionalLight(0xfff3dd,3);
light.position.set(-3,4,5);
scene.add(light);

// 4. 改参数后重新绘制
const paint = document.querySelector('#color');
const size = document.querySelector('#width');
function draw(){
  red.color.set(paint.value);
  shade.scale.set(size.value/100,1,size.value/100);
  renderer.render(scene,camera);
}
paint.oninput = size.oninput = draw;
canvas.onpointerdown = e => canvas.setPointerCapture(e.pointerId);
canvas.onpointermove = e => {
  if(canvas.hasPointerCapture(e.pointerId)){lamp.rotation.y+=e.movementX*0.012;draw();}
};
document.querySelector('#reset').onclick = () => {
  paint.value=paint.defaultValue; size.value=size.defaultValue; lamp.rotation.y=0; draw();
};
function resize(){
  camera.aspect=canvas.clientWidth/canvas.clientHeight;
  camera.position.z=Math.max(6,4.6/camera.aspect);
  camera.lookAt(0,-0.15,0);
  camera.updateProjectionMatrix();
  renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
  draw();
}
window.onresize=resize;
resize();

