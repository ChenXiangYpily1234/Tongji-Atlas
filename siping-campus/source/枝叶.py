"""在前导白鸽的喙尖生成有叶脉的新枝，与鸽子共用飞行姿态。"""
from pathlib import Path
import os
from math import sin,cos,pi
import numpy as np
src=Path(__file__).resolve().parent
old=src/'渲染'
os.chdir(src.parent/'.work')
v=[];colors=[];rng=np.random.default_rng(23)
def quad(a,b,c,d,col):
    v.extend([[a,b,c],[c,d,a]]);colors.extend([col,col])
def stick(a,b,r,tip,col):
    axis=b-a;u=np.cross(axis,[0,1,0]);u/=np.linalg.norm(u)
    w=np.cross(axis,u);w/=np.linalg.norm(w)
    V=[u*cos(a)+w*sin(a) for a in np.arange(7)*2*pi/7]
    for j,x in enumerate(V):
        y=V[j-1];quad(a+r*x,a+r*y,b+tip*y,b+tip*x,col)
def leaf(base,d,tilt):
    l=np.linalg.norm(d)
    normal=np.array([-cos(tilt),.48*sin(tilt),sin(tilt)])
    ax=np.cross(normal,d/l);ax/=np.linalg.norm(ax)
    n=np.cross(d/l,ax)
    tone=np.array([88.,136.,47.])*rng.uniform(.8,1.24)
    for i,t in enumerate(np.linspace(.001,.999,14)):
        width=l*(.176+.007*(i%2))*sin(t*pi)**.88*(1.22-.4*t)
        m=base+t*d+n*l*(.096*sin(pi*t)-.068*t*t)+ax*l*.052*sin(t*pi)
        curr=[m+ax*w*width-n*abs(w)*width*(.24+.28*t) for w in (-1,-.053,.053,1)]
        if i>0:
            for k in range(3):
                quad(last[k],curr[k],curr[k+1],last[k+1],tone*[.857,1.47,1.074][k]*(.82+.21*sin(t*pi)))
        last=curr
twig=np.array([[-.045,.016,.151],[.002,.027,.161],[.044,.035,.182],[.089,.043,.196],[.133,.066,.209],[.164,.071,.221]])
for i in range(len(twig)-1):
    stick(twig[i],twig[i+1],.00197-i*.00023,.00174-i*.00023,[107,86,46])
for j,(start,x,y,z,tilt) in enumerate([(2,.032,.033,.03,.85),(2,.04,-.035,.019,.41),(3,.037,.057,.013,.31),(3,.057,-.025,.033,1.3),(4,.056,.036,.01,1.17),(4,.062,-.016,.04,.19),(5,.049,.003,.032,.98)]):
    a=twig[start];d=np.array([x,y,z])
    b=a+d*.183
    stick(a,b,.00093,.00068,[115,119,58]);leaf(b,d*.817,tilt)
p=np.array(v,'f')
n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-15)
data=np.c_[colors,np.full(len(p),71),127*n+128,np.zeros(len(p))].clip(0,255).astype('u1')
s=np.fromfile(old/'close.rgb','u1').reshape(-1,8)
xyz=np.fromfile(old/'close.xyz','f').reshape(-1,3,3)
keep=s[:,3]>71
from 白鸽 import bird
def norm(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def smooth(v):
    # Area-weighted normals shared only by coincident corners within an anatomical part.
    _,ix=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
    idx=ix.ravel()
    fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    sumv=np.stack([np.bincount(idx,weights=w.repeat(3)) for w in fn.T],1)
    return norm(sumv[idx]).reshape(-1,3,3)
models=[p];inks=[data];attrs=[np.concatenate([smooth(p),np.zeros(p.shape[:2]+(2,))],2)]
for j,(arr,uv) in enumerate(bird(True)):
    xyz0=arr[:,:9].reshape(-1,3,3)
    valid=np.linalg.norm(np.cross(xyz0[:,1]-xyz0[:,0],xyz0[:,2]-xyz0[:,0]),axis=1)>1.e-12
    xyz0=xyz0[valid];uv=uv[valid]
    models.append(xyz0)
    N=smooth(xyz0);attrs.append(np.concatenate([N,uv],2))
    inks.append(np.c_[arr[valid,9:12],np.full(len(N),40+j),127*norm(N.mean(1))+128,np.zeros(len(N))])
xyz=xyz[keep];s=s[keep];ka=s[:,3]
normal=np.repeat(((s[:,4:7].astype('f')-128.)/127.)[:,None,:],3,1)
for k in [72,73]:
    for part in [0,1,2,3,4]:
        sel=(ka==k)&(s[:,7]==part)
        normal[sel]=smooth(xyz[sel])
models.append(xyz);inks.append(s)
attrs.append(np.concatenate([normal,np.zeros(normal.shape[:2]+(2,))],2))
np.vstack(models).astype('f').tofile('hero.xyz')
np.vstack(inks).clip(0,255).astype('u1').tofile('hero.rgb')
np.vstack(attrs).astype('f').tofile('hero.uv')
print([len(v) for v in models])
