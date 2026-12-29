# Renders every pose for the website: transparent pictures plus the joint positions that the overlays need.
import sys;sys.path.insert(0,'/home/claude/h3')
from ashtanga import *
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image
OPENRUN=OPEN;OUT='/home/claude/h3/out/';os.makedirs(OUT,exist_ok=True);EL=8;K=154;PX=3.2;smp=int(os.environ.get('SMP',48));only=sys.argv[1:]
info={}
def two_d(v): return [round(200+K*v.x,1),round(K*(v.z*c_(EL)+v.y*s_(EL)),1)]
for n in X:
  if n in('nadi','nadi-r','nadi-l','jalandhara'): continue
  if (n in CLOSED)==OPENRUN or (only and n not in only): continue
  X[n]();front=n in('sukhasana','dhyana','anjali');x0,y0,w,h=(40,60,320,215) if front else (-20,-60,440,345);px=4.6 if front else PX
  az_,el_=VIEWA.get(n,(0,EL));h=430 if el_>=15 else h;a_,e_=math.radians(az_),math.radians(el_);D_=V((math.sin(a_)*math.cos(e_),-math.cos(a_)*math.cos(e_),math.sin(e_)));RT=V((math.cos(a_),math.sin(a_),0));UPC=D_.cross(RT)
  def view(f,x,y,w,h,q,sm):
    t=RT*((x+w/2-200)/K)+UPC*((250-(y+h/2))/K);cam.location=t+D_*8;cam.rotation_euler=(-D_).to_track_quat('-Z','Y').to_euler();cd.ortho_scale=max(w,h)/K;S.render.resolution_x=round(w*q);S.render.resolution_y=round(w*q*h/w);S.cycles.samples=sm;S.render.filepath=f;bpy.ops.render.render(write_still=True)
  view('/tmp/p/q%s.png'%OPENRUN,x0,y0,w,h,.5,1);q=Image.open('/tmp/p/q%s.png'%OPENRUN).getchannel('A').point(lambda a:255 if a>10 else 0).getbbox()
  x1,y1=max(x0,x0+q[0]*2-8),max(y0,y0+q[1]*2-8);w,h=min(x0+w,x0+q[2]*2+8)-x1,min(y0+h,y0+q[3]*2+8)-y1;x0,y0=x1,y1
  fn='/tmp/p/r%s.png'%OPENRUN;view(fn,x0,y0,w,h,px,smp);im=Image.open(fn);im.putalpha(im.getchannel('A').point(lambda a:0 if a<14 else a));b=im.getchannel('A').point(lambda a:255 if a>6 else 0).getbbox();
  # contact shadow: where the body is close to the floor, softened and laid under the figure
  import numpy as np;from PIL import ImageFilter
  pad=int(12*px);W_,H_=im.width+2*pad,im.height+2*pad;big=Image.new('RGBA',(W_,H_));big.paste(im,(pad,pad));A=np.asarray(big.getchannel('A')).astype(float)/255;yy=(np.arange(H_)/px+y0-12);near=A[(yy>241)&(yy<262)];sh=np.zeros((H_,W_))
  if len(near) and el_<15:
    colm=near.max(0);cen=np.array([ (near[:,i]*np.nonzero((yy>241)&(yy<262))[0]).max() for i in range(W_)])
    for i in np.nonzero(colm>.5)[0]: sh[max(0,int(cen[i]-2.2*px)):int(cen[i]+1.2*px),i]=1
  S1=Image.fromarray((sh*255).astype('uint8'));S2=np.maximum(np.asarray(S1.filter(ImageFilter.GaussianBlur(1.6*px))).astype(float)*.55,np.asarray(S1.filter(ImageFilter.GaussianBlur(4*px))).astype(float)*.5);lay=Image.new('RGBA',(W_,H_),(38,45,34,0));lay.putalpha(Image.fromarray(S2.clip(0,255).astype('uint8')))
  im=Image.alpha_composite(lay,big);x0-=12;y0-=12;b=im.getchannel('A').point(lambda a:255 if a>3 else 0).getbbox();b=(max(0,b[0]-2),max(0,b[1]-2),min(im.width,b[2]+2),min(im.height,b[3]+2));im.crop(b).save(OUT+n+'.webp',quality=82,method=6,alpha_quality=80)
  facing=n in('virabhadrasana-2','warrior-lean','wide-stand','wide-arms','trikonasana','trikonasana-block','trikonasana-drop','vrksasana','tree-low','tree-toe','body-front','utthita-trikonasana','utthita-parsvakonasana','utthita-hasta-padangusthasana-b');s='l' if facing else 'r'
  J=lambda *k:[two_d(headpos(x)) for x in k];mid=(headpos('thigh_l')+headpos('thigh_r'))/2
  info[n]=dict(**({'ast':1} if n in AST else {}),**({'above':1} if el_>=15 else {}),box=[round(x0+b[0]/px,2),round(y0+b[1]/px,2),round((b[2]-b[0])/px,2),round((b[3]-b[1])/px,2)],sp=[two_d(mid)]+J('spine_02','spine_03','neck_01'),head=two_d(headpos('head')+carried('head')@V((0,-.03,.075))),legF=J('thigh_'+s,'calf_'+s,'foot_'+s),armF=J('upperarm_'+s,'lowerarm_'+s,'hand_'+s))
f_=OUT+('open' if OPENRUN else 'closed')+'.json';old=json.load(open(f_)) if only and os.path.exists(f_) else {};old.update(info);json.dump(old,open(f_,'w'))
