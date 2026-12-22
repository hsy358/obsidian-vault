const fs=require('fs'),dir='D:/Obsidian/EngineLab-20261222/node_modules/three/'
let s=fs.readFileSync('ThreeDemo.template','utf8')
for(const key of ['core','module'])s=s.replace(key.toUpperCase()+'_DATA',fs.readFileSync(dir+'build/three.'+key+'.js','base64'))
fs.writeFileSync('2026-12-22_html_ThreeJS灯笼入门.html',s.replace('LICENSE_DATA',fs.readFileSync(dir+'LICENSE','utf8')))
fs.writeFileSync('ThreeDemo.js',s.split('<script type="module">')[1].split('// 以下仅用于')[0].replace('const THREE = await loadThree();',"import * as THREE from 'three';").split('\n').slice(3).join('\n'))
