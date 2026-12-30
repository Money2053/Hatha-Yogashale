import numpy as np,sys;from PIL import Image;from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
R=2048;L=np.load('assets/lod1.npz');F=L['faces'];TC=L['texcoords'];TF=L['texcoord_faces'];v=np.load('keys.npz')['v'][0]/100+np.array([0,-.0052,.060])   # x left, y up, z forward
import os
if not os.path.exists('texels.npz'):
  PX=[];FI=[];BB=[]
  for f in range(len(F)):
    q=TC[TF[f]]*R;q[:,1]=R-q[:,1];x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int);X,Y=np.meshgrid(np.arange(max(x0,0),min(x1,R-1)+1),np.arange(max(y0,0),min(y1,R-1)+1));X=X.ravel();Y=Y.ravel()
    a,b,c=q;de=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(de)<1e-9: continue
    u=((b[1]-c[1])*(X+.5-c[0])+(c[0]-b[0])*(Y+.5-c[1]))/de;w=((c[1]-a[1])*(X+.5-c[0])+(a[0]-c[0])*(Y+.5-c[1]))/de;t=1-u-w;k=(u>-.02)&(w>-.02)&(t>-.02)
    if k.any(): PX.append(np.stack([X[k],Y[k]],1));FI.append(np.full(k.sum(),f));BB.append(np.stack([u[k],w[k],t[k]],1))
  np.savez('texels.npz',px=np.concatenate(PX),f=np.concatenate(FI),b=np.concatenate(BB).astype('f4'))
T=np.load('texels.npz');px,fi,bb=T['px'],T['f'],T['b'];P=(v[F[fi]]*bb[...,None]).sum(1)
VN=np.zeros_like(v);n=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);[np.add.at(VN,F[:,i],n) for i in range(3)];VN/=np.linalg.norm(VN,axis=1,keepdims=True);Nn=(VN[F[fi]]*bb[...,None]).sum(1)
im=np.asarray(Image.open('skin.png').convert('RGB').resize((R,R),3)).astype(float);np.save('off.npy',1);c=im[px[:,1],px[:,0]].copy();al=np.full(len(c),255.)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,k:a+(np.asarray(b)-a)*k[:,None]
x,y,z=P.T;ax=np.abs(x);rng=np.random.default_rng(3);ns=rng.standard_normal((R,R));ns2=gaussian_filter(ns,1.2);ns2/=ns2.std();ns3=gaussian_filter(ns,14);ns3/=ns3.std();g1,g2,g0=[a[px[:,1],px[:,0]] for a in(ns2,ns3,ns)]
body=np.median(c[(y>1.05)&(y<1.3)&(ax<.12)],0);print('skin tone',body)
# one even tone over head and neck, warmer cheeks, lips and ears
hd=S(1.36,1.42,y);c=mix(c,np.repeat((body*[1.03,1.0,.98])[None],len(c),0)+g2[:,None]*2.2,hd)
def spot(cx,cy,r,col,k): 
  global c;d=np.hypot(ax-cx,y-cy)/r;c=mix(c,col,k*np.exp(-d*d*1.5)*(z>.05)*hd)
spot(.045,1.492,.026,body*[1.05,.93,.91],.45);spot(0,1.497,.016,body*[1.08,.9,.88],.5);c=mix(c,body*[1.07,.88,.86],.5*S(.070,.078,ax)*(y>1.46)*(y<1.55))
EY,EX,MY=1.5275,.0303,1.4655
# lips
wx=np.clip(ax/.0225,0,1);up=.0068*(1-wx**2.2)*(1-.28*np.exp(-(ax/.0035)**2));lo=.0085*(1-wx**2.4);dy=y-MY+.0010*wx**2
k=np.where(dy>0,1-S(up*.7,up*1.15+1e-5,dy),1-S(lo*.65,lo*1.15+1e-5,-dy))*(ax<.0232)*(z>.09);c=mix(c,body*[.95,.74,.72],k*.62);c=mix(c,body*[.50,.30,.30],np.exp(-(dy/.0011)**2)*(ax<.0225)*(z>.09)*.9)
# inside of the mouth: everything behind the lips
fz=np.interp(ax,np.linspace(0,.026,14),[np.percentile(z[(np.abs(ax-q)<.0025)&(np.abs(y-MY)<.010)],99.5) for q in np.linspace(0,.026,14)]);ins_=(ax<.0215)&(np.abs(y-MY)<.0080)&(z<fz-.0050)&(z>.03);print('mouth texels',ins_.sum());c=mix(c,[132,52,50],ins_*1.)
# eyes: white, iris, pupil, light, lids, lashes
ex=(ax-EX)/.0132;ey=y-EY;top=.0047*np.clip(1-ex**2,0,1)**.62;bot=.0040*np.clip(1-ex**2,0,1)**.75;ins=np.minimum(top-ey,ey+bot);fr=(z>.075)&(np.abs(ex)<1.15)
o=S(-.0002,.0005,ins)*fr*(np.abs(ex)<1);wh=np.array([208,199,192.]);d=np.hypot(ax-EX+.0002,ey-.0004)
e=np.repeat(wh[None],len(c),0);e=mix(e,[150,128,120],S(.6,1,np.abs(ex))*.55);e=mix(e,np.array([60,34,20.]),1-S(.0056,.0062,d));e=mix(e,np.array([92,56,32.]),(1-S(.0042,.0052,d))*S(.0026,.0034,d)*.7);e=mix(e,[10,7,6],1-S(.0022,.0027,d));e=mix(e,e*.62,1-S(0,.0024,top-ey))
hx=np.hypot(x-np.sign(x)*EX+.0018,ey-.0024);e=mix(e,[250,250,250],1-S(.0006,.0011,hx));c=mix(c,e,o)
c=mix(c,[34,20,15],np.exp(-((ey-top-.0002)/.00075)**2)*fr*(np.abs(ex)<1.06)*.92);c=mix(c,body*[.72,.55,.50],np.exp(-((ey+bot+.0002)/.0007)**2)*fr*(np.abs(ex)<1)*.55);c=mix(c,body*[.72,.62,.60],np.exp(-((ey-top-.0042)/.0011)**2)*fr*.45)
# brows
t=(ax-.0125)/.0385;by=1.5425+.0052*np.sin(np.clip(t,0,1)*2.3)-.0032*np.clip(t,0,1)**2;w=.0048*(1-.55*np.clip(t,0,1))*S(0,.10,t)*S(1,.85,t) if 0 else .0036*(1-.62*np.clip(t,0,1))*S(0,.10,t)*(1-S(.85,1,t));k=(1-S(w*.45+1e-6,w*1.25+1e-5,np.abs(y-by)))*(t>0)*(t<1)*(z>.05);c=mix(c,[38,25,19],np.clip(k*(.86+.22*g1),0,.95))
# hair: short, with a natural line at forehead, temples, ears and neck
an=np.arctan2(ax,z-.035)   # 0 in front, pi behind
ln=np.interp(an,[0,.35,.70,.95,1.15,1.30,1.42,1.56,1.66,2.05,2.25,2.6,3.2],[1.585,1.584,1.580,1.566,1.552,1.534,1.508,1.510,1.526,1.524,1.492,1.460,1.452]);h=S(-.005,.007,y-ln+g1*.0016);ear=(np.hypot((z-.008)/.024,(y-1.490)/.036)<1)&(ax>.069);h=h*(1-ear)
hc=np.array([27,20,17.])*(1+.22*g1[:,None]+.10*g0[:,None]);c=mix(c,np.clip(hc,6,70),h*.97);al=255-h*127
im[px[:,1],px[:,0]]=c;A=np.full((R,R),255.);A[px[:,1],px[:,0]]=al;got=np.zeros((R,R),bool);got[px[:,1],px[:,0]]=True;i=edt(~got,return_distances=False,return_indices=True);im=im[i[0],i[1]];A=A[i[0],i[1]]
Image.fromarray(np.dstack([np.clip(im,0,255),A]).astype('u1')).save('skin2.png')
# the same hairline for the vertices: hair has a little height
vx=np.abs(v[:,0]);an=np.arctan2(vx,v[:,2]-.035);ln=np.interp(an,[0,.35,.70,.95,1.15,1.30,1.42,1.56,1.66,2.05,2.25,2.6,3.2],[1.585,1.584,1.580,1.566,1.552,1.534,1.508,1.510,1.526,1.524,1.492,1.460,1.452]);hv=S(0,.03,v[:,1]-ln)*(1-((np.hypot((v[:,2]-.008)/.029,(v[:,1]-1.490)/.042)<1)&(vx>.062)));np.save('hairv.npy',hv)
