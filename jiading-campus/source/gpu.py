import struct
import numpy as np
class Batches:
 def __init__(self):
  self.p=open('positions.bin','wb');self.c=open('surfaces.bin','wb')
  self.b=open('groups.bin','wb');self.n=0
 def add(self,m,step=40,moving=False,smooth=None,joint=0):
  if not len(m):return
  m=np.asarray(m,'f');v=m[:,:9].reshape(-1,3,3)
  norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);s=np.linalg.norm(norm,axis=1)
  assert np.isfinite(m).all()
  ok=(s>1e-8)&(m[:,12]>=0)
  if not np.any(ok):return
  m=m[ok];v=v[ok];norm=norm[ok]/s[ok,None]
  cell=np.floor(v.mean(1)[:,[0,2]]/step).astype(int)@[1,10000] if not moving else np.zeros(len(m))
  order=cell.argsort(kind='stable')
  if smooth is not None:
   if not hasattr(self,'last'):
    with open('corner.bin','wb') as f: np.array([self.n*3],'u4').tofile(f)
    self.last=self.n
   assert self.last==self.n
   with open('corner.bin','ab') as f: np.rint(127*smooth[ok][order]).astype('i1').tofile(f)
   self.last+=len(v)
  v=np.ascontiguousarray(v[order]);v.tofile(self.p)
  data=np.c_[m[:,9:13].clip(0,255),127*norm+128,np.full(len(v),joint)]
  np.round(data[order]).astype('u1').tofile(self.c)
  for q in np.split(np.arange(len(order)),np.where(np.diff(cell[order]))[0]+1):
   p=v[q[0]:q[-1]+1].reshape(-1,3)
   a,b=p.min(0),p.max(0)
   self.b.write(struct.pack('<II4f',self.n,len(q),*((a+b)*.5),np.linalg.norm(a-b)*.5+.65 if not moving else -1))
   self.n+=len(q)
 def close(self):
  assert self.n<2**30
  for f in (self.p,self.c,self.b):f.close()
  print(self.n,'triangles')
 def particles(self,origin,k,rng):
  n=len(origin)
  np.repeat(np.asarray(origin,'f'),18 if k==30 else 3,axis=0).tofile(self.p)
  rgb=(255,185,206) if k==30 else (221,237,241)
  data=np.empty((n,8),'u1');data[:,:3]=rgb;data[:,3]=k
  data[:,4:]=rng.integers(0,256,(n,4))
  if k==30:
   data=np.repeat(data,6,axis=0)
   data[:,7]=np.tile(np.arange(6),n)
   n*=6
  data.tofile(self.c)
  self.b.write(struct.pack('<II4f',self.n,n,0,0,0,-1));self.n+=n
