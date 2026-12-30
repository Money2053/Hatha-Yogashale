exec(open('load.py').read());from mh import *;from scipy.spatial import cKDTree
z=np.load('assets/rig.npz');JN=[str(x) for x in z['joint_names']];PN=[str(x) for x in z['parameter_names']][:204]
ia=[a for a,b in PAIR];ib=[JN.index(b) for a,b in PAIR];tj=torch.tensor(conv(RJ[ia]),dtype=torch.float32)
V=torch.tensor(conv(MHR_[:NB]),dtype=torch.float32);tv=cKDTree(V.numpy())
wj=torch.tensor([.15 if any(k in b for k in('clav','neck','head')) else .4 if any(k in b for k in('index','middle','ring','pinky','thumb','ball')) else 1. for a,b in PAIR])
I=torch.zeros(1,45,requires_grad=True);P=torch.zeros(1,204,requires_grad=True);X=torch.zeros(1,72)
lim=[(int(i),float(a),float(b)) for i,a,b in zip(z['limit_parameter_index'],z['limit_min'],z['limit_max']) if i<204];li=[l[0] for l in lim];lo=torch.tensor([l[1] for l in lim]);hi=torch.tensor([l[2] for l in lim])
flex=torch.tensor([.02 if 'flexible' in n else 1. for n in PN])
opt=torch.optim.Adam([{'params':[I],'lr':.03},{'params':[P],'lr':.02}])
for k in range(500):
  v,s=m(I,P,X);j=s[0,ib,:3];lj=(((j-tj)**2).sum(1)*wj).mean()
  if k>=120:
    if k%15==0: d,n=tv.query(v[0].detach().numpy());n=torch.tensor(n);ok=torch.tensor(d<9)
    d2=((v[0]-V[n])**2).sum(1)[ok];ls=(d2/(1+d2/16)).mean()
  else: ls=torch.tensor(0.)
  r=.05*(I**2).mean()*45/10+.02*(P[0,6:]**2).sum()+2*((torch.relu(lo-P[0,li])+torch.relu(P[0,li]-hi))**2).sum()+3*(P[0,[i for i,n in enumerate(PN) if 'flexible' in n]]**2).sum()
  L=lj*.5+ls*1.5+r;opt.zero_grad();L.backward();opt.step()
  if k%60==0 or k==499: print(k,round(float(lj),3),round(float(ls),3),round(float(r),3),'height',round(float(v[0,:,1].max()-v[0,:,1].min()),1))
np.savez('shape.npz',I=I.detach().numpy(),P=P.detach().numpy(),v=v[0].detach().numpy(),s=s[0].detach().numpy())
print('identity',I.detach().numpy().round(1));print({n:round(float(P[0,i]),2) for i,n in enumerate(PN) if abs(P[0,i])>.08})
