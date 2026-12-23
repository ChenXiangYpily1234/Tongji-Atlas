"""嘉定校区 · 100 秒原生重建镜头。

本版直接生成 3000 个相机帧，不读取原片帧，也不做时间拉伸。
坐标仍沿用工程的东、高、北顺序。
"""
import csv, os
from pathlib import Path
from math import pi
import numpy as np

root = Path(__file__).resolve().parents[1]
work = root / '.work'
os.chdir(work)
fps = 30
frames, cuts, names = [], [], []

def shot(name, seconds, a, b, target, end, mm, blur, exposure=1., focus=None, arc=(0,0,0), bend=.08, ident=None):
    start = len(frames)
    n = round(seconds * fps)
    cuts.append(start); names.append(name)
    u = np.linspace(0., 1., n, endpoint=False)[:, None]
    u = u - bend*np.sin(2*pi*u)/(2*pi)
    eye = (1-u)*np.asarray(a,float) + u*np.asarray(b,float) + 4*u*(1-u)*np.asarray(arc,float)
    aim = (1-u)*np.asarray(target,float) + u*np.asarray(end,float)
    ray = aim-eye
    yaw = np.unwrap(np.arctan2(ray[:,0], ray[:,2]))
    pitch = np.arctan2(ray[:,1], np.hypot(ray[:,0], ray[:,2]))
    depth = np.linalg.norm(ray,axis=1) if focus is None else (1-u)*focus[0]+u*focus[1]
    cx,_,cz = (.65*eye+.35*aim).mean(0)
    area = max(91., np.linalg.norm(ray,axis=1).max()*2.32)
    ident = float(ident if ident is not None else 60+len(cuts)-1)
    for i in range(n):
        frames.append([*eye[i], yaw[i], pitch[i], mm, float(depth[i]), blur, exposure,
                       (start+i)/fps, ident, cx, cz, area])

# 00–20 s 入口与四栋地标
shot('嘉园广场 · 降落至校名石',3,(-158,13.2,-244),(-145.8,4.1,-243),(-131.3,2.3,-225.6),(-132.52,2.86,-227.39),37,.00022,1.015,arc=(.18,-.8,-.6),ident=6)
shot('岩面上的同济大学',1.5,(-140.01,2.21,-233.49),(-137.62,3.26,-235.45),(-133.24,2.91,-228.38),(-133.44,2.86,-228.32),43,.00148,1.03,ident=7)
shot('国旗—四座大楼 · 一镜到底',15.5,
     (-74,13.7,-169),(145,31,-372),
     (-79.5,18.52,-151.9),(54,9,-319),
     31,.00018,1.015,arc=(10,3,5),bend=.05,ident=8)

# 20–35 s 中轴与图书馆建立空间关系
shot('承前门框景',2,(-129,36,-193),(-115,42,-183),(-133,10,-81),(-138,8,-77),38,.00024,ident=13)
shot('中央大道与平行桥',3,(-29,21,-66),(-12,11.3,-41),(17,4,10),(58,8,67),32,.00024,ident=14)
shot('仰望星空与过街连廊',3,(90.2,3.2,128.1),(101.7,2.26,145.4),(120.7,10.9,173),(122.55,9.72,176),28,.00022,ident=15)
shot('天井映云',2,(118.45,1.02,169.4),(121.94,1.42,176.15),(120.4,17.7,173.71),(123.32,18,177.72),12,.00026,1.09,ident=16)
shot('教学区空中回望',2.5,(255,117,280),(220,104,295),(104,4,162),(89,5,145),27,.00012,1.,arc=(3,2,3),ident=17)
shot('图书馆与济海',2.5,(-211,8.6,69),(-172,13.7,68),(-176,31,232),(-172,31,230),31,.00017,1.03,arc=(-1,-1.2,-3),ident=18)

# 35–52 s 图书馆幕墙与两侧电梯逐层实化
shot('图书馆 · 入口—左转—电梯—中庭—14层一镜到底',17,
     (-205,7.0,198),(255,164,280),
     (-174,12.0,220),(104,3,162),
     28,.00022,1.02,arc=(18,8,6),bend=.04,ident=55)

# 52–68 s 济海、桥、林荫与落日过渡
shot('济海水上振翅',2,(-232,1.12,74),(-224,1.33,81),(-224.1,1.04,82.1),(-216.1,1.57,90.78),45,.00112,1.06,ident=42)
shot('嘉一路与蝴蝶桥',2.5,(-286,3.38,-4),(-277.9,4.8,-9.3),(-254.3,3.1,24),(-254.3,3.26,24),31,.00025,1.055,arc=(-1.7,.23,-1.45),ident=43)
shot('栋梁大道树荫',2.0,(-148.1,1.42,-54),(-148.3,2.21,-31),(-148.7,4.2,-18),(-149.9,5.7,14),33,.0006,1.08,ident=44)
shot('满天星广场',2.5,(358,30.8,279),(367.5,17.23,281.3),(361,.32,302),(364,1.33,306),20,.00015,1.01,ident=45)
shot('艺嘉楼西侧大草坪',3.5,(158,.73,-81),(192,16,-105),(268,10,-100),(280,15,-97),23,.00017,1.,arc=(-4,-2.99,-1),ident=46)
shot('湖风 · 落日全景',3.5,(433,307,-318),(546,605,-375),(106,0,28),(66,0,74),24,.00008,1.018,arc=(5,-16,9),ident=47)

# 68–80 s 运动区，落日操场与体育馆逆光
shot('八道入弯',1.5,(224,5,355),(236,4.2,372),(243,.34,382),(253,.43,399),26,.00021,1.03,ident=48)
shot('体育中心双场',1.5,(343,150,403),(325,147,393),(224,4,534),(216,3,547),22,.0001,ident=49)
shot('体育馆楼下篮球场',1.5,(287,8,520),(270,5.5,548),(238,1.2,544),(220,1.4,560),27,.00017,1.01,ident=50)
shot('羽毛球馆五片场地',3,(231,10.4,649.7),(225,7.1,655.2),(209,5.6,656.5),(200,6.1,657),24,.00016,1.04,ident=51)
shot('落日操场与体育馆',5,(221,2.6,391),(205,6.2,469),(236,.4,425),(194,8,566),29,.00011,1.04,arc=(1,-.4,6),ident=52)

# 80–100 s 六队龙舟黑影与片名
shot('济海六队龙舟 · 落日黑影',7.5,(-252,30,145),(-220,24,150),(-205,0.6,101),(-190,0.8,104),35,.00013,1.02,arc=(2,-2,4),ident=43)
shot('单队龙舟逆光特写',5,(-221,1.5,96),(-205,1.8,101),(-214,.0,101),(-201,0.,101),58,.00008,1.02,ident=29)
shot('龙舟化校徽与片名',7,(-210,1.4,101),(-195,2.2,106),(-210,1.,101),(-187,0.,104),50,.00010,1.02,ident=29)

cuts.append(len(frames))
assert len(frames)==3000, len(frames)
camera=np.asarray(frames,'f')
for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
    camera[a:b,3]=np.unwrap(camera[a:b,3])
camera.tofile('camera.bin')
np.savetxt('keys.txt',np.concatenate([np.linspace(a,b-1,3,dtype=int) for a,b in zip(cuts,cuts[1:])]),fmt='%d')
np.savetxt('cuts.txt',cuts,fmt='%d')
with (root/'制作源码'/'镜头表.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f);out.writerow(['序号','镜头','起始秒','结束秒','首帧','末帧','焦距毫米'])
    for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
        out.writerow([k+1,names[k],f'{a/fps:.3f}',f'{b/fps:.3f}',a+1,b,camera[a,5]])

# birds.bin retains the original flock path and is extended to the new timebase.
birds=np.zeros((8700,12,8),'f'); birds[:,:,1]=-120
t=np.arange(8700)/60.
def fly(start,end,i,x,y,z):
    yaw=np.unwrap(np.arctan2(np.gradient(x),np.gradient(z)))
    phase=t*2*pi*(4.84+.152*i)+.792*i+.64*np.sin(2.1*t)
    amp=.491+.43*np.tanh(2.14*np.cos(t*2.27+.927*i)+1.176)
    bank=.075*np.sin(t*2.3+i*.8)-.94*np.gradient(yaw)*60
    data=np.c_[x,y+.017*np.sin(phase+.53),z,yaw,bank,phase,amp,2.6*t+i*.23]
    sel=(t>=start)&(t<end); birds[sel,i]=data[sel]
for i in range(7):
    v=t-24; fly(23.86,28.35,i,-225.5+v*5.2-1.05*i,1.11+.134*i+v*v*.044+.16*np.sin(t+i),82.8+v*3.16+.70*i)
birds.tofile('birds.bin')
print('100秒相机',len(frames),'帧，',len(cuts)-1,'镜头',flush=True)
