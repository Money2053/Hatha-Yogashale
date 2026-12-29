# A yoga student built from the MakeHuman base body (CC0), posed with a skeleton and rendered with Blender.
import bpy,bmesh,gzip,json,math,sys,os
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q
D='/home/claude/h3/mpfb2/src/mpfb/data/'
def rgb(h): 
  c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c)+(1,)
# ---------- body ----------
vs=[];groups={};g=None
for l in open(D+'3dobjs/base.obj'):
  if l.startswith('v '): vs.append([float(x) for x in l.split()[1:4]])
  elif l.startswith('g '): g=l.split()[1];groups.setdefault(g,[])
  elif l.startswith('f '): groups[g].append([int(p.split('/')[0])-1 for p in l.split()[1:]])
P0=np.array(vs)
def tg(path,w):
  for l in gzip.open(D+'targets/'+path+'.target.gz','rt'):
    if l.strip() and l[0]!='#': i,x,y,z=l.split();P0[int(i)]+=w*np.array([float(x),float(y),float(z)])
for r in('african','asian','caucasian'): tg(f'macrodetails/{r}-female-young',{'african':.2,'asian':.35,'caucasian':.45}[r])
tg('macrodetails/universal-female-young-averagemuscle-averageweight',.42);tg('macrodetails/universal-female-young-maxmuscle-averageweight',.18);tg('macrodetails/universal-female-young-averagemuscle-minweight',.40)
tg('macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions',.45)
OPEN=os.environ.get('EYES')=='open'
for s in('left','right'): tg(f'expression/units/caucasian/eye-{s}-closure',.34 if OPEN else 1.0)
tg('expression/units/caucasian/mouth-corner-puller',.55)
P=np.stack([P0[:,0],-P0[:,2],P0[:,1]],1)*.1
cube={k:P[sorted({i for f in v for i in f})].mean(0) for k,v in groups.items() if k.startswith('joint')}
bodyv=sorted({i for f in groups['body'] for i in f});FLOOR=P[bodyv][:,2].min();P[:,2]-=FLOOR
for k in cube: cube[k]=cube[k]-np.array([0,0,FLOOR])
HEIGHT=P[bodyv][:,2].max()
# the upper arm is made as long as in an average adult (about 18 % of the height)
ADD=.060
def arm_shift(X):
  X=np.atleast_2d(X);out=np.zeros_like(X)
  for sd,k in(('l',1),('r',-1)):
    a,b,c=(np.array(cube[f'joint-{sd}-{j}']) for j in('shoulder','elbow','hand'));u=(b-a)/np.linalg.norm(b-a);f=c+(c-b)/np.linalg.norm(c-b)*.2;d=np.full(len(X),9.)
    for p,q in((a,b),(b,c),(c,f)):
      w=q-p;t=np.clip(((X-p)@w)/(w@w),0,1);d=np.minimum(d,np.linalg.norm(X-p-t[:,None]*w,axis=1))
    t=np.clip(((X-a)@u)/np.linalg.norm(b-a),0,1);on=(d<.13)&(X[:,0]*k>.12);out[on]=(u*ADD)[None]*t[on][:,None]
  return out
_c={k:arm_shift(v)[0] for k,v in cube.items()};P+=arm_shift(P)
for k in cube: cube[k]=cube[k]+_c[k]
rig=json.load(open(D+'rigs/standard/rig.game_engine.json'));rig=rig.get('bones',rig);W=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
def pt(e):
  if e['strategy']=='CUBE': return V(cube[e['cube_name']])
  if e['strategy']=='MEAN': return V(P[e['vertex_indices']].mean(0))
  if e['strategy']=='VERTEX': return V(P[e['vertex_index']])
  d=e['default_position'];return V((d[0],d[1],d[2]-FLOOR))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;col=S.collection
ad=bpy.data.armatures.new('rig');rigo=bpy.data.objects.new('rig',ad);col.objects.link(rigo);bpy.context.view_layer.objects.active=rigo;bpy.ops.object.mode_set(mode='EDIT')
for n,b in rig.items():
  e=ad.edit_bones.new(n);e.head=pt(b['head']);e.tail=pt(b['tail']);e.roll=b['roll']
  if (e.tail-e.head).length<1e-3: e.tail=e.head+V((0,0,.05))
for n,b in rig.items():
  if b['parent']: ad.edit_bones[n].parent=ad.edit_bones[b['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
wv={}
for b,l in W.items():
  for i,w in l: wv.setdefault(i,[]).append((b,w))
# fuller fingers, so that they touch along their whole length when the hand is closed
for i_,l_ in wv.items():
  for b_,w_ in l_:
    if b_[:-5] in('index','middle','ring','pinky') and w_>.3:
      h_,t_=np.array(ad.bones[b_].head_local),np.array(ad.bones[b_].tail_local);u_=(t_-h_)/np.linalg.norm(t_-h_);r_=P[i_]-h_;P[i_]+=.17*w_*(r_-u_*r_.dot(u_))
def material(name,color,rough=.6,sss=0,sheen=0,vcol=None,noise=None):
  m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;p=n.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=rgb(color);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.3
  if sss: p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(.012,.005,.003);p.inputs['Subsurface Scale'].default_value=1
  if sheen: p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.5
  if vcol: a=n.nodes.new('ShaderNodeVertexColor');a.layer_name=vcol;n.links.new(a.outputs['Color'],p.inputs['Base Color'])
  return m
SKIN='#C08A66';SK=material('skin',SKIN,.52,.12,vcol='tint');TOPM=material('top','#8FAE95',.85,sheen=.25);LEG=material('legs','#2F5144',.8,sheen=.2);HAIR=material('hair','#241A16',.42);LASH=material('lash','#1d1512',.7);NAIL=None
def obj(name,faces,mat,parent=True,sub=1,verts=None):
  X=P if verts is None else verts;ids=sorted({i for f in faces for i in f});ix={i:k for k,i in enumerate(ids)};me=bpy.data.meshes.new(name);me.from_pydata([X[i] for i in ids],[],[[ix[i] for i in f] for f in faces]);me.materials.append(mat);o=bpy.data.objects.new(name,me);col.objects.link(o)
  vg={b:o.vertex_groups.new(name=b) for b in rig}
  for i in ids:
    for b,w in wv.get(i,[]): vg[b].add([ix[i]],w,'REPLACE')
  for p in me.polygons: p.use_smooth=True
  o['ids']=ids;return o
def mods(o,off=0,sub=1,smooth=6):
  a=o.modifiers.new('a','ARMATURE');a.object=rigo;a.use_deform_preserve_volume=True
  if smooth: c=o.modifiers.new('c','CORRECTIVE_SMOOTH');c.iterations=smooth;c.use_only_smooth=False;c.factor=.5
  if off: d=o.modifiers.new('d','DISPLACE');d.strength=off;d.mid_level=0
  if sub: s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
body=obj('body',groups['body'],SK)
# tint: lips, brows, cheeks painted by position on the face (rest pose)
me=body.data;me.color_attributes.new('tint','FLOAT_COLOR','POINT');ca=me.color_attributes['tint'];ids=list(body['ids']);base=np.array(rgb(SKIN)[:3])
LIPS=set()
head_z=cube['joint-head'][2];eye=(cube['joint-l-eye']+cube['joint-r-eye'])/2
faceY=P[ids][:,1].min()
for k,i in enumerate(ids): ca.data[k].color=(*base,1)
FACE=dict(eye=eye,head=cube['joint-head'])
# ---------- clothes, cut from the body's own fitted shell ----------
def carve(bm,f,center):
  """Removes the part where f < 0 and pulls the edge onto the line f = 0, so hems are smooth."""
  bmesh.ops.delete(bm,geom=[x for x in bm.faces if f(x.calc_center_median())<0],context='FACES')
  for v in [v for v in bm.verts if v.is_boundary]:
    if abs(f(v.co))>.25: continue
    for _ in range(12):
      d=v.co-center(v.co);k=f(v.co)
      if abs(k)<1e-3 or d.length<1e-6: break
      e=1e-4;g=(f(center(v.co)+d*(1+e))-k)/e
      if abs(g)<1e-6: break
      v.co=center(v.co)+d*(1-max(-.1,min(.1,k/g)))
def shell(name,mat,planes,off,keep,neck=None):
  o=obj(name,[f for f in groups['helper-tights'] if keep(P[f].mean(0))],mat);bm=bmesh.new();bm.from_mesh(o.data)
  for co,no,*side in planes:
    F=[f for f in bm.faces if not side or f.calc_center_median().x*side[0]>.165];bmesh.ops.bisect_plane(bm,geom=list({v for f in F for v in f.verts})+list({e for f in F for e in f.edges})+F,plane_co=co,plane_no=no,clear_outer=True)
  if neck:
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if (e.verts[0].co-V((0,0,1.33))).length<.17],cuts=2,use_grid_fill=True);carve(bm,neck,lambda p:V((0,-.012,1.335)))
    for _ in range(4):
      B=[v for v in bm.verts if v.is_boundary and (v.co-V((0,0,1.33))).length<.13];N={v:sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),V())/2 for v in B}
      for v,c in N.items(): v.co=v.co.lerp(c,.5)
    bm.normal_update()
    for v in bm.verts:
      k=neck(v.co)
      if -.1<k<.4 and (v.co-V((0,0,1.33))).length<.17: v.co-=v.normal*.0062*(1-max(0,k)/.4)
  bm.to_mesh(o.data);bm.free()
  for p in o.data.polygons:p.use_smooth=True
  s=o.modifiers.new('t','SOLIDIFY');mods(o,off,2,8);s2=o.modifiers['t'];o.modifiers.remove(s2);s=o.modifiers.new('t','SOLIDIFY');s.thickness=.004;s.offset=1;return o
from mathutils.bvhtree import BVHTree
def smooth(a,b,x): t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def interp(y,pts):
  if y<=pts[0][0]:return pts[0][1]
  for (a,b),(c,d) in zip(pts,pts[1:]):
    if y<=c:return b+(d-b)*(y-a)/(c-a)
  return pts[-1][1]
SHO=V(cube['joint-l-shoulder']);ELB=V(cube['joint-l-elbow']);ARM=(ELB-SHO).normalized();CUT=SHO+ARM*.150
mir=lambda v:V((-v.x,v.y,v.z))
top=shell('top',TOPM,[(V((0,0,.922)),V((0,0,-1))),(CUT,ARM,1),(mir(CUT),mir(ARM),-1)],.0046,lambda c:c[2]>.80 and c[2]<1.375,neck=lambda p:-.6 if p.z>1.337 and math.hypot(p.x,p.y+.012)<.098 else math.sqrt((p.x/.088)**2+((p.y+.012)/.088)**2+((p.z-1.335)/(.062 if p.y<-.012 else .034))**2)-1)
legs=shell('legs',LEG,[(V((0,0,.948)),V((0,0,1))),(V((0,0,.125)),V((0,0,-1)))],.0028,lambda c:c[2]<1.10 and abs(c[0])<(.30 if c[2]<.80 else .20))
for v in legs.data.vertices:   # the leggings slip in under the shirt
  if v.co.z>.90: v.co-=v.normal*.0075*smooth(.912,.932,v.co.z)
# skin that is under the clothes is taken away, so it can never show through
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.index_update();kill=[]
for f in bm.faces:
  c=f.calc_center_median();a=V((abs(c.x),c.y,c.z));along=(a-SHO).dot(ARM);arm=a.x>.17 and along>0
  bare=sum(w for v in f.verts for b,w in wv.get(body['ids'][v.index],[]) if b[:-2] in('upperarm','lowerarm','hand') or b[-4:-2] in('01','02','03') and not b.startswith('spine'))/len(f.verts)
  if (.150<c.z<1.235 and not(bare>.5 and along>.143)) or (1.235<=c.z<1.30 and abs(c.x)>.105 and along<.143): kill.append(f)
bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(body.data);bm.free();mods(body,0,1,6)
# ---------- head: hair, brows, lashes, lips ----------
hv=[i for i in bodyv if P[i][2]>1.36];full=[f for f in groups['body'] if P[f].mean(0)[2]>1.35]
headtree=BVHTree.FromPolygons([V(p) for p in P],[tuple(f) for f in full])
LINE=[(-.125,1.543),(-.095,1.541),(-.07,1.524),(-.052,1.492),(-.042,1.468),(-.030,1.462),(-.012,1.445),(.004,1.428),(.018,1.413),(.045,1.392),(.09,1.388)]
def line(x,y): return interp(y,LINE)-(.019*(abs(x)/.06)**2.4 if y<-.05 else 0)+.0003*math.sin(x*1730+1)
def rigid(name,me,mat,bone='head'):
  me.materials.clear();me.materials.append(mat);o=bpy.data.objects.new(name,me);col.objects.link(o)
  for p in me.polygons:p.use_smooth=True
  g=o.vertex_groups.new(name=bone);g.add(range(len(me.vertices)),1,'REPLACE');a=o.modifiers.new('a','ARMATURE');a.object=rigo;return o
EAR=lambda c:math.hypot((c[1]+.041)/.024,(c[2]-1.460)/.034) if abs(c[0])>.034 else 9
bm=bmesh.new();ix={}
for f in full:
  c=P[f].mean(0)
  if EAR(c)<.80: continue
  if c[2]<line(c[0],c[1])-.016: continue
  bm.faces.new([ix.setdefault(i,bm.verts.new(P[i])) if i not in ix else ix[i] for i in f])
bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True,smooth=1);bmesh.ops.delete(bm,geom=[f for f in bm.faces if EAR(f.calc_center_median())<1],context='FACES')
for v in bm.verts:   # the edge round the ear is pulled onto one smooth oval
  e=EAR(v.co)
  if v.is_boundary and e<1.2: v.co.y=-.041+(v.co.y+.041)/e;v.co.z=1.460+(v.co.z-1.460)/e
for _ in range(6):   # and evened out so it follows the skull
  N={v:sum((e.other_vert(v).co for e in v.link_edges),V())/len(v.link_edges) for v in bm.verts if not v.is_boundary and EAR(v.co)<1.35}
  for v,c in N.items(): v.co=v.co.lerp(c,.5)
bm.normal_update()
BUN=V((0,.066,1.556))
EDGE={v:.72+.28*smooth(1.0,1.3,EAR(v.co)) for v in bm.verts}   # the hair ends in a smooth curve round the ear
for v in bm.verts:
  d=v.co.z-line(v.co.x,v.co.y);t=smooth(-.004,.006,d)*EDGE[v];v.co+=v.normal*(-.006+t*.0120+smooth(.0,.05,d)*.007)
hm=bpy.data.meshes.new('cap');bm.to_mesh(hm);bm.free();cap=rigid('cap',hm,HAIR)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.037,location=BUN);b=bpy.context.object;me=b.data;me.transform(M.Translation(BUN)@M.Diagonal((1.05,.92,1,1)));bpy.data.objects.remove(b);bun=rigid('bun',me,HAIR)
# hair strands: fine lines that run to the bun
n=HAIR.node_tree;L=n.links;pb=n.nodes['Principled BSDF'];geo=n.nodes.new('ShaderNodeTexCoord');sub=n.nodes.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=BUN;sep=n.nodes.new('ShaderNodeSeparateXYZ');at=n.nodes.new('ShaderNodeMath');at.operation='ARCTAN2';mu=n.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=26;co=n.nodes.new('ShaderNodeCombineXYZ');no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.6;no.inputs['Detail'].default_value=4;bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.004;rp=n.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=rgb('#17100d');rp.color_ramp.elements[1].color=rgb('#4a352a');rp.color_ramp.elements[0].position=.35;rp.color_ramp.elements[1].position=.75
L.new(geo.outputs['Object'],sub.inputs[0]);L.new(sub.outputs[0],sep.inputs[0]);L.new(sep.outputs['X'],at.inputs[0]);L.new(sep.outputs['Z'],at.inputs[1]);L.new(at.outputs[0],mu.inputs[0]);L.new(mu.outputs[0],co.inputs[0]);L.new(co.outputs[0],no.inputs['Vector']);L.new(no.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],pb.inputs['Normal']);L.new(no.outputs[0],rp.inputs[0]);L.new(rp.outputs[0],pb.inputs['Base Color'])
def strip(name,pts,mat,push=.0005):
  """A tapered soft line lying on the face. pts: (x, z, half height, thickness)"""
  bm=bmesh.new();R=[]
  for x,z,h,t in pts:
    c,nn,_,_=headtree.ray_cast(V((x,-.4,z)),V((0,1,0)))
    if c is None: continue
    if nn.y>0: nn=-nn
    up=(V((0,0,1))-nn*nn.z).normalized();R.append([bm.verts.new(c+nn*(push+t*math.cos(a))+up*h*math.sin(a)) for a in [k*math.pi/4 for k in range(8)]])
  for a,b in zip(R,R[1:]):
    for k in range(8): bm.faces.new([a[k],a[(k+1)%8],b[(k+1)%8],b[k]])
  me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();return rigid(name,me,mat)
ez=float(eye[2]);ex=float(cube['joint-l-eye'][0])
for s in(1,-1):
  strip('brow',[(s*(ex-.017+.040*t),ez+.0205+.0052*math.sin(math.pi*min(1,t*1.05)**1.1)-.0045*t,.0028*(1-.72*t)*smooth(-.1,.12,t)+.0003,.0011) for t in[k/20 for k in range(21)]],LASH)
  strip('lash',[(s*(ex-.0135+.0285*t),(ez+.0005+.0052*math.sin(math.pi*t)**.8 if OPEN else ez-.0045-.0035*math.sin(math.pi*t)+.001*t),.0009+.0006*math.sin(math.pi*t),.0010) for t in[k/20 for k in range(21)]],LASH)
if OPEN:
  EYE=material('eye','#F2EEE8',.25,vcol='tint')
  for g_ in('helper-l-eye','helper-r-eye'):
    f_=groups[g_];q=np.array([P[i] for i in sorted({i for f in f_ for i in f})]);c0=(q.min(0)+q.max(0))/2;e_=obj(g_,f_,EYE);me=e_.data
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True);bm.to_mesh(me);bm.free();me.color_attributes.new('tint','FLOAT_COLOR','POINT');a_=me.color_attributes['tint']
    for v in me.vertices:
      d=math.hypot(v.co.x-c0[0],v.co.z-c0[2]-.0005) if v.co.y<c0[1] else 1;a_.data[v.index].color=rgb('#17100d') if d<.0026 else rgb('#5b3a24') if d<.0062 else rgb('#EFE9E1')
    for p in me.polygons:p.use_smooth=True
    mods(e_,0,0,0)
MOUTH=ez-.0665
ca=body.data.color_attributes['tint'];lip=np.array(rgb('#A4594E')[:3]);blush=np.array(rgb('#C47A5C')[:3])
for v in body.data.vertices:
  x,y,z=v.co
  if z<1.36: continue
  w=smooth(1.15,.85,math.hypot(x/.0245,(z-MOUTH)/.0095)) if y<-.09 else 0;b=.45*smooth(1,.2,math.hypot((abs(x)-.043)/.022,(z-(ez-.035))/.02)) if y<-.05 else 0
  c=base*(1-b)+blush*b;c=c*(1-w)+lip*w;ca.data[v.index].color=(*c,1)
# ---------- light and camera ----------
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;bg=S.world.node_tree.nodes['Background'];bg.inputs[0].default_value=rgb('#FFF6E6');bg.inputs[1].default_value=.62
LG=[]
for loc,e,s in(((-2.6,-4.2,4.2),300,2.4),((4,-3,2.2),90,3),((1,4,4.5),260,3)):
  l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(V((0,0,.7))-V(loc)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);col.objects.link(cam);S.camera=cam;cd.type='ORTHO'
S.render.engine='CYCLES';S.cycles.use_denoising=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
def shoot(path,cx,cz,w,h,px,az=0,el=0,samples=32):
  """Orthographic picture centred on (cx, cz), w by h metres. az and el turn the camera round the middle."""
  a,e=math.radians(az),math.radians(el);d=V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));t=V((cx,0,cz));cam.location=t+d*8;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cd.ortho_scale=max(w,h);S.render.resolution_x=round(px);S.render.resolution_y=round(px*h/w);S.cycles.samples=samples;S.render.filepath=path;bpy.ops.render.render(write_still=True)
# ---------- posing ----------
rest={b.name:b.matrix_local.copy() for b in ad.bones};PB=rigo.pose.bones
bpy.context.view_layer.update()
def headpos(n): return PB[n].matrix.translation.copy()
def setrot(n,R):
  """Turns a bone so that its rest directions are carried by the rotation R (character space)."""
  m=(R.to_matrix().to_4x4()@rest[n].to_3x3().to_4x4());m.translation=headpos(n);PB[n].matrix=m;bpy.context.view_layer.update()
def carried(n): return (PB[n].matrix.to_3x3()@rest[n].to_3x3().inverted()).to_quaternion()
def two(a,b,c,d):
  """Rotation that takes direction a to c, and b as near to d as possible."""
  def f(x,y): x=x.normalized();z=x.cross(y).normalized();return M((x,z.cross(x),z)).transposed()
  return (f(c,d)@f(a,b).transposed()).to_quaternion()
rj=lambda n:rest[n].translation
F,U=V((0,-1,0)),V((0,0,1))   # the person looks along -Y at rest
def ik(a,t,l1,l2,pole):
  d=t-a;L=min(d.length,(l1+l2)*.9995);u=d.normalized();t=a+u*L;c=(l1*l1+L*L-l2*l2)/(2*l1*L);c=max(-1,min(1,c));p=(pole-u*pole.dot(u));p=p.normalized() if p.length>1e-5 else V((1,0,0));return a+u*l1*c+p*l1*math.sqrt(1-c*c),t
def limb(up,lo,a_target,pole,hinge_rest):
  a=headpos(up);l1=(rj(lo)-rj(up)).length;end={'thigh':'foot','upperarm':'hand'}[up[:-2]]+up[-2:];l2=(rj(end)-rj(lo)).length
  j,t=ik(a,a_target,l1,l2,pole);d1,d2=(j-a).normalized(),(t-j).normalized();h=d1.cross(d2)
  if h.length<.12: # nearly straight: take the bend direction from the pole
    h2=d1.cross(pole)*(-1);h=h2 if h2.length>1e-4 else h
  h=h.normalized();r1,r2=(rj(lo)-rj(up)).normalized(),(rj(end)-rj(lo)).normalized()
  setrot(up,two(r1,hinge_rest,d1,h));setrot(lo,two(r2,hinge_rest,d2,h));return j,t
sg=lambda s:1 if s=='l' else -1
def twist(n,axis,ang): setrot(n,Q(axis.normalized(),ang)@carried(n))
def hand(s,fingers,palm,curl=0.12,spread=0):
  n='hand_'+s;mid=(rj('middle_01_'+s)-rj(n)).normalized();across=(rj('index_01_'+s)-rj('pinky_01_'+s)).normalized();pr=(mid.cross(across)*(-1 if s=='r' else 1)).normalized() # rest palm direction
  R=two(mid,pr,fingers,palm);cur=carried('lowerarm_'+s);ax=(headpos(n)-headpos('lowerarm_'+s)).normalized()
  d=R@cur.inverted();proj=V((d.x,d.y,d.z)).dot(ax);a=2*math.atan2(proj,d.w);a=(a+math.pi)%(2*math.pi)-math.pi
  twist('upperarm_'+s,(headpos('lowerarm_'+s)-headpos('upperarm_'+s)),0);twist('lowerarm_'+s,ax,a*.55);setrot(n,R);curl_all(s,curl,spread)
CURL=1
GAP=dict(index=.0136,ring=.0133,pinky=.0262);PINKY_GAP=.0155
def hand_axes(s):
  mid=(rj('middle_01_'+s)-rj('hand_'+s)).normalized();acr=(rj('index_01_'+s)-rj('pinky_01_'+s));acr=(acr-mid*acr.dot(mid)).normalized();pr=(mid.cross(acr)*(-1 if s=='r' else 1)).normalized();return mid,acr,pr
def closed_dir(f,s):
  """The standard of the school: the fingers are long and closed, side by side. Direction of a finger so that it touches its neighbour."""
  mid,acr,pr=hand_axes(s)
  if f=='middle': return mid
  L=sum((rj(f'{f}_0{k+1}_{s}')-rj(f'{f}_0{k}_{s}')).length for k in(1,2))+.012;at=(rj(f'{f}_01_{s}')-rj('middle_01_'+s)).dot(acr);to=GAP[f]*(1 if f=='index' else -1);x=max(-.5,min(.5,(to-at)/L));return (mid*math.sqrt(1-x*x)+acr*x).normalized()
def bend_finger(f,s,b1,b2,b3):
  mid,acr,pr=hand_axes(s);ax=acr*(1 if s=='r' else -1)*CURL;H=carried('hand_'+s);d=closed_dir(f,s);rd=lambda k:(rest[f'{f}_0{k}_{s}'].to_3x3()@V((0,1,0))).normalized();t=0
  for k,b in((1,b1),(2,b2),(3,b3)): t+=b;setrot(f'{f}_0{k}_{s}',H@Q(ax,t)@rd(k).rotation_difference(d))
def close_thumb(s,c=0,open_=0):
  """The thumb lies beside the hand."""
  mid,acr,pr=hand_axes(s);H=carried('hand_'+s)
  d1=(mid*.86+acr*(.50+open_)+pr*.10).normalized();d2=(mid*.99+acr*(.06+open_)+pr*.07).normalized();d3=(mid*.97+acr*(-.22+open_)+pr*.07).normalized()
  for k,d in((1,d1),(2,d2),(3,d3)): setrot(f'thumb_0{k}_{s}',H@(rest[f'thumb_0{k}_{s}'].to_3x3()@V((0,1,0))).normalized().rotation_difference(d))
def curl_all(s,c,flat=0,only=None):
  for f in('index','middle','ring','pinky'):
    if only and f not in only: continue
    v=c if not isinstance(c,dict) else c.get(f,.12);v=max(v,.05);bend_finger(f,s,v*.9+.03,v*.8,v*.5)
  if not only or 'thumb' in only: close_thumb(s)
def reset():
  for b in PB: b.matrix_basis.identity()
  bpy.context.view_layer.update()

# soft shadow on the floor
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,0,0));SHADOW=bpy.context.object;bpy.data.objects.remove(SHADOW)
