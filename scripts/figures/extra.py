# Close-ups: face, hands, feet, plain body for the anatomy pictures, side view of the seat.
import sys;sys.path.insert(0,'/home/claude/h3')
from ashtanga import *
from PIL import Image
OUT='/home/claude/h3/out/';info={}
def crop(n,q=84):
  im=Image.open('/tmp/p/x.png');b=im.getchannel('A').point(lambda a:255 if a>4 else 0).getbbox();im.crop(b).save(OUT+n+'.webp',quality=q,method=6);return b,im.size
def shot(n,cx,cz,w,h,px,**k): shoot('/tmp/p/x.png',cx,cz,w,h,w*px,samples=int(os.environ.get('SMP',40)),**k);b,sz=crop(n);info[n]=dict(x=round(cx-w/2+b[0]/px,4),top=round(cz+h/2-b[1]/px,4),w=round((b[2]-b[0])/px,4),h=round((b[3]-b[1])/px,4))
if OPEN:
  X['sukhasana']();shoot('/tmp/p/x.png',.10,.45,1.0,1.0,900,az=-58,el=6,samples=40);b,sz=crop('seat-side');info['seat-side']=dict(ratio=round((b[2]-b[0])/(b[3]-b[1]),4))
else:
  X['body-front']();shot('face',0,1.42,.62,.42,1900)
  def near(n,c,w,h,az,el,px=1000):
    a,e_=math.radians(az),math.radians(el);d=V((math.sin(a)*math.cos(e_),-math.cos(a)*math.cos(e_),math.sin(e_)))
    cam.location=V(c)+d*4;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cd.ortho_scale=max(w,h);S.render.resolution_x=px;S.render.resolution_y=round(px*h/w);S.cycles.samples=40;S.render.filepath='/tmp/p/x.png';bpy.ops.render.render(write_still=True);im=Image.open('/tmp/p/x.png');im.save(OUT+n+'.webp',quality=84,method=6)
  X['sukhasana']();near('hand-jnana',headpos('middle_01_l')+V((.01,-.01,0)),.36,.225,-38,30)
  X['dhyana']();near('hand-dhyana',(headpos('middle_01_l')+headpos('middle_01_r'))/2+V((0,0,.01)),.44,.275,0,50)
  X['anjali']();near('hand-anjali',headpos('middle_01_l')+V((-.02,0,.0)),.56,.35,-20,6)
  X['body-front']();h0=headpos('head').z
  for n_ in('nadi-r','nadi-l'):   # the same frame as the face picture
    X[n_]();dz=headpos('head').z-h0;shot(n_,0,1.42+dz,.62,.42,1900);info[n_]['top']=round(info[n_]['top']-dz,4)
  h=headpos('head');X['nadi-r']();near('hand-nadi',(0,h.y-.05,h.z+.0),.44,.275,-32,4)
  X['jalandhara']();shoot('/tmp/p/x.png',.10,.45,1.0,1.0,900,az=-58,el=6,samples=40);b,sz=crop('jalandhara');info['jalandhara']=dict(ratio=round((b[2]-b[0])/(b[3]-b[1]),4))

  X['body-front']()
  cd.clip_end=8.062;shoot('/tmp/p/x.png',0,.0,.42,.36,900,el=-89.9,samples=40);cd.clip_end=100;b,sz=crop('soles');info['soles']=dict(ratio=round((b[2]-b[0])/(b[3]-b[1]),4),px=900/.42,b=b,sz=sz,pts={k:[round(v,4) for v in headpos('foot_l')+carried('foot_l')@(V(cube[c])-rj('foot_l'))] for k,c in (('big','joint-l-toe-1-1'),('little','joint-l-toe-5-1'),('ankle','joint-l-ankle'))})
  for m in(SK,TOPM,LEG,HAIR,LASH):
    pb_=m.node_tree.nodes['Principled BSDF']
    for l_ in list(m.node_tree.links):
      if l_.to_socket==pb_.inputs['Base Color']: m.node_tree.links.remove(l_)
    pb_.inputs['Base Color'].default_value=rgb('#C9AE8C')
  shot('body-plain',0,1.06,.72,1.12,1000)
json.dump(info,open(OUT+('x-open' if OPEN else 'x-closed')+'.json','w'))
if not OPEN: print(json.dumps(info))
