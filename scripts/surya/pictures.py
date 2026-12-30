"""Still pictures of the ten postures, the poster and the card, taken from the live figure."""
import http.server,threading,base64,io,os
from playwright.sync_api import sync_playwright;from PIL import Image
os.chdir('/home/claude/hatha-yogashale')
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8791),Q);threading.Thread(target=sv.serve_forever,daemon=True).start()
low=lambda p,x=-.42,z=.36,k=1.62,y=.35:[p,y,.09,k,[x,0,z],960,720]
st=[0,.75,.06,1.2,[-.05,0,.84],960,720];bb=lambda p:[p,.4,.06,1.12,[-.28,0,.86],960,720];fo=lambda p,y:[p,y,.08,1.9,[-.02,0,.44],960,720];lu=lambda p:low(p,-.42,.42,1.55)
V={'1':st,'2':bb(1),'3':fo(2,.45),'4':lu(3),'5':low(4,-.52,.40),'6':low(5,-.34,.36),'7':low(6,-.42,.38),'8':low(7,-.52,.40,1.62,-.5),'9':lu(8),'10':fo(9,.8),'11':bb(10),'12':[0,1.45,.06,1.2,[-.05,0,.84],960,720],'poster':[0,.35,.10,1,[-.14,0,.94],900,900],'card':[6,.35,.09,1.55,[-.40,0,.43],960,600]}
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.goto('http://127.0.0.1:8791/package.json')
  r=g.evaluate('''async(V)=>{const {yogi}=await import('/src/scripts/surya/body.js');const c=document.createElement('canvas');const Y=await yogi(c,'/public/surya/body.bin','/public/hatha/skin.webp');const o={};for(const [k,v] of Object.entries(V)){c.width=v[5]*2;c.height=v[6]*2;Y.draw(v[0]+1e-6,{yaw:v[1],pitch:v[2],zoom:v[3],aim:v[4]});o[k]=c.toDataURL('image/png')}return o}''',V)
for k,d in r.items():
  im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB');im=im.resize((im.width//2,im.height//2) if k in('poster',) else (im.width//3,im.height//3),Image.LANCZOS);im.save(f'public/fig/surya/{k}.webp',quality=86,method=6)
s=Image.new('RGB',(640*4,480*4),'white')
for n,k in enumerate(V): i=Image.open(f'public/fig/surya/{k}.webp');i.thumbnail((640,480));s.paste(i,((n%4)*640,(n//4)*480))
s.save('/tmp/p/pics.png')
