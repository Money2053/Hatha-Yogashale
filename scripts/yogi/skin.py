import numpy as np,bpy,sys;from mathutils.bvhtree import BVHTree;from mathutils import Vector;from mh import *;from PIL import Image
S=np.load('shape.npz');V=S['v'];L=np.load('assets/lod1.npz');F=L['faces'];TC=L['texcoords'];TF=L['texcoord_faces']
import gzip,base64,json
D=json.load(open('/home/claude/builder/d.json'));N,B=D['n'],len(D['bones']);raw=gzip.decompress(base64.b64decode(D['data']));o=21*N*6+N*6+N*8+len(D['poses'])*B*14;TR=np.frombuffer(raw[o:o+D['t']*6],'<u2').reshape(-1,3).astype(int)
U=np.load('/home/claude/hyp/uv.npz');src,uv,ts=U['src'],U['uv'],U['ts'];print({k:(U[k].shape,U[k].dtype,U[k].min(),U[k].max()) for k in U.files})
bt=(TR<NB).all(1);T2=TR[bt];TS2=ts.reshape(-1,3)[bt];M=conv(MHR_);bv=BVHTree.FromPolygons(M.tolist(),T2.tolist())
UV=uv.reshape(-1,2)/65535. if uv.max()>2 else uv.reshape(-1,2)
def bary(p,t):
  a,b,c=M[T2[t,0]],M[T2[t,1]],M[T2[t,2]];v0,v1,v2=b-a,c-a,p-a;d00=(v0*v0).sum(-1);d01=(v0*v1).sum(-1);d11=(v1*v1).sum(-1);d20=(v2*v0).sum(-1);d21=(v2*v1).sum(-1);de=d00*d11-d01**2+1e-12;v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;return np.clip(np.stack([1-v-w,v,w],-1),0,1)
MN=np.zeros_like(M);n=np.cross(M[T2[:,1]]-M[T2[:,0]],M[T2[:,2]]-M[T2[:,0]]);[np.add.at(MN,T2[:,i],n) for i in range(3)]
VN=np.zeros_like(V);n2=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);[np.add.at(VN,F[:,i],n2) for i in range(3)];VN/=np.linalg.norm(VN,axis=1,keepdims=True)+1e-9;tn=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def near(P,Nn):
  out=np.zeros(len(P),int);pt=np.zeros((len(P),3));ds=np.zeros(len(P))
  for i,(p,q) in enumerate(zip(P,Nn)):
    l,nn,t,d=bv.find_nearest(p.tolist())
    if tn[t]@q<.1:
      best=None
      for l2,n3,t2,d2 in bv.find_nearest_range(p.tolist(),d+2.5):
        if tn[t2]@q>.3 and (best is None or d2<best[3]): best=(l2,n3,t2,d2)
      if best: l,nn,t,d=best
    out[i]=t;pt[i]=l;ds[i]=d
  return out,pt,ds
t,p,d=near(V,VN);b=bary(p,t);REF=(MHREF[T2[t]]*b[...,None]).sum(1);print('distance cm',np.percentile(d,[50,90,99,100]))
# separate parts: eyes, teeth, lashes
import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components
e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]);nc,lab=connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)
for c in range(nc): k=lab==c;print(c,k.sum(),V[k].min(0).round(1),V[k].max(0).round(1))
print('MH eye part ref',MHREF[NB:].min(0),MHREF[NB:].max(0),'MH eyes rest',conv(MHR_[NB:]).min(0),conv(MHR_[NB:]).max(0))
# texture
R=int(sys.argv[1]);tx=np.asarray(Image.open('/home/claude/hatha-yogashale/public/hatha/skin.webp').convert('RGB')).astype(float);H,Wd=tx.shape[:2];print('skin',tx.shape)
img=np.zeros((R,R,3));got=np.zeros((R,R),bool);P3=[];N3=[];PX=[]
for f in range(len(F)):
  q=TC[TF[f]]*[R,R];q[:,1]=R-q[:,1];x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int);X,Y=np.meshgrid(np.arange(max(x0,0),min(x1,R-1)+1),np.arange(max(y0,0),min(y1,R-1)+1));X=X.ravel();Y=Y.ravel()
  a,b_,c=q;de=(b_[1]-c[1])*(a[0]-c[0])+(c[0]-b_[0])*(a[1]-c[1])
  if abs(de)<1e-9: continue
  u=((b_[1]-c[1])*(X+.5-c[0])+(c[0]-b_[0])*(Y+.5-c[1]))/de;v=((c[1]-a[1])*(X+.5-c[0])+(a[0]-c[0])*(Y+.5-c[1]))/de;w=1-u-v;k=(u>-.02)&(v>-.02)&(w>-.02)
  if not k.any(): continue
  bb=np.stack([u[k],v[k],w[k]],1);P3.append(bb@V[F[f]]);N3.append(bb@VN[F[f]]);PX.append(np.stack([X[k],Y[k]],1))
P3=np.concatenate(P3);N3=np.concatenate(N3);PX=np.concatenate(PX);print('texels',len(P3))
t,p,d=near(P3,N3);b=bary(p,t);uu=(UV[TS2[t]]*b[...,None]).sum(1);x=np.clip(uu[:,0]*Wd-.5,0,Wd-1.001);y=np.clip((1-uu[:,1])*H-.5 if '--flip' not in sys.argv else uu[:,1]*H-.5,0,H-1.001);xi=x.astype(int);yi=y.astype(int);fx=(x-xi)[:,None];fy=(y-yi)[:,None]
col=(tx[yi,xi]*(1-fx)+tx[yi,xi+1]*fx)*(1-fy)+(tx[yi+1,xi]*(1-fx)+tx[yi+1,xi+1]*fx)*fy;img[PX[:,1],PX[:,0]]=col;got[PX[:,1],PX[:,0]]=True
from scipy.ndimage import distance_transform_edt as edt
i=edt(~got,return_distances=False,return_indices=True);img=img[i[0],i[1]];Image.fromarray(img.astype('u1')).save('skin.png');np.savez('ref.npz',ref=REF,lab=lab)
Image.fromarray(img.astype('u1')).resize((700,700)).save('/tmp/p/skin.png')
