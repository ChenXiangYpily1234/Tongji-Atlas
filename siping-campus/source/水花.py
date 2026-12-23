"""水门的细流、两次出入水的水冠和两条鱼身上被带起的水滴，位置由着色器随时间更新。"""
import numpy as np
from pathlib import Path
wd=Path(__file__).resolve().parent.parent/'.work'
def surface(n,m,count):
    q=np.stack(np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1),np.arange(count)),axis=-1)
    return np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[1:,1:],q[:-1,1:],q[:-1,:-1]],-2).reshape(-1,3,3)
rng=np.random.default_rng(2027)
jets=surface(160,8,12)
crests=surface(184,17,4)
drops=np.repeat(rng.random((4*820,1,3)),3,axis=1)
beads=np.repeat(rng.random((2*520,1,3)),3,axis=1)
xyz=np.concatenate([jets,crests,drops,beads])
col=np.full((len(xyz),8),255,'u1')
col[:,3]=np.repeat([78,79,80,81],[len(jets),len(crests),len(drops),len(beads)])
col[:,7]=np.repeat([0,0,0,1,2,3,0,1],[len(jets),len(crests)]+[820]*4+[520]*2)
xyz.astype('f').tofile(wd/'ribbon.xyz');col.tofile(wd/'ribbon.rgb')
