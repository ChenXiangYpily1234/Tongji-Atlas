"""四平路正门，以校内方向为 +Z，Y 为高度。中央牌楼与两道环廊各自建模。"""
import os,sys,math
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont
src=Path(__file__).resolve().parent
old=src/'渲染'
sys.path.insert(0,str(old))
os.chdir(old)
import badge
seal=badge.build()
os.chdir(src.parent/'.work')
rng=np.random.default_rng(1907)
parts={};faces=[]
stone=(210,208,200);joint=(126,120,111);trim=(176,172,161);red=(175,115,92);iron=(58,62,63);zinc=(141,146,141);glass=(97,130,130)
def finish(name):
    parts[name]=np.array(faces,'f');faces.clear()
def quad(a,b,c,d,col,k):
    faces.append((*a,*b,*c,*col,k));faces.append((*c,*d,*a,*col,k))
def prism(p,y,h,col,k):
    lo=[(x,y,z) for x,z in p];hi=[(x,h,z) for x,z in p]
    quad(*hi,col,k);quad(*lo[::-1],col,k)
    for j in range(4):quad(lo[j-1],lo[j],hi[j],hi[j-1],col,k)
def box(x,y,z,w,h,d,col=stone,k=22):
    prism([(x+a*w/2,z+b*d/2) for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]],y,y+h,col,k)
def rod(a,b,r,col=iron,k=9,n=10):
    u=np.subtract(b,a);u=u/np.linalg.norm(u)
    x=np.cross(u,[0,1,0] if abs(u[1])<.9 else [1,0,0]);x*=r/np.linalg.norm(x);z=np.cross(u,x)
    ring=[x*cos(i*2*pi/n)+z*sin(i*2*pi/n) for i in range(n)]
    for i,s in enumerate(ring):
        t=ring[i-1];quad(a+t,a+s,b+s,b+t,col,k)
        faces.extend([(*a,*(a+s),*(a+t),*col,k),(*b,*(b+t),*(b+s),*col,k)])
def tint(col,s=.027):
    return np.array(col)*rng.uniform(1-s,1+s)
def mirror(sign,x,y,z,w,h,d,col=stone,k=22):
    box(sign*x,y,z,w,h,d,col,k)
def inscription(x,y,z,text,width,col):
    mask=Image.new('1',(len(text)*64,78))
    ImageDraw.Draw(mask).text((0,0),text,fill=1,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',64))
    a=np.array(mask.crop(mask.getbbox()));px=width/a.shape[1]
    for j,row in enumerate(a):
        y1=y+(len(a)/2-j)*px
        for l,r in np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2):
            x0=x-width/2+l*px;x1=x-width/2+r*px
            quad((x0,y1,z),(x1,y1,z),(x1,y1-px,z),(x0,y1-px,z),col,9)
# 厚侧墩，内侧开高窗和低窗。中央窄柱有前后两排。
for sign,label in [(-1,'西'),(1,'东')]:
    def B(*args):mirror(sign,*args)
    B(7.75,.21,-.27,3.10,6.98,5.73,joint)
    for j in range(8):
        y=.23+.86*j
        for z in [-3.167,2.63]:
            for x,w in [(6.54,.765),(7.81,1.755),(9.065,.73)]:
                B(x,y,z,w-.012,.846,.132,tint(stone))
        for s in range(5):
            z=-2.584+s*1.16
            for x in [6.162,9.367]:
                if s in [1,3] and j in [1,4]:
                    B(x,y,z,.07,.845,1.14,iron,9)
                    for t in [-1,1]:B(x-.04 if x<7 else x+.04,y+.07,z+t*.24,.015,.7,.442,glass,4)
                else:B(x,y,z,.132,.846,1.147,tint(stone))
        for z in [-2.86,2.28]:
            B(3.672,y,z,.737,.846,.756,tint(stone))
    for z in [-2.86,2.28]:
        B(3.672,.24,z,.710,6.81,.717,joint)
        B(3.672,.22,z,.779,.242,.802,trim)
    B(7.75,.22,-.27,3.39,.19,5.98,trim)
    B(7.75,7.105,-.27,3.39,.157,6.,trim)
    finish('门楼 · '+label+'墩、柱与嵌窗')
    B(3.672,1.55,-3.25,.545,.363,.027,(143,112,72),9)
    B(3.672,1.583,-3.267,.493,.30,.022,(206,183,141),9)
    if sign==1:
        inscription(3.672,1.78,-3.281,'同济大学',.35,iron)
        inscription(3.672,1.66,-3.281,'四平路 1239 号',.425,iron)
        B(3.672,2.05,-3.255,.52,.323,.042,(213,200,174),9)
        inscription(3.672,2.21,-3.279,'文明校园',.45,(103,59,34))
    else:
        inscription(-3.672,1.78,-3.281,'优秀历史建筑',.445,iron)
        inscription(-3.672,1.66,-3.281,'四平路 1239 号',.39,iron)
    finish('门楼 · '+label+'柱铭牌')
# 檐口叠层、滴水槽、主梁和六根檐下横肋
box(0,5.028,-2.846,6.62,1.105,.537,(173,173,163))
box(0,5.028,2.29,12.41,1.119,.65,(191,186,172))
box(0,6.032,-.29,20.99,.303,7.75,stone)
box(0,5.987,-.29,20.93,.064,7.70,trim)
box(0,6.332,-.29,20.99,.041,7.77,zinc,9)
for i in range(20):
    for z in [-4.165,3.587]:box((i-9.5)*1.05,6.021,z,1.037,.313,.048,tint(stone))
box(0,6.35,-.29,18.67,.725,5.826,stone)
for i in range(9):
    for z in [-3.21,2.63]:box((i-4)*2.078,6.36,z,2.065,.693,.08,tint(stone))
box(0,7.067,-.29,18.946,.121,6.046,trim)
box(0,7.181,-.29,18.65,.014,5.72,(134,136,133),3)
for s in [-1,1]:
    for x in [.799,2.49,5.122]:mirror(s,x,5.768,-.185,.145,.27,4.94)
    for x in [4.04,6.16]:
        mirror(s,x,6.365,-.29,.241,.86,6.151,stone)
        mirror(s,x,7.222,-.29,.321,.045,6.238,trim)
    for x in [3.672,6.54,9.065]:
        mirror(s,x,6.367,-3.269,.745,.77,.102,tint(stone))
for x in np.linspace(-2.19,2.19,8):
    rod((x,5.981,-3.995),(x,5.90,-3.985),.024)
    rod((x,5.912,-3.994),(x,5.797,-3.944),.047,zinc)
    rod((x,5.797,-3.944),(x,5.786,-3.94),.041,(255,234,190),12)
finish('门楼 · 挑檐、压顶、肋梁及八盏射灯')
a=np.load('题字.npy')
v=a[:,:9].reshape(-1,3);v[:]=(v-[.045,5.3988,-.919])*[.947,.938,1.19]+[0,5.515,-3.114]
a[:,:9]=v.reshape(-1,9)
parts['门楼 · 原工程校名题字']=a
# 浮雕为手绘轮廓转起伏曲面，前后依次为麦穗、旗帜和三个人物
def relief(sign):
    B=lambda *args:mirror(sign,*args)
    B(5.073,5.047,-2.912,2.091,.988,.54,trim)
    B(5.073,5.134,-3.181,1.984,.819,.041,joint)
    finish(('左' if sign<0 else '右')+'门楣 · 浮雕边框')
    im=Image.new('L',(480,192),19);d=ImageDraw.Draw(im)
    for i in range(9):d.line([(0,182-i*8),(172,89)],42,3)
    for i in range(8):
        x=i*15+7;d.line((x,119,x,65-i%3*16),42,4)
    d.polygon([(83,108),(133,17),(223,9),(316,22),(376,12),(345,94),(267,112),(135,133)],74)
    d.line([(128,27),(215,17),(303,33),(361,22)],102,4)
    for j in range(4):
        for i in range(3+j):
            x=397+i*38-j*31;y=92+j*36-i*8
            for k in range(-4,5):
                u=x+k*6;v=y-22+int(.65*k*k)
                d.line((x,y,u,v),87,4);d.ellipse((u-4,v-3,u+4,v+3),107)
    d.polygon([(240,125),(335,80),(392,46),(403,58),(369,88),(290,143)],155)
    for j in range(5):d.line((386,53+j*2,401+j*3,36+j*4),181,4)
    for j,(x,y,c) in enumerate([(201,79,123),(243,73,159),(160,101,192)]):
        d.polygon([(x-69,192),(x-46,y+45),(x-12,y+26),(x+8,y+29),(x+45,y+56),(x+53,192)],c)
        d.ellipse((x-28,y-28,x+21,y+28),c+6)
        d.polygon([(x-7,y-18),(x+18,y-13),(x+27,y+2),(x+20,y+3),(x+17,y+20),(x+3,y+21),(x-5,y+39)],c+11)
        d.polygon([(x-38,y+6),(x-23,y-23),(x-8,y-31),(x+18,y-25),(x+26,y-15),(x+1,y-14)],c-26)
        d.line((x+7,y-7,x+17,y-9),c-43,3);d.line((x+12,y+10,x+20,y+9),c-27,2)
        d.arc((x-14,y-6,x-5,y+6),70,280,c-22,2)
        d.line([(x-27,y+32),(x+4,y+58),(x+11,y+37)],c-43,4)
        d.line([(x-47,y+57),(x-22,y+69),(x-18,192)],c-24,3)
    for i in range(12):d.line([(60+i*4,192),(145+i*2,133),(174+i*2,167)],103+i*6,2)
    depth=gaussian_filter(np.array(im,'f'),1.25)[::2,::2]/255.
    if sign==1:depth=np.fliplr(depth)*.99
    X,Y=np.meshgrid(np.linspace(sign*5.073-.951,sign*5.073+.951,240),np.linspace(5.916,5.157,96))
    q=np.dstack([X,Y,-3.204-depth*.102])
    t=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],2).reshape(-1,4,3)
    tri=t[:,[0,1,2,2,3,0]].reshape(-1,9)
    parts[('左' if sign<0 else '右')+'门楣 · 人物与旗帜浅浮雕']=np.c_[tri,np.tile([190,183,168,22],(len(tri),1))].astype('f')
for sign in [-1,1]:relief(sign)
# 环廊的内、外缘分别沿工程自带的 OSM 轮廓插值。用相对内缘的距离定义玻璃斜撑。
def curve(path):
    p=np.array(path);u=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    return CubicSpline(u/u[-1],p,bc_type='natural')
for sign,label in [(1,'东'),(-1,'西')]:
    if sign==1:
        inner=[(8.37,15.15),(13.1,13.39),(15.82,12.06),(18.1,9.74),(19.98,7.19),(21.7,4.29),(22.62,1.2),(22.6,-1.7),(21.8,-4.3),(20.7,-6.5)]
        outer=[(9.36,18.49),(14.35,16.8),(17.1,15.4),(19.8,13.3),(21.7,11.2),(23.5,8.6),(24.8,5.6),(25.7,2.5),(26,-.2),(25.7,-2.9),(24.8,-5.4),(23,-8.4)]
        wall=[(20.7,-6.5),(20.3,-7.3),(20.16,-8.29),(20.66,-9.32),(21.7,-10.25),(22.78,-10.6),(43.57,-10.52)]
    else:
        inner=[(-7.51,16.62),(-11.1,15.18),(-13.94,13.73),(-17.27,11.65),(-21.04,8.07),(-23,5.1),(-24.1,2.2),(-24.3,-.3),(-24.06,-3)]
        outer=[(-8.62,19.78),(-12.4,18.6),(-16.5,16.6),(-20,14.3),(-22.9,11.6),(-24.9,9.3),(-26.5,6.7),(-27.7,3.4),(-27.9,.2),(-27.6,-3.4)]
        wall=[(-24.06,-3),(-23.33,-4.95),(-22.31,-7.32),(-22.14,-8.79),(-22.59,-9.78),(-23.65,-10.26),(-65,-10.58)]
    arc,back=curve(inner),curve(outer)
    def P(t,y,u):
        x,z=arc(t)*(1-u)+back(t)*u
        return np.array([x,y,z])
    def band(a,b,y,h,u,v,col,k,n=1):
        grid=np.linspace(a,b,n+1)
        for l,r in zip(grid,grid[1:]):
            prism([P(t,0,o)[[0,2]] for t,o in [(l,u),(l,v),(r,v),(r,u)]],y,h,col,k)
    band(0,1,.175,.327,-.045,1.012,trim,22,112)
    band(0,1,3.382,4.82,.011,.172,red,35,112)
    band(0,1,4.82,4.914,-.021,.207,(145,96,80),35,112)
    band(0,1,3.43,3.514,.17,.99,zinc,9,112)
    band(0,1,3.51,3.58,.174,.983,(116,123,122),3,112)
    band(0,1,3.58,3.73,.954,1.0,trim,9,112)
    for i in range(48):
        for row in range(3):
            band((i+.007)/48,(i+.993)/48,3.388+row*.478,3.855+row*.478,0,.035,tint(red,.077),35,2)
    for j in range(8):
        t=.125*j
        l,r=((0,.126) if not j else (t-.018,t+.018))
        band(l,r,.31,3.385,.011,.17,red,35,6)
        for row in range(6):
            for i in range(6 if not j else 2):
                w=(r-l)/(6 if not j else 2)
                band(l+w*i+.00015,l+w*(i+1)-.00015,.328+row*.51,.829+row*.51,0,.023,tint(red,.069),35)
        if j>0:
            rod(P(t,2.916,-.048),P(t,3.291,-.048),.069,iron,9,16)
            rod(P(t,2.909,-.048),P(t,2.925,-.048),.064,(236,217,173),12)
            rod(P(t,3.12,.05),P(t,3.12,-.047),.049)
        band(t,t+.006,3.35,3.47,.145,.989,zinc,9)
    band(.965,1,.316,3.4,0,1,red,35,5)
    band(0,.006,.32,3.44,.16,.99,red,35)
    finish('环廊 · '+label+'翼红石墙、压顶与壁灯')
    # 两层斜玻璃、辐射状金属立梃和后方连续低栏
    for i in range(32):
        a,b=i/32,(i+1)/32
        rod(P(a,1.08,.91),P(a,3.438,.35),.048,zinc,9)
        rod(P(a,.29,.908),P(a,1.113,.908),.032,zinc)
        for j in range(2):
            y=1.11+j*1.166;v=.91-.28*j
            quad(P(a,y,v),P(b,y,v),P(b,y+1.166,v-.28),P(a,y+1.166,v-.28),tint(glass),4)
        for y,o in [(1.11,.896),(2.283,.616),(3.415,.338),(.91,.903),(.44,.903)]:
            rod(P(a,y,o),P(b,y,o),.037 if y>1. else .021,zinc,9,8)
        for t in np.linspace(a,b,6,endpoint=False):rod(P(t,.39,.907),P(t,.98,.907),.009,zinc,9,6)
        if i<5:
            band(a,b,.32,1.06,.93,.99,red,35)
            band(a,b,1.04,3.39,.959,.969,glass,4)
            band(a,a+.002,.35,3.41,.911,.99,iron,9)
    finish('环廊 · '+label+'翼斜玻璃、竖梃与栏杆')
    if sign==1:
        t=.064;origin=P(t,2.28,-.018)
        tangent=P(t+.002,2.28,0)-P(t-.002,2.28,0);tangent/=np.linalg.norm(tangent)
        normal=np.cross(tangent,[0.,1.,0.])
        for key,m in seal.items():
            arr=m.copy();v=arr[:,:9].reshape(-1,3)
            v[:]=origin+((v-[13,2.23,-.681])*.535)@np.stack([tangent,[0,1,0],normal])
            arr[:,:9]=v.reshape(-1,9)
            parts[key]=arr
    line=curve(wall[:-1])(np.linspace(0.,1.,48))
    line=np.vstack([line,wall[-1]])
    for a,b in zip(line,line[1:]):
        n=b-a;n=np.array([-n[1],n[0]])/np.linalg.norm(n)
        for w,l,h,c in [(.31,.15,3.38,red),(.37,.15,.44,joint),(.346,3.38,3.52,trim)]:
            prism([a-n*w,b-n*w,b+n*w,a+n*w],l,h,c,35)
    finish('环廊 · '+label+'翼街道收口')
# 广场上的放射状浅色石带和八角拼花
box(0,.179,.26,48.36,.067,21.16,(138,134,125),36)
box(0,.163,-11.953,58.3,.068,2.891,(162,155,142),24)
box(0,.146,-13.41,58.3,.088,.163,trim)
for i in range(-5,6):
    box(i*1.171,.134,-17.98,.53,.006,8.11,(212,206,187),22)
for s in [-1,1]:
    for x in [4.3,6.1,10.7,13.9,17.4,20.5]:
        for y,h,c in [(.23,.42,(82,80,74)),(.65,.11,(207,197,172)),(.76,.13,(78,79,74))]:
            rod((s*x,y,-10.23),(s*x,y+h,-10.23),.099,c,9,14)
box(0,.168,13.4,38.56,.076,5.3,(142,139,132),36)
for j in range(16):
    t=j*pi/8;d=np.array([cos(t),sin(t)]);n=np.array([-sin(t),cos(t)])
    length=min(24/abs(cos(t)+1e-8),10.43/abs(sin(t)+1e-8))
    prism([n*.107+d*3.87,n*.107+d*length,-n*.107+d*length,-n*.107+d*3.87],.246,.249,(193,189,177),22)
    r=3.83 if j%2==0 else 1.83
    for k,c in [(-1,(163,144,124)),(1,(200,187,166))]:
        u=t+k*pi/16
        quad((0,.253,0),(*(d[:1]*r),.253,d[1]*r),(1.15*cos(u),.253,1.15*sin(u)),(0,.253,0),c,22)
for r,w,c in [(1.06,.083,trim),(3.91,.21,stone),(4.18,.043,joint),(8.5,.19,trim),(9.46,.22,stone)]:
    for i in range(192):
        prism([(q*cos(t*pi/96),q*sin(t*pi/96)) for t,q in [(i,r),(i,r+w),(i+1,r+w),(i+1,r)]],.248,.251,c,22)
finish('前庭 · 八角拼花与放射状铺地')
# 修剪绿篱与叶片
for s in [-1,1]:
    for i in range(18):
        a=i*.056;b=a+.059
        def point(t,d):return np.array([s*(6.12+5.35*t),-4.77+1.27*t*t+d])
        prism([point(a,0),point(b,0),point(b,1.33),point(a,1.33)],.25,.986,(77,41,49),37)
        for j in range(293):
            u=rng.uniform(a,b);v=rng.uniform(-.045,1.39)
            y=rng.uniform(.34,1.052) if j%2 else rng.uniform(.956,1.065)
            x,z=point(u,v if not j%2 else rng.uniform(-.08,.02))
            pos=np.array([x,y,z]);theta=rng.uniform(-pi,pi)
            dx=np.array([cos(theta),.24,sin(theta)])*.061;dz=np.array([-.56*sin(theta),rng.uniform(-1.,1.),.56*cos(theta)])*.042
            quad(pos-dx,pos+dz,pos+dx,pos-dz,tint((109,56,63),.45),37)
finish('前庭 · 红叶绿篱')
np.savez('正门',**parts)
print('门楼和环廊',len(parts),sum(len(v) for v in parts.values()))
