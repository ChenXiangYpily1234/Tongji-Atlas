"""春禾苑、秋谷苑与嘉实新天地的步行街交汇处。"""
from 几何 import *
from 济人济事 import Wall
def build():
    # 铺装和地灯。以上海为中心的坐标牌，圆心为路口的推定位置。
    def p(r,a):return (r*cos(a),r*sin(a))
    c=Point(0,0)
    slab(rect(-16,-12.1,30,21.2),.122,(179,166,149),24)
    slab(c.buffer(12.56,48),.128,(150,143,133),24)
    for i in range(24):
        t=i*pi/12
        sector=Polygon([(0,0),*[p(12.14,t+j*pi/96) for j in range(9)]])
        slab(sector,.133,[(202,189,166),(173,145,126),(191,183,169),(179,155,136)][i%4],24)
        strip(p(.4,t),p(12.14,t),.133,.048,.008,ivory,9)
    for r in (2.45,3.13,5.87,8.62,11.84,12.22):
        slab(c.buffer(r,48)-c.buffer(r-.08,48),.15,frame,9)
    for r,n in [(3.13,16),(5.87,24),(8.62,36),(11.84,44)]:
        for j in range(n):
            k=2*pi*(j+.5)/n;x,y=p(r,k)
            rod((x,y,.138),(x,y,.162),.185,frame,9,16)
            rod((x,y,.162),(x,y,.173),.137,(255,229,172),12,16)
    slab(c.buffer(2.39,40),.153,(116,109,101),13)
    center=Wall((-2,0),(2,0))
    start=len(faces)
    center.letters("上海",2,0,.53,.62,ivory,False)
    for j,w in enumerate(["31°14′N","121°29′E"]):
        center.letters(w,2,0,-.24-.52*j,.36,ivory,False)
    for j in range(start,len(faces)):
        t=faces[j]
        faces[j]=tuple(f for k in [0,3,6] for f in (t[k],t[k+2],.165))+tuple(t[9:])
    for j in range(24):
        if j%6 in (0,1,5):continue
        x,y=p(12.77,j*pi/12)
        for m in range(8):
            def point(i,k):
                a=m*pi/8+i*pi/8
                return (x+.372*sin(a)*cos(k),y+.372*sin(a)*sin(k),.48+.363*cos(a))
            for k in np.arange(16)*pi/8:
                quad(point(0,k),point(1,k),point(1,k+pi/8),point(0,k+pi/8),(162,162,153),22)
    # 西端带窗洞的石质景墙与弧形木梁。
    for a,b,z,h in [(-12,-3,.14,1.21),(-12,-8,1.35,1.11),(-7,-3,1.35,1.11),(-12,-3,2.46,2),(-12,-9,4.46,1),(-8,-3,4.46,1),(-12,-3,5.46,.84)]:
        box(-12.4,(a+b)/2,z,.6,b-a,h,(197,183,162),22)
    for i in range(12):
        t=2.59+i*.063
        strip(p(13.24,t),p(13.24,t+.064),5.37,.85,.87,(125,99,76),10)
    box(*p(13.24,2.59),.13,.93,1.43,6.1,(193,179,159),22)
    finish('满天星广场 · 圆形地灯与铺装',363.16,300.31,.103)
    # 秋谷苑面向广场的三联山墙，圆窗与拱廊。
    rust=(191,104,70)
    for j in range(3):
        x=5.55+11.1*j
        box(x,-.52,.1,11.08,1.04,12.95,rust)
        tri((x-5.55,-1.04,13.05),(x+5.55,-1.04,13.05),(x,-1.04,16.39),rust,22)
        for s in (-1,1):
            a=x+5.56*s
            quad((a,-1.21,13.05),(a,20,13.05),(x,20,16.39),(x,-1.21,16.39),(113,92,78),9)
            rod((a,-1.13,13.05),(x,-1.13,16.39),.155,shell,9)
        for r,y,cl in [(.779,-1.11,ivory),(.58,-1.17,glass)]:
            rod((x,y,14.06),(x,-.79,14.06),r,cl,9,32)
        for i in range(3):
            for k in (-1,0,1):
                a=x+3.42*k;z=.58+i*4.29
                box(a,-1.12,z,2.72,.32,3.34,ivory)
                box(a,-1.28,z+.09,2.48,.08,3.14,glass,4)
                box(a,-1.34,z+.1,.095,.1,3.1,frame,9)
                box(a,-1.34,z+2.19,2.5,.09,.088,steel,9)
    for j in range(23):
        box(7.2+j*.456,-3.15,.125,.46,3.78,.189*(j+1),shell)
        box(7.2+j*.456,-5,.125,.47,.4,.189*(j+1)+.87,rust)
    for j in range(3):
        x=20.05+4.84*j
        box(x,-3.13,4.33,4.85,4.2,.31,rust)
        box(x,-5.12,4.64,4.85,.27,.75,rust)
        for s in [-1,1]:box(x+2.18*s,-5,.125,.49,.49,2.27,rust)
        for i in range(24):
            a=pi*i/24;b=a+pi/24
            quad((x+1.95*cos(a),-5.22,2.395+1.96*sin(a)),(x+1.95*cos(b),-5.22,2.395+1.96*sin(b)),
                 (x+2.42*cos(b),-5.22,4.38),(x+2.42*cos(a),-5.22,4.38),rust,22)
    Wall((0,-5.25),(33,-5.25)).letters('秋谷苑',23,.025,4.991,.68,ivory,False)
    finish('秋谷苑 · 三联山墙与外廊',366.26,313.17,.102)
    # 春禾苑横窗与曲面出檐。
    for i in range(19):
        x=-.5-i*1.76
        box(x,13,8.42+.9*cos(i*pi/18),1.8,30,.32,ivory,9)
    box(-14,-.98,4.29,29,.68,1.43,ivory)
    Wall((-30,-1.37),(0,-1.37)).letters('春禾苑',19,.025,5.04,.95,(116,64,48),False)
    finish('春禾苑 · 曲面挑檐',356.06,321.07,.103)
