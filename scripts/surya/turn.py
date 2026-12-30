"""Turns the positions written by scripts/figures/surya.py by 90 degrees for scripts/surya/export.py. usage: turn.py w"""
import numpy as np,json,sys
a=np.load('/home/claude/surya/pq.npy').astype(float).reshape(-1,52,7)/32000
s=np.sqrt(.5);w,x,y,z=[a[...,i] for i in range(4)];p,q=s,-s   # turned by -90 degrees round the vertical
o=np.stack([p*w-q*z,p*x-q*y,p*y+q*x,p*z+q*w,a[...,5],-a[...,4],a[...,6]],-1)
o=np.round(o*32000).clip(-32767,32767).astype('<i2').reshape(len(a),-1)
if len(sys.argv)>1: np.save('/tmp/spq.npy',o)
else: b=np.load('/tmp/spq_live.npy');d=np.minimum(np.abs(o.astype(int)-b),np.abs(o.astype(int)+b));print(o.shape,b.shape,d.max(),d.mean())
