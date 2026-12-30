"""Still pictures of every practice of the Hatha Yoga Pradipika section: front, side, back, a card, and the picture of the section. Taken from the live figure."""
import http.server,threading,base64,io,os,json,glob,yaml
from playwright.sync_api import sync_playwright;from PIL import Image
os.chdir('/home/claude/hatha-yogashale');os.makedirs('public/fig/hatha',exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8794),Q);threading.Thread(target=sv.serve_forever,daemon=True).start()
P={}
for f in glob.glob('src/content/practices/en/hp-*.md'):
  d=yaml.safe_load(open(f).read().split('\n---\n')[0][4:]);P[os.path.basename(f)[:-3]]=dict(y=d['yogi'],jaw=1 if 'simha' in f else 0)
P['card']=dict(y=dict(keys=['padma'],yaw=.0,flip=False),jaw=0)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.goto('http://127.0.0.1:8794/package.json')
  g.evaluate('''async()=>{const {yogi}=await import('/src/scripts/yogi/body.js');window.c=document.createElement('canvas');window.Y=await yogi(c,'/public/hatha/yogi.bin','/public/yogi/skin.webp');Object.assign(Y.look,{bot:'#2B5C9E',bg:'#DCEBFA',mat:'#B4CDE8'})}''')
  for s,v in P.items():
    r=g.evaluate('''([v])=>{const o={},k=v.y.keys.at(-1),all=Y.frame(v.y.keys),one=Y.frame([k]),q={a:k,breath:.7,mirror:v.y.flip,jaw:v.jaw};c.width=c.height=960;for(const [n,y] of [['front',0],['side',Math.PI/2],['back',Math.PI]]){Y.draw({...q,yaw:y,...all});o[n]=c.toDataURL()}c.width=1280;c.height=800;Y.draw({...q,yaw:v.y.yaw,...one});o.card=c.toDataURL();return o}''',[v])
    for n,d in r.items():
      if s=='card' and n!='card': continue
      im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB');im=im.resize((im.width//2,im.height//2),Image.LANCZOS);im.save(f'public/fig/hatha/{s if n=="card" else s+"-"+n}.webp',quality=84,method=6)
L=sorted(P);S=Image.new('RGB',(6*320,-(-len(L)//6)*200),'white')
for i,s in enumerate(L): im=Image.open(f'public/fig/hatha/{s}.webp').resize((320,200));S.paste(im,(i%6*320,i//6*200))
S.save('/tmp/p/hcards.png')
