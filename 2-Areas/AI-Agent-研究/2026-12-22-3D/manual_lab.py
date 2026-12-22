from pathlib import Path
import os,sys,shutil,subprocess,time,threading,queue,datetime
import tkinter as tk
from tkinter import ttk
base=Path(__file__).resolve().parent
lab=Path('D:/Obsidian/EngineLab-20261222')
root=lab/'手动验证'
testing='--test' in sys.argv
tasks=['Three.js','Babylon.js','Godot','Cycles','Mitsuba','EEVEE','LuxCore','Sculta','CadQuery + OCCT','Geometry Nodes','Manifold + JSCAD','Vork']
def run(n,grid=False,spp=16,hole=45,log=print):
 label=tasks[n]
 out=root/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'_'+label)
 out.mkdir(parents=True)
 log(str(out))
 env=dict(os.environ,NODE_PATH=str(lab/'node_modules'),PYTHONPATH=str(lab/'.deps')+';'+str(lab/'lux'),PYTHONUTF8='1',PYTHONUNBUFFERED='1')
 def copy(name):
  shutil.copy2(base/name,out/name)
 def script(name):return (base/name).read_text(encoding='utf-8-sig')
 def call(*cmd,data=None):
  log('运行  '+' '.join(map(str,cmd)))
  p=subprocess.run(list(map(str,cmd)),input=data,cwd=out,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW)
  s=p.stdout.strip()
  with (out/'run.log').open('a',encoding='utf8') as f:print(s,file=f)
  log(s[-900:])
  if p.returncode:raise RuntimeError(f'执行失败 {p.returncode}，详见 run.log')
  return s
 def py(f,*args):
  if not (out/f).exists():copy(f)
  return call(sys.executable,f,*args)
 def cli(k):return lab/'node_modules'/'.bin'/(k+'.cmd')
 if n<=6:copy('mesh.json')
 if n<2:
  src=script('grid.cjs' if grid else 'wide.cjs').replace('headless:true','headless:'+str(testing).lower()).replace('[true,false]','[true]' if n==0 else '[false]')
  src=src.replace('let page=await browser.newPage()','let page=await browser.newPage({viewport:{width:1280,height:720}})')
  src=src.replace('let draw,gl=',"""document.title=(three?'Three.js':'Babylon.js')+' | 3D LAB';
document.body.style='margin:0;background:#14262d;color:white;overflow:hidden';
canvas.style='width:100vw;height:100vh;object-fit:contain;cursor:grab;touch-action:none';
let tip=document.createElement('div');tip.style='position:fixed;top:14px;left:16px;background:#13262ede;padding:12px;font:15px Microsoft Yahei';
tip.textContent=document.title+'　·　拖动旋转　滚轮缩放　双击复位　关闭窗口结束';document.body.append(tip);
let orbit,draw,gl=""")
  src=src.replace('draw=i=>{c.position.x=3+.01*i;c.lookAt','orbit=(x,y,z)=>{c.position.set(x,y,z);c.lookAt(0,0,-.34);r.render(s,c)};draw=i=>{c.position.x=3+.01*i;c.lookAt').replace('draw=i=>{c.position.x=3+.01*i;c.setTarget','orbit=(x,y,z)=>{c.position.set(x,y,z);c.setTarget(new V(0,0,-.34));s.render()};draw=i=>{c.position.x=3+.01*i;c.setTarget')
  src=src.replace('draw(0);return [',"""draw(0);
let angle=.46365,height=.26,dist=6.94;
function show(){orbit(dist*Math.cos(height)*Math.sin(angle),-dist*Math.cos(height)*Math.cos(angle),dist*Math.sin(height)-.34)}
canvas.onpointerdown=e=>canvas.setPointerCapture(e.pointerId);
canvas.onpointermove=e=>{if(e.buttons){angle-=e.movementX*.01;height=Math.min(1.4,Math.max(-.16,height+e.movementY*.01));show()}};
canvas.onwheel=e=>{dist=Math.max(2,Math.min(18,dist*Math.exp(e.deltaY*.001)));show()};
canvas.ondblclick=()=>{angle=.46365;height=.26;dist=6.94;show()};
return [""")
  src=src.replace('JSON.stringify(ts)','"ms P50 / P95"')
  src=src.replace('await page.close()',"""await page.mouse.move(450,300);await page.mouse.down();await page.mouse.move(630,310);await page.mouse.up();if(!await page.evaluate(s=>document.querySelector('canvas').toDataURL()!==s,png))throw Error('static canvas');await page.close()""" if testing else "if(!page.isClosed())await page.waitForEvent('close',{timeout:0})")
  (out/'web.cjs').write_text(src,encoding='utf8')
  call('node','web.cjs')
 elif n==2:
  copy('project.godot')
  s=script('grid.gd' if grid else 'gbench.gd')
  if not testing:s=s.replace(' quit()',""" var a=0.46365
 while true:
  if Input.is_key_pressed(KEY_ESCAPE):break
  a+=0.004
  cam.position=Vector3(sin(a)*6.71,1.45,cos(a)*6.71)
  cam.look_at(Vector3(0,-.34,0))
  await process_frame
 quit()""")
  (out/'demo.gd').write_text(s,encoding='utf8')
  call(next((lab/'g44').glob('*console.exe')),'--path','.','--rendering-method','gl_compatibility','--resolution','1280x720','--audio-driver','Dummy','--script','demo.gd',*(['--quit-after','160'] if testing else []))
 elif n in (3,4,5):
  if n==5:(out/'ee.py').write_text(script('ee.py').replace("print('Cycles'","print('EEVEE'"),encoding='utf8')
  py(['denoise.py','studio.py','ee.py'][n-3],'mi' if n==4 else 'cy',spp)
 elif n==6:
  (out/'lux3.py').write_text(script('lux3.py').replace('l.Init(lambda s:None)','l.Init()')+'\ndel r,cfg,scene,p\n',encoding='utf8')
  if 'True ' not in py('lux3.py'):raise RuntimeError('未达到目标采样')
 elif n==7:
  code=script('flange.pipe').replace('60,45,','60,'+str(hole)+',')
  (out/'flange.pipe').write_text(code,encoding='utf8')
  call(cli('sculta'),'eval','--unit','mm','--strict','--out','flange.step','--render','flange.png',data=code)
 elif n==8:
  env['PYTHONPATH']=str(lab/'cad')
  py('ocp.py')
  py('precision.py','cad')
 elif n==9:py('geo.py')
 elif n==10:
  (out/'segments.py').write_text(script('precision.py').split('for path in glob.glob(\'*R2*.png\')')[0].replace(',tiktoken',''),encoding='utf8')
  log('分段 / 毫秒 / 体积 / 误差百分比 / 径向偏差 / 面数')
  py('segments.py','model');copy('jring.cjs');call('node','jring.cjs')
 else:
  shutil.copy2(base/'shot/scene.json',out/'scene.json')
  call(cli('vork'),'check','scene.json')
 pics=list(out.glob('*.png'))
 if n<=7 and not pics:raise RuntimeError('未输出图片，请检查日志')
 return out,pics

if __name__=='__main__' and testing:
 for arg in sys.argv[2:]:
  try:run(int(arg),arg=='1');print('PASS',arg,flush=True)
  except Exception as e:print('FAIL',arg,e,flush=True)
 sys.exit()

def gui():
 win=tk.Tk();win.title('三维引擎实验室  /  本机验证');win.geometry('860x610');win.minsize(745,540)
 win.configure(bg='#f4f5f0')
 font=('Microsoft YaHei UI',10)
 def label(parent,text,size=10,color='#163337',**kw):
  return tk.Label(parent,text=text,bg=parent['bg'],fg=color,font=(font[0],size),anchor='w',justify='left',**kw)
 top=tk.Frame(win,bg='#163337',padx=20,pady=14);top.pack(fill='x')
 label(top,'3D  /  本机实验室',16,'white').pack(side='left')
 def btn(parent,text,fn):
  return tk.Button(parent,text=text,command=fn,bg='#146963',fg='white',font=font,relief='flat',padx=12,pady=5,cursor='hand2')
 root.mkdir(parents=True,exist_ok=True)
 btn(top,'历史结果',lambda:os.startfile(root)).pack(side='right',padx=4)
 btn(top,'查看评测图鉴',lambda:os.startfile(next(base.glob('*html*图鉴.html')))).pack(side='right',padx=4)
 body=tk.Frame(win,bg=win['bg']);body.pack(fill='both',expand=True,padx=16,pady=16)
 menu=tk.Listbox(body,font=font,width=25,selectbackground='#146963',highlightthickness=0,borderwidth=0,activestyle='none',exportselection=False)
 menu.pack(side='left',fill='y',padx=(0,18))
 for i,t in enumerate(tasks):menu.insert('end',f'  {i+1:02}    {t}')
 right=tk.Frame(body,bg=win['bg']);right.pack(side='left',fill='both',expand=True)
 name=label(right,'',16);name.pack(fill='x')
 helptext=label(right,'',wraplength=480,height=3);helptext.pack(fill='x')
 options=tk.Frame(right,bg=win['bg']);options.pack(fill='x',pady=8)
 optlabel=label(options,'');optlabel.pack(side='left')
 box=ttk.Combobox(options,state='readonly',width=14,font=font);box.pack(side='left')
 status=label(right,'选择左侧引擎，再点运行。',10,'#a63a20');status.pack(fill='x',pady=6)
 row=tk.Frame(right,bg=win['bg']);row.pack(fill='x',pady=5)
 console=tk.Text(right,height=10,width=40,bg='#142b31',fg='#e5f4ed',font=('Consolas',10),wrap='word',relief='flat',padx=10,pady=10)
 console.pack(fill='both',expand=True,pady=6)
 notes=['启动 Chrome，先等相机停止，再按住左键拖动、滚轮缩放、双击复位。关闭演示窗口后保存结果。']*2+['弹出原生窗口，相机会绕灯笼旋转。按 Esc 结束并查看截图。','Cycles 离线降噪出图。观察金属高光、玻璃球和地面阴影。','Mitsuba CPU 光追。比较不同采样下的暗部颗粒。','EEVEE 首次加载可能超过一分钟。当前核显可能提示 Vulkan 警告，以实际成图为准。','LuxCore CPU 路径追踪，固定 16 采样，使用漫反射灯笼。','生成四孔法兰预览图和 STEP。外半径 60 mm，修改内半径可改变环宽。','生成 STEP 并回读。检查 True、外径 120 和法兰四个 2.5 mm 半径。','Blender 几何节点。检查两次体积变化及封闭性 True，仅输出数值。','比较 Manifold 不同分段与 JSCAD 的圆环体积。96 段应接近 98889.53。','只检查示例场景，成功时显示 Scene checked successfully。本机缺少所需的 GPU 光追功能。']
 def select(*_):
  if not menu.curselection():return
  i=menu.curselection()[0];name.config(text=tasks[i]);helptext.config(text=notes[i])
  text,vals=('场景规模  ',['1 盏灯','25 盏灯']) if i<3 else ('采样数  ',[16,64]) if i<6 else ('内半径 / mm  ',[45,46,40]) if i==7 else ('运行方式  ',['固定测试'])
  optlabel.config(text=text);box.config(values=vals);box.current(0)
 q=queue.Queue();last=[root];buttons=[]
 def launch():
  i=menu.curselection()[0];idx=box.current()
  console.delete('1.0','end')
  for b in buttons:b.config(state='disabled')
  menu.config(state='disabled');box.config(state='disabled')
  status.config(text='运行中，请等候…' if i>=3 else '运行中，关闭演示窗口后可继续。')
  def worker():
   try:q.put(('done',run(i,i<3 and idx==1,64 if idx else 16,[45,46,40][idx],lambda s:q.put(('text',s)))))
   except Exception as e:q.put(('err',str(e)))
  threading.Thread(target=worker,daemon=True).start()
 buttons.append(btn(row,'▶  运行验证',launch));buttons[0].pack(side='left')
 btn(row,'打开结果目录',lambda:os.startfile(last[0])).pack(side='right')
 def poll():
  while not q.empty():
   k,v=q.get()
   if k=='text':
    if v.startswith(str(root)):last[0]=Path(v)
    console.insert('end',v+'\n');console.see('end');continue
   menu.config(state='normal');box.config(state='readonly');buttons[0].config(state='normal')
   status.config(text='已完成，结果可在目录中查看。' if k=='done' else '未完成，请查看下方日志。')
   if k=='err':console.insert('end',v+'\n');console.see('end')
   elif v[1]:
    try:os.startfile(v[1][0])
    except OSError:os.startfile(v[0])
  win.after(150,poll)
 menu.bind('<<ListboxSelect>>',select);menu.selection_set(0);select();poll()
 if '--verify-ui' in sys.argv:
  win.withdraw()
  for i in range(len(tasks)):
   menu.selection_clear(0,'end');menu.selection_set(i);select();assert name['text']==tasks[i]
  win.update_idletasks();win.destroy();print('UI OK')
 else:win.mainloop()
if __name__=='__main__':gui()

