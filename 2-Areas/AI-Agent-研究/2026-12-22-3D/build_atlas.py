from pathlib import Path
import base64,re,html
src=next(Path().glob('2026-12-22 - 第二轮*.md'))
sections=re.split(r'^## \d　',src.read_text(encoding='utf-8-sig'),flags=re.M)[1:]
def fmt(s):
 s=html.escape(s).replace('[[','').replace(']]','')
 s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<a target="_blank" rel="noopener" href="\2">\1 ↗</a>',s)
 return re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
def img(k):return 'data:image/png;base64,'+base64.b64encode(Path('2026-12-22_png_R2'+k+'.png').read_bytes()).decode()
def pic(k,n):return f'<figure><button class="zoom" aria-label="放大 {n}"><img src="{img(k)}" alt="{n}"></button><figcaption>{n}</figcaption></figure>'
def chart(title,rows,unit):
 m=max(x[1] for x in rows)
 return '<div class="chart"><b>'+title+'</b>'+''.join(f'<div class="bar"><span>{n}</span><div><i style="width:{v/m*100}%"></i></div><em>{v} {unit}</em></div>' for n,v in rows)+'</div>'
def table(lines):
 rows=[x.strip('|').split('|') for x in lines]
 if any('![[' in x for x in lines):return ''
 h=rows[0]
 return '<div class="tbl"><table><thead><tr>'+''.join('<th>'+fmt(t)+'</th>' for t in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td data-label="{h[i]}">{fmt(t)}</td>' for i,t in enumerate(row))+'</tr>' for row in rows[2:])+'</tbody></table></div>'
def content(s):
 out=''
 for block in re.split(r'\n\s*\n',s.strip()):
  if block.startswith('|'):out+=table(block.splitlines())
  elif not block.startswith('![['):out+='<p>'+fmt(block)+'</p>'
 return out
names=['实时 3D','渲染','建模','AI 与 Token','待测清单','证据']
nav=''.join(f'<a href="#s{i}">{n}</a>' for i,n in enumerate(names,1))
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>三维引擎评测图鉴 · 第二轮</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f6f1;color:#17282d;font:16px/1.75 "Microsoft YaHei","PingFang SC",sans-serif;--red:#b53a22;--ink:#14262d;--line:#d8dcd6}main,header,nav>div{width:min(1160px,92%);margin:auto}a{color:inherit;text-decoration:none}button,input,select{font:inherit;color:inherit}button,select{cursor:pointer}button{border:0;background:none;padding:0}nav{position:sticky;top:0;background:#fffef9fa;z-index:5;border-bottom:1px solid var(--line)}nav>div,nav span,.head,.tools,summary{display:flex;align-items:center;justify-content:space-between;gap:20px}nav>div{min-height:64px}nav span{font-size:14px;white-space:nowrap;overflow:auto}nav a:hover,nav a.on,td a:hover{color:var(--red)}.brand{font:bold 17px Consolas;letter-spacing:1px;white-space:nowrap}.brand:before{content:'◈';color:var(--red);font-size:23px;margin-right:9px}header{background:var(--ink);color:white;display:grid;grid-template-columns:54% 46%;margin-top:26px;position:relative;overflow:hidden;border-radius:6px}header>div{padding:clamp(25px,4vw,62px);align-self:center;z-index:1}header img{width:100%;height:100%;object-fit:cover;position:absolute;inset:0}header aside{position:relative;min-height:415px}aside:after{content:'';position:absolute;inset:0;background:linear-gradient(90deg,var(--ink),transparent 27%)}small,.num,.bar em,figcaption{font:14px/1.5 Consolas,"Microsoft YaHei",sans-serif}small{letter-spacing:2px;color:#ffae86}h1,h2{line-height:1.2;font-family:Georgia,"Songti SC","SimSun",serif}h1{font-size:clamp(30px,3.78vw,57px);margin:20px 0}header p{color:#d0dcdf;max-width:450px}header footer{color:#b5c8ce;font-size:13px;margin-top:26px}aside span{position:absolute;bottom:12px;right:14px;font:12px Consolas;background:#102027ce;color:white;z-index:1;padding:5px 10px}.picks,.gallery,.duo{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.picks{margin:24px 0 44px}.picks a{border-top:3px solid var(--ink);padding:14px 8px;display:grid;font-size:15px}.picks a:hover{border-color:var(--red)}.picks b{font:600 25px Georgia;margin:5px 0}.num{color:var(--red);font-weight:bold;letter-spacing:1px}.tools{flex-wrap:wrap}input[type=search],select,.print{border:1px solid #bac6c3;border-radius:5px;background:white;padding:7px 12px;font-size:14px}.print{margin-left:auto}section{scroll-margin-top:78px;margin:40px 0 64px;border-top:1px solid #abb6b4;padding-top:20px}h2{font-size:clamp(26px,3vw,38px);margin:9px 0 16px}section>p{color:#43555a;margin:18px 0}strong{color:var(--ink)}.lead{font-size:18px;color:#263f46!important;max-width:920px}.tbl{margin:24px 0}table{width:100%;border-collapse:collapse;background:white;font-size:14px;line-height:1.7;font-variant-numeric:tabular-nums}td,th{padding:15px 16px;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:#1b333b;color:white;font-weight:500}td{border-bottom:1px solid var(--line)}td:first-child{font-weight:bold;width:19%}td a{color:#06665d;font-weight:bold}tr:nth-child(even){background:#f0f3ef}tbody tr:hover{background:#fff1df}#s1 td:nth-child(2),#s1 td:nth-child(3){width:14%}#s5 td:first-child{width:11%}#s5 td:nth-child(2){width:23%}figure{margin:0;min-width:0}.zoom{width:100%;position:relative;display:block;cursor:zoom-in}.zoom:after{content:'⤢';position:absolute;right:9px;top:9px;background:#13262dc9;color:white;width:28px;border-radius:50%}img{width:100%;display:block}figcaption{padding:9px 0;color:#465d63}.gallery{margin:20px 0}.duo{grid-template-columns:1fr 1fr;align-items:center}.chart{background:#fff;padding:24px;border:1px solid var(--line);margin:20px 0}.bar{display:grid;grid-template-columns:110px 1fr 85px;align-items:center;gap:12px;margin-top:13px;font-size:14px}.bar div{background:#edf0ec}.bar i{display:block;height:13px;background:#216d69}.bar:first-of-type i{background:#c5472d}.bar em{text-align:right;font-weight:bold}.compare{background:#192b33;padding:20px;color:white}.frame{position:relative;max-width:560px;margin:auto}.frame img+img{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}.frame i{position:absolute;top:0;bottom:0;left:50%;width:2px;background:white}.compare input{width:100%;accent-color:#e85d39}.compare .tools{margin-bottom:12px}.compare select{color:#13262d;max-width:100%}dialog{background:#102027;color:white;padding:14px;border:none;max-width:95vw}dialog::backdrop{background:#091416da}dialog img{max-height:80vh;object-fit:contain}dialog button{padding:5px 12px}details{margin:16px 0}summary{cursor:pointer;padding:12px 18px;background:#e5ece7}summary:after{content:'＋'}details[open] summary:after{content:'−'}[hidden]{display:none!important}
@media(max-width:790px){nav>div{display:block;padding:5px 0}nav span{padding:5px 0;justify-content:flex-start;gap:17px}.brand{font-size:14px}header,.duo,.gallery,.picks{grid-template-columns:1fr}header aside{min-height:0;aspect-ratio:1}aside:after{background:linear-gradient(var(--ink),transparent 16%)}h1{font-size:clamp(24px,8.7vw,45px)}header>div{padding:23px 20px 5px}header{margin-top:12px}header footer{font-size:11px}.picks{gap:0;margin-bottom:18px}.picks a{border-width:1px;padding:12px 0}.picks b{font-size:21px}.tools{gap:8px}.print{display:none}input[type=search]{width:100%}section{scroll-margin-top:95px;margin:24px 0 38px}table,tbody,tr,td{display:block}table{background:transparent}thead{display:none}tr{margin-bottom:15px;background:white!important}td,td:first-child,#s1 td:nth-child(n),#s5 td:nth-child(n){width:100%;padding:9px 13px}td:before{content:attr(data-label);display:block;color:#5e6c70;font-size:12px;font-weight:400}td:first-child,td:first-child a{background:var(--ink);color:white;font-size:16px}td:first-child:before{display:none}.bar{grid-template-columns:85px 1fr 66px;gap:6px}.chart,.compare{padding:14px}.gallery{gap:8px}.compare select{font-size:13px;padding:6px}body{font-size:15px}}
@media print{nav,.tools,.compare,.zoom:after,dialog{display:none!important}body{background:white;font-size:11pt;print-color-adjust:exact}section{break-before:page}tr,figure,.chart,header{break-inside:avoid}td,th{padding:6px;font-size:10pt}details>*{display:block!important}summary{display:none}header{margin-top:0}}
</style><body id="top"><nav><div><a class="brand" href="#top">3D / LAB</a><span>"""+nav+"""</span></div></nav>
<header><div><small>ENGINE REVIEW　 /　 02</small><h1>三维引擎评测图鉴</h1><p>用一盏灯笼看实时性能和光影，用一件四孔法兰验证建模精度。再从一次改孔操作，拆开看 AI 调用成本。</p><footer>2026.12.22　 ·　 i7-10610U　 /　 16 GB　 /　 Intel UHD</footer></div><aside><img alt="灯笼与玻璃球" src=\""""+img('Denoise64')+'''"><span>CYCLES　/　64 SPP　/　24.60 s</span></aside></header>
<main><div class="picks"><a href="#s1"><span class="num">01　网页展示 ↘</span><b>Three.js</b>25 盏灯同屏，单帧中位 8.9 毫秒。</a><a href="#s2"><span class="num">02　静态出图 ↘</span><b>Blender Cycles</b>玻璃与金属可辨，降噪后暗部更干净。</a><a href="#s3"><span class="num">03　精确建模 ↘</span><b>Sculta + CadQuery</b>用短指令生成零件，回读 STEP 核对孔径。</a></div>
<div class="tools"><strong>查找评测数据</strong><input type="search" placeholder="筛选表格，如玻璃、Godot、STEP" size="32" aria-label="筛选所有表格"><span id="count" aria-live="polite"></span><button class="print" onclick="document.querySelector(`input`).value=``;document.querySelector(`input`).oninput();window.print()">打印 / 存为 PDF</button></div>'''
opts={'Cycles64':'Cycles · 64','Mitsuba64':'Mitsuba · 64','EEVEE16':'EEVEE · 16','Cycles16':'Cycles · 16','Mitsuba16':'Mitsuba · 16'}
def sel(v):return '<select aria-label="选择对照图">'+''.join(f'<option value="{k}" {"selected" if k==v else ""}>{n}</option>' for k,n in opts.items())+'</select>'
compare='<div class="compare"><div class="tools">'+sel('Cycles64')+sel('Mitsuba64')+'</div><div class="frame"><img alt="右侧样图"><img alt="左侧样图"><i></i></div><input type="range" min="0" max="100" value="50" aria-label="拖动比较左右样图">拖动滑块对比同一位置。注意右下角玻璃球和灯罩高光。</div>'
extras=[
chart('25 盏灯 · 单帧中位耗时，越短越快',[('Three.js',8.9),('Godot',9.91),('Babylon.js',11.1)],'ms')+'<div class="gallery">'+''.join(pic('Grid'+k,n) for k,n in [('Three','Three.js'),('Babylon','Babylon.js'),('Godot','Godot')])+'</div>',
'<div class="duo">'+compare+'<div>'+chart('CPU 路径追踪 · 64 采样',[('Mitsuba',17.21),('Cycles',21.58)],'s')+'<p>看速度，Mitsuba 本次先完成。看玻璃和暗部，Cycles 的效果更均衡。EEVEE 在当前设置下把玻璃球画成了实心灰球。</p><p>三款引擎灯光和材质实现不同。滑块用于观察视觉差异，不代表相同画质下的速度对比。</p></div></div>',
'<div class="duo">'+pic('flange','四孔法兰 · Sculta 正交视图与轴测图')+'<div><h2>同一零件，两种精度</h2><p>96 段圆环的网格外轮廓，最大径向偏差约 0.032 毫米。STEP 文件保留解析圆柱，回读四孔法兰时识别出 4 个半径 2.5 毫米的小孔。</p><strong>展示用 GLB，尺寸校验用 STEP。</strong></div></div>',
chart('生成同一圆环 · 核心表达式长度',[('Sculta 原语',14),('CadQuery',21),('Sculta 布尔',25),('Manifold',33),('JSCAD',41)],'token'),
'','']
for i,s in enumerate(sections):
 title,rest=s.split('\n',1)
 page+=f'<section id="s{i+1}"><div class="num">0{i+1}　/　06</div><h2>{title}</h2>'+extras[i]+content(rest)
 if i==0:page+='<details><summary>查看 Bevy 交互验证与单灯场景</summary><div class="duo">'+pic('Active1','Bevy · 8 步视差映射')+pic('Godot','Godot · 单灯')+'</div></details>'
 if i==1:page+='<div class="gallery">'+''.join(pic(k,n) for k,n in opts.items())+pic('LuxFinal','LuxCore · 曝光校准后')+pic('Denoise64','Cycles · 降噪展示版，球位置有调整')+'</div>'
 page+='</section>'
page+='''<a href="#top">↑ 返回选型摘要</a><p>第二轮本机评测　 /　 2026.12.22</p></main>
<dialog><div class="head"><span></span><button>关闭 ×</button></div><img alt="大图"></dialog>
<script>
const all=s=>[...document.querySelectorAll(s)],one=s=>document.querySelector(s)
const d=one('dialog')
all('.zoom').forEach(b=>b.onclick=()=>{d.querySelector('img').src=b.firstChild.src;d.querySelector('span').textContent=b.firstChild.alt;d.showModal()})
d.onclick=()=>d.close()
const a=all('.frame img'),r=one('[type=range]')
all('select').forEach((s,i)=>{s.onchange=()=>a[1-i].src=all('#s2 .gallery img')[s.selectedIndex].src;s.onchange()})
r.oninput=()=>{a[1].style.clipPath='inset(0 '+(100-r.value)+'% 0 0)';one('.frame i').style.left=r.value+'%'}
const search=one('[type=search]')
search.oninput=()=>{const q=search.value.trim().toLowerCase();let n=0,first
all('tbody tr').forEach(t=>{t.hidden=!t.textContent.toLowerCase().includes(q);if(!t.hidden){n++;first??=t.closest('section')}})
all('.tbl').forEach(t=>t.hidden=!t.querySelector('tbody tr:not([hidden])'))
one('#count').innerHTML=q?(n?'<a href="#'+first.id+'">'+n+' 条匹配 · 查看 ↓</a>':'无匹配，清空搜索可恢复'):'全部表格'
}
search.oninput()
window.addEventListener('scroll',()=>{const s=all('section').filter(e=>e.getBoundingClientRect().top<145).pop();all('nav span a').forEach(a=>a.classList.toggle('on',s&&a.hash==='#'+s.id))})
</script></body></html>'''
f=Path('2026-12-22_html_三维引擎评测图鉴.html')
f.write_text(page,encoding='utf8')
f.with_suffix('.md').write_text(f"""---
type: document-metadata
file_type: html
file_path: 2-Areas/AI-Agent-研究/2026-12-22-3D/{f.name}
source: "{src.name}"
uploaded_date: 2026-12-22
title: 三维引擎评测图鉴
size_bytes: {f.stat().st_size}
tags: [3D, benchmark, HTML]
---
[用浏览器打开交互图鉴]({f.name}) · [[{src.stem}]]
""",encoding='utf8')
print(len(page),page.count('<table>'))
