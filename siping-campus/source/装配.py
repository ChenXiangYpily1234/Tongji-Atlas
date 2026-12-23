from pathlib import Path
import os,sys,json
import numpy as np
base=Path(__file__).resolve().parent
old=base/'渲染'
sys.path.insert(0,str(old))
os.chdir(Path(__file__).resolve().parents[1]/'.work')
from gpu import Batches
import pigeon
rng=np.random.default_rng(1957)
g=Batches()
m=np.load('site.npy')
x,y,z,k=m[:,0],m[:,1],m[:,2],m[:,12]
# Remove the extruded map outlines beneath the replacement porticos.
hide=(abs(x)<28.1)&(z>-10.4)&(z<20.1)&np.isin(k,[0,1,3,4,13,15,16,18,27])&((abs(x)>5.9)|(z<11.8))
hide|=(k==24)&(abs(x)==11)&(z>=-18.)&(z<=12.001)
# Extend the bottom library bay to meet the podium. The next floor supplies its glazing pattern.
tower=m[(abs(x)<36.4)&(z>218.)&(z<252.)&(y>=15.59)&(y<=45.01)&np.isin(k,[1,4,9,0])]
ys=tower[:,1:9:3]
lower=tower[(ys.min(1)>15.59)&(ys.max(1)<=19.65)&(ys.max(1)>16.)].copy()
lower[:,1:9:3]-=4.1
bottom=(abs(x)<36.4)&(z>218.)&(z<252.)&np.isin(k,[1,4,9,0])&(abs(m[:,1:9:3]-15.6)<.012).any(1)
for i in [1,4,7]:
    m[bottom&(abs(m[:,i]-15.6)<.012),i]=10.86
v=m[:,:9].reshape(-1,3,3)
# Only the upper balcony remains in front of the central dormitory bay.
hide|=(k==0)&(abs(x+155)<5.2)&(z>620.2)&(z<622.8)&(v[:,:,1].min(1)>7.53)&(v[:,:,1].max(1)<8.84)&(v[:,:,2].min(1)<621.1)
m=np.vstack([np.load('庭院.npy'),np.load('外立面.npy'),np.load(old/'细部.npz')['一二九运动场 · 直道与弯道标线'],lower,*np.load('正门.npz').values(),np.load(old/'核对建筑.npz')['国立柱 · 双侧基座、石柱与冠部'],np.load(old/'双柱铭文.npy'),np.load(old/'细部.npz')['大礼堂 · 雨篷下门扇及扶手'],m[~hide]]).astype('f')
from PIL import Image
with open('pbr.rgba','wb') as out:
    for j in range(8):
        def tex(part):return np.array(Image.open(Path(__file__).parent.parent/'材质'/f't{j}{part}.jpg').convert('RGB'),'f')
        diffuse=tex('Diffuse');normal=tex('nor_gl')
        value=diffuse.mean(2);value=(value-value.mean())*.89+128
        np.dstack([value,normal[:,:,0],normal[:,:,1],tex('Rough')[:,:,0]]).clip(0,255).astype('u1').tofile(out)

# Keep the stone geometry separate so a distant, hidden detail never costs the whole frame.
i=np.where(m[:,12]==28)[0].max()+1
g.add(m[:i],28)
cap=np.where(m[i:,1]>7)[0][0]
g.add(m[i:i+cap],8)
g.add(m[i+cap:],8)
static=g.n
del m
g.p.flush();g.c.flush()
tree=json.load(open('groves.json'))
variant=sorted(set(k[:-1] for k in tree))
seeds=[]
trees=[]
lod=[]
def simplified(mesh,rate):
    trunks=mesh[mesh[:,12]==14]
    leaf=mesh[mesh[:,12]!=14]
    # Distant crown facets cover the same projected leaf area.
    take=leaf[rng.choice(len(leaf),max(130,len(leaf)//rate),replace=False)].copy()
    v=take[:,:9].reshape(-1,3,3);c=v.mean(1,keepdims=True)
    v[:]=c+(v-c)*np.sqrt(rate)*1.02
    return np.vstack([trunks,take])
def xyz(m,r):
    a=m.copy()
    a[:,:9]=(a[:,:9].reshape(-1,3)@r[:,:3].T+r[:,3]).reshape(-1,9)
    return a
ref=[]
for j,key in enumerate(variant):
    close,medium,far=[np.load(key+t+'.npy') for t in '近中远']
    rare=simplified(far,max(3,len(far)//2200))
    proxy=simplified(far,max(6,len(far)//530))
    for mesh in [close,medium,far,rare,proxy]:
        n=g.n
        g.add(mesh,moving=True)
        lod.append([n,g.n-n])
    for t in '近中远':
        for r in np.array(tree[key+t],'f'):
            x,y,z=r[:,3]
            if abs(x)<26.5 and -13<z<19.7 and abs(x)>5.:
                if z<0 or abs(x)>12.0:continue
                r[2,3]=z=22.7 if z<15 else 28.3
            scale=r[1,1]
            trees.append([x,y,z,rng.uniform(.94,1.05),r[0,0],r[2,0],scale,j])
            if key.startswith('樱花'):
                pos=close[close[:,12]==21,:3]@r[:,:3].T+r[:,3]
                if -247<x<-48:seeds.extend(pos[rng.choice(len(pos),65)])
            water=np.hypot(x-160,z-427)
            if water<35 or (-241<x<-60 and 559<z<687) or (24<x<120 and 140<z<222):ref.append(xyz(far,r))
            elif water<67 or (abs(x)<43 and -20<z<243) or (abs(x+148)<46 and abs(z-426)<40):
                ref.append(xyz(rare,r))
            elif -360<x<280 and -88<z<715:ref.append(xyz(proxy,r))
print('static, trees, prototypes',static,len(trees),g.n,flush=True)
np.array(lod,'u4').tofile('lod.bin')
np.array(trees,'f').tofile('trees70.bin')
np.array([static,g.n],'u4').tofile('bounds.bin')
bird=pigeon.build()
for i in range(7):
    for j in range(3):
        b=bird['m'+str(12+(i%2)*3+j)].copy()
        b[:,12]=40+i*3+j
        g.add(b,moving=True)
g.particles(np.array(seeds),30,rng)
g.particles(np.vstack([np.tile([161.8,.251,419.45],(860,1)),np.tile([158.,.245,416.],(8300,1))]),31,rng)
g.close()
# Reflection structure reuses the same buildings and the garden, using cheaper crowns away from the lake.
prefix=['ray.bin','shade.bin']
for target,src,n in zip(prefix,['positions.bin','surfaces.bin'],[36,8]):
    with open(target,'wb') as o,open(src,'rb') as f:o.write(f.read(static*n))
with open('ray.bin','ab') as f,open('shade.bin','ab') as o:
    for j in range(0,len(ref),260):
        v=np.vstack(ref[j:j+260])
        p=v[:,:9].reshape(-1,3,3)
        norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
        p.tofile(f)
        np.rint(np.c_[v[:,9:13],128+127*norm,np.zeros(len(v))]).clip(0,255).astype('u1').tofile(o)
print('reflection',Path('ray.bin').stat().st_size//36,flush=True)
