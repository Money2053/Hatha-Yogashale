import json,base64,gzip,sys,numpy as np
from playwright.sync_api import sync_playwright
A=dict(sex='male',height=175,weight=70,muscle=100,skin='#96694C',hair='short',hairColor='#1b1412',beard='none',top='none',topColor='#5D7F93',bottom='shorts',bottomColor='#263F34');A.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
D=json.load(open('/home/claude/builder/d.json'));N,NB,T,B=D['n'],D['nb'],D['t'],len(D['bones']);raw=gzip.decompress(base64.b64decode(D['data']))
o=21*N*6;ref=raw[o:o+N*6];o+=N*6;wi=raw[o:o+N*4];o+=N*4;wb=raw[o:o+N*4];o+=N*4;o+=len(D['poses'])*B*14;tri=raw[o:o+T*6]
# softer passage of the skin from trunk to arm and from trunk to thigh, so that wide movements do not fold it
R=np.frombuffer(ref,'<i2').reshape(-1,3)/18000;WI=np.frombuffer(wi,'u1').reshape(-1,4).astype(int);WB=np.frombuffer(wb,'u1').reshape(-1,4)/255;TR=np.frombuffer(tri,'<u2').reshape(-1,3).astype(int);DW=np.zeros((N,B))
for j in range(4): np.add.at(DW,(np.arange(N),WI[:,j]),WB[:,j])
import scipy.sparse as sp
E_=np.concatenate([TR[:,[0,1]],TR[:,[1,2]],TR[:,[2,0]]]);AD=sp.coo_matrix((np.ones(len(E_)*2),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),shape=(N,N)).tocsr();AD.data[:]=1;DG=np.maximum(1,np.asarray(AD.sum(1)).ravel())
ax=abs(R[:,0]);el=lambda c,r:np.clip(1.6-1.6*(((ax-c[0])/r[0])**2+((R[:,1]-c[1])/r[1])**2+((R[:,2]-c[2])/r[2])**2),0,1)
m=np.maximum(el((.150,.0,1.215),(.105,.14,.165)),el((.100,-.01,.855),(.15,.17,.17)));m[NB:]=0
for k in range(int(__import__('os').environ.get('IT','60'))): DW+=(AD@DW/DG[:,None]-DW)*(m*.8)[:,None]
t_=np.clip((float(__import__('os').environ.get('WAIST','.93'))-R[:,2])/.11,0,1);t_=t_*t_*(3-2*t_)   # the waistband stays with the pelvis
for n_ in('thigh_l','thigh_r'): k_=D['bones'].index(n_);mv=DW[:,k_]*(1-t_);DW[:,k_]-=mv;DW[:,D['bones'].index('pelvis')]+=mv
b_=np.clip((R[:,2]-.905)/.095,0,1);b_=b_*b_*(3-2*b_);b_[(R[:,2]<.6)|(ax>.2)]=1   # BELT: hips and shorts follow the pelvis, not the spine
for n_ in('spine_01','spine_02','spine_03'): k_=D['bones'].index(n_);mv=DW[:,k_]*(1-b_);DW[:,k_]-=mv;DW[:,D['bones'].index('pelvis')]+=mv
ix=np.argsort(-DW,1)[:,:4];w4=np.take_along_axis(DW,ix,1);bad=DW.sum(1)<.01;w4=w4/np.maximum(w4.sum(1,keepdims=True),1e-9);w4[bad]=WB[bad];ix[bad]=WI[bad];wi=ix.astype('u1').tobytes();wb=np.round(w4*255).astype('u1').tobytes()
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.goto('file:///home/claude/builder/et.html')
  r=g.evaluate("async(A)=>{const E=await makeEngine(DATA);const i=E.avatar(A);E.picture('sukhasana',{w:200,h:200});return [i,[...E.stats().rest]]}",A)
print(r[0]);rest=np.array(r[1]);pq=np.load('/home/claude/hyp/pq.npy')
r_=rest.reshape(-1,3).copy();m_=np.clip(1.5-1.5*((ax/.055)**2+((R[:,2]-.735)/.075)**2),0,1);m_[NB:]=0   # CROTCH: the cloth closes in a soft line
for k in range(60): r_+=(AD@r_/DG[:,None]-r_)*(m_*.8)[:,None]
rest=r_.ravel()
buf=ref+np.round(rest*16000).astype('<i2').tobytes()+wi+wb+tri+pq.tobytes()
KJ=json.load(open('/home/claude/hyp/keys.json'));bn_=D['bones'];UVZ=np.load('/home/claude/hyp/uv.npz');buf+=UVZ['src'].tobytes()+UVZ['uv'].tobytes()+UVZ['ts'].tobytes();head=json.dumps(dict(ns=len(UVZ['src']),n=N,nb=NB,t=T,bones=bn_,ex=D['ex'],f=len(pq),steps=1,rest=[KJ['rest'][b] for b in bn_],par=[bn_.index(KJ['par'][b]) if KJ['par'][b] else -1 for b in bn_],keys=KJ['keys']),separators=(',',':')).encode();out=len(head).to_bytes(4,'little')+head+buf
z=gzip.compress(out,9);open('/home/claude/hatha-yogashale/public/hatha/body.bin','wb').write(z);print(len(z),N,NB,T,B)
np.save('/home/claude/hyp/ref.npy',np.frombuffer(ref,'<i2').reshape(-1,3)/18000);np.save('/home/claude/hyp/rest.npy',rest.reshape(-1,3));json.dump(D['bones'],open('/home/claude/hyp/bones.json','w'))
