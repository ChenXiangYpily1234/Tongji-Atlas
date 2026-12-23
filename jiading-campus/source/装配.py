from 几何 import *
import os,shutil
from PIL import Image
from gpu import Batches
import pigeon,泛舟,风与水
os.chdir(work)
rng=np.random.default_rng(1907)
def gpu_format(a):
    return a[:,[0,2,1,6,8,7,3,5,4,9,10,11,12]]
if not Path('pbr.rgba').exists():
    with open('pbr.rgba','wb') as out:
        for j in range(8):
            def tex(s):return np.array(Image.open(src.parent/'材质'/f't{j}{s}.jpg').convert('RGB'),'f')
            v=tex('Diffuse').mean(2);n=tex('nor_gl')
            np.dstack([(v-v.mean())*.89+128,n[:,:,:2],tex('Rough')[:,:,0]]).clip(0,255).astype('u1').tofile(out)
g=Batches()
g.add(gpu_format(np.vstack(list(np.load('校园.npz').values()))),55)
nf=g.n
trees=np.load('园林.npy')
lod=[]
np.array(trees,'f').tofile('trees70.bin')
def sample(m,n):
    a=m[m[:,12]==14];b=m[m[:,12]!=14]
    q=b[rng.choice(len(b),n,replace=False)].copy()
    v=q[:,:9].reshape(-1,3,3);c=v.mean(1,keepdims=True)
    v[:]=c+(v-c)*np.sqrt(len(b)/n)*1.04
    return np.vstack([a,q])
g.c.flush();g.p.flush()
for old,new in [('positions','ray'),('surfaces','shade')]:shutil.copyfile(old+'.bin',new+'.bin')
with open('ray.bin','ab') as rp, open('shade.bin','ab') as rc:
    for j,key in enumerate(['香樟1','梧桐1','银杏0','樱花2','水杉0','红枫1']):
        a,b,c=[np.load(key+t+'.npy') for t in '近中远']
        d=sample(c,1300);e=sample(c,265)
        for m in [a,b,c,d,e]:
            start=g.n;g.add(m,moving=True);lod.append([start,g.n-start])
        for x,h,y,tone,u,v,s,idx in trees[trees[:,7]==j]:
            if abs(x)>460 or abs(y)>450:continue
            p=e[:,:9].reshape(-1,3,3)@np.array([[u,0,v],[0,s,0],[-v,0,u]],'f')+np.array([x,h,y],'f')
            p.tofile(rp)
            norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);norm/=np.maximum(1e-8,np.linalg.norm(norm,axis=1,keepdims=True))
            np.rint(np.c_[e[:,9:13],128+127*norm,np.zeros(len(e))]).clip(0,255).astype('u1').tofile(rc)
np.array(lod,'u4').tofile('lod.bin')
boat=g.n
boat_parts=泛舟.build()
for j,part in enumerate(boat_parts):
    g.add(gpu_format(parts[part]),moving=True,joint=j+1)
# Five additional full boat silhouettes are baked from the same original boat
# mesh and placed across the lake.  The lead boat keeps the keyed paddle motion
# above, while the companion boats preserve a readable six-team formation in
# the sunset wide shot.
fleet=[(-224.,92.,-.18),(-211.,96.,.06),(-198.,92.,.20),(-219.,108.,-.10),(-202.,108.,.14)]
for wx,wy,ang in fleet:
    c,s=np.cos(ang),np.sin(ang)
    for part in boat_parts:
        dup=gpu_format(parts[part]).copy()
        v=dup[:,:9].reshape(-1,3,3)
        # gpu_format stores vertices as east, height, north.
        x=v[:,:,0].copy(); z=v[:,:,2].copy()
        v[:,:,0]=c*x-s*z+wx
        v[:,:,2]=s*x+c*z+wy
        g.add(dup,moving=False,joint=0)
np.array([nf,g.n,boat],'u4').tofile('bounds.bin')
# 坐标交换。按列传入 Metal，逐帧取样，快门期间做线性插值。
transforms=np.array([风与水.action(t/30) for t in range(3001)],'f')
transforms[:,:,[0,2,1,3],:][:,:,:,[0,2,1,3]].swapaxes(2,3).tofile('paddle.bin')
bird=pigeon.build()
for i in range(7):
    for j in range(3):
        b=bird['m'+str(12+(i%2)*3+j)].copy();b[:,12]=40+i*3+j
        g.add(b,moving=True)
petals=np.c_[rng.normal(-142,3.8,4200),rng.uniform(3,6,4200),rng.uniform(-64,19,4200)]
g.particles(petals,30,rng)
g.close()
print(nf,len(trees),'static and instances',flush=True)
