# Copies the rendered pictures to the website and writes src/data/figures.json.
import json,shutil,os,subprocess
O='/home/claude/h3/out/';R='/home/claude/hatha-yogashale/'
from PIL import Image
old=json.load(open(R+'src/data/figures.json'))   # keeps the frame of each picture
# the lessons begin on the right side, so these poses are mirrored to show the right leg
MIRROR={'vrksasana','tree-low','tree-toe','virabhadrasana-2','warrior-lean','wide-stand','wide-arms','trikonasana','trikonasana-block','trikonasana-drop','utthita-trikonasana','utthita-parsvakonasana','utthita-hasta-padangusthasana-b'}
I={**json.load(open(O+'open.json')),**json.load(open(O+'closed.json'))};X={**json.load(open(O+'x-open.json')),**json.load(open(O+'x-closed.json'))}
os.makedirs(R+'public/fig',exist_ok=True);out={}
for n,v in I.items():
  x,y,w,h=map(float,old.get(n,{}).get('view','0 20 400 250').split());b=v['box'];t=min(y,b[1]-6);bot=max(y+h,264);x0=min(x,b[0]-4);x1=max(x+w,b[0]+b[2]+4)
  if v.get('ast'):   # the series is shown closer: the frame follows the posture
    bw=max(b[2]+36,(b[3]+30)*1.6,236);bh=bw/1.6;bot=max(b[1]+b[3]+12,264);x0=b[0]+b[2]/2-bw/2;x1=x0+bw;t=bot-bh
  if n in MIRROR:
    m=lambda q:[round(400-q[0],1),q[1]];v=dict(box=[round(400-b[0]-b[2],2),*b[1:]],sp=[m(q) for q in v['sp']],head=m(v['head']),legF=[m(q) for q in v['legF']],armF=[m(q) for q in v['armF']],mirror=1);x0,x1=400-x1,400-x0
  out[n]=dict(view=' '.join(f'{k:g}' for k in(round(x0),round(t),round(x1-x0),round(bot-t))),**v);(Image.open(O+n+'.webp').transpose(0).save(R+'public/fig/'+n+'.webp',quality=84,method=6) if n in MIRROR else shutil.copy(O+n+'.webp',R+'public/fig/'))
out['body-plain']=dict(view='0 0 1 1',place=X['body-plain'])
for n in('body-plain','face','seat-side','soles','hand-jnana','hand-dhyana','hand-anjali','hand-nadi','nadi-r','nadi-l','jalandhara'): shutil.copy(O+n+'.webp',R+'public/fig/')
json.dump(out,open(R+'src/data/figures.json','w'),separators=(',',':'));print({k:X[k] for k in('nadi-r','nadi-l','jalandhara')});print(len(out),X['seat-side'],X['face'],X['body-plain'],{k:out[k]['view'] for k in out if out[k]['view']!=old.get(k,{}).get('view','0 20 400 250')});print({k:out['sukhasana'][k] for k in('sp','head')},out['hinge'],out['hinge-bent'],out['savasana']['box'],out['savasana']['sp'],out['savasana']['legF'])

# remove stray specks: islands of faint pixels that are not part of the figure
import glob,numpy as np
from scipy import ndimage as nd
for f in glob.glob(R+'public/fig/*.webp'):
  im=Image.open(f).convert('RGBA');a=np.array(im);l,k=nd.label(a[...,3]>2);s=nd.sum(np.ones_like(l),l,range(1,k+1)) if k else [];bad=[i+1 for i,v in enumerate(s) if v<1200 and a[...,3][l==i+1].max()<120]
  if bad: a[np.isin(l,bad)]=0;Image.fromarray(a).save(f,quality=84,method=6)
