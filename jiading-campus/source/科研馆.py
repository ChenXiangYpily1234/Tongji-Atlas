"""按嘉定校区 P003、006、008、009、010、013 馆舍照片重建；米制，局部尺寸按轮廓比例估计。"""
from 几何 import *

def roof(pg,z,col,cap=.65):
    slab(pg.buffer(-.16),z+.036,(147,151,149),9)
    prism(pg-pg.buffer(-.32),z-.02,cap+.02,col)
    prism(pg.buffer(.08,join_style=2)-pg.buffer(-.39),z+cap,.086,steel,9)
    x,y=pg.representative_point().coords[0]
    if pg.contains(rect(x-4,y-3,x+4,y+3)):
        box(x,y,z+.05,7,4,1.7,shell)
        box(x,y,z+1.75,7.4,4.4,.15,frame,9)
        for j in (-2,0,2):
            box(x+j,y,z+1.9,1.44,2.12,.52,steel,9)
            for k in range(6):box(x+j,y-.75+.3*k,z+2.42,1.17,.1,.07,coal,9)

def edges(pg):
    ring=orient(pg).exterior.coords
    for a,b in zip(ring,ring[1:]):
        w=hypot(b[0]-a[0],b[1]-a[1])
        if w<2:continue
        u,v=(b[0]-a[0])/w,(b[1]-a[1])/w
        def at(x,y,z):return (a[0]+u*x+v*y,a[1]+v*x-u*y,z)
        def pane(x1,x2,z,h,y,col,k=4,shift=0):
            quad(at(x1,y,z),at(x2,y,z),at(x2+shift,y,z+h),at(x1+shift,y,z+h),col,k)
        yield w,atan2(v,u),at,pane

def quake(pg):
    # 低矮黑顶附楼与主试验厅分体，屋面压型板避开透光天窗。
    side=pg.intersection(rect(-125,-115,-45,-79))
    hall=pg-side
    gray=(177,182,188)
    prism(hall,0,25,gray,9);prism(side,0,10.3,frame,9)
    for w,t,p,f in edges(hall):
        for z in np.arange(.95,25,.96):f(0,w,z,.024,.02,(132,141,146),9)
        for x in np.arange(3,w,3):f(x,x+.028,0,25,.024,frame,9)
        if w>26:
            x=w*.31
            f(x,x+3.5,.16,24.77,.06,glass)
            for z in np.arange(.22,24.8,.53):f(x,x+3.5,z,.076,.086,coal,9)
            f(w-9,w-3,.11,5.6,.064,frame,9)
            for z in np.arange(.31,5.6,.23):f(w-9,w-3,z,.05,.087,steel,9)
    for w,t,p,f in edges(side):
        for z in (1.3,5.35):
            f(.15,w-.15,z,3.25,.059,glass)
            for x in np.arange(.2,w,.94):f(x,x+.09,z,3.25,.095,steel,9)
            strip(p(0,.5,0),p(w,.5,0),z+3.25,1.2,.28,frame)
    slab(side.buffer(-.1),10.34,(53,60,68),25)
    prism(side-side.buffer(-.51),10.3,1.1,(144,119,109))
    for j in range(5):
        box(-95+j*3,-100,10.35,2.6,1.8,1.2,steel,9)
        box(-95+j*3,-100,11.55,2.2,1.5,.1,coal,9)
    box(-74,-87,10.35,8,15,.38,(113,150,160),4)
    for x in range(-78,-69):box(x,-87,10.74,.073,15,.064,steel,9)
    slab(hall.buffer(-.1),25.04,(171,174,175),9)
    prism(hall-hall.buffer(-.39),24.98,1.36,(147,136,129),9)
    for x in np.arange(-99,-.5,.67):
        slab(hall.intersection(rect(x,-80,x+.087,10)),25.11,(213,216,214),9)
    for x,y,w,d in [(-76,-55,44,4.2),(-76,-22,44,4.2),(-52,-25,5,58),(-25,-14,48,5)]:
        box(x,y,25.12,w,d,.38,porcelain,9)
        box(x,y,25.51,w-.4,d-.4,.08,(184,205,210),4)
        for a in np.arange(-w/2+.4,w/2,1.16):box(x+a,y,25.6,.077,d,.12,shell,9)

def decai(pg):
    orange=(209,131,61)
    prism(pg.buffer(-.88,join_style=2),0,4.11,glass,4)
    prism(pg,4.11,16.8,orange)
    roof(pg,20.91,porcelain)
    for w,t,p,f in edges(pg):
        if w<6:continue
        for x in np.arange(1,w,4.1):box(*p(x,-.65,0),.42,.61,4.12,frame,9,t)
        if w<27:
            f(0,w,4.1,16.85,.11,porcelain,22)
            for x in np.arange(1.8,min(7,w-1),1.4):f(x,x+.35,7.1,13.8,.14,coal,9)
            continue
        for j in range(4):
            z=5.27+4.07*j
            f(.31,w-.31,z,2.34,.074,glass)
            f(.31,w-.31,z+1.63,.069,.16,steel,9)
            for x in np.arange(.9,w-.6,1.65):
                f(x,x+.13,z,2.34,.18,steel,9)
            strip(p(.1,.12,0),p(w-.1,.12,0),z+2.34,.4,.135,orange,22)
        for z in (4.04,20.39):strip(p(0,.4,0),p(w,.4,0),z,1.5,.86,porcelain,22)
        for s in (1,-1):
            x=.18 if s==1 else w-1.95
            f(x,x+1.76,4.15,16.6,1.1,porcelain,22,3.1*s)
            for k in [x,x+1.76]:
                quad(p(k,0,4.15),p(k,1.1,4.15),p(k+3.1*s,1.1,20.75),p(k+3.1*s,0,20.75),shell,22)

def tongda(pg):
    stone=(191,177,164)
    prism(pg,0,20.2,stone)
    # 西南两翼之间跨空，保留底层通道和方柱。
    span=rect(-.2,10.6,20.1,35.2)
    crown=pg.union(span)
    prism(crown,20.18,5.05,glass,4)
    prism(crown.buffer(.27,join_style=2),20.21,.49,ivory)
    roof(crown,25.23,ivory)
    for x in (1.19,18.6):
        for y in (14.3,31.55):box(x,y,.03,1.32,1.3,20.17,stone)
        box(x,22.9,19.76,.67,22,.44,stone)
    for y in np.arange(13.4,33,3.15):box(10,y,19.84,19.8,.39,.37,shell)
    for w,t,p,f in edges(crown):
        for x in np.arange(.24,w,1.35):box(*p(x,.22,20.69),.18,.68,4.55,coal,9,t)
        f(0,w,23.83,.11,.13,steel,9)
    for w,t,p,f in edges(pg.simplify(.24)):
        if w<6:continue
        dark=w<40
        for x in np.arange(1.15,w-1.3,2.81 if dark else 3.66):
            wd=1.06 if dark else 2.75
            if dark:f(x-.31,x+wd+.31,.23,19.87,.032,(124,101,91),22)
            for j in range(5):
                z=.68+j*3.96
                f(x,min(w-.11,x+wd),z,2.99,.084,glass)
                f(x,min(w-.11,x+wd),z+2.15,.09,.12,steel,9)
                if not dark:f(x+1.4,x+1.49,z,2.99,.145,frame,9)
        if w>40:
            for j in range(1,5):strip(p(.16,.1,0),p(w-.16,.1,0),j*3.96,.42,.26,stone,22)

def ningyuan(pg):
    ochre=(197,159,122)
    # 楔形端部的玻璃弧墙收进石色挑檐。
    corner=Point(80.7,75.8).buffer(7.89,quad_segs=24).intersection(pg.buffer(-.08))
    wall=pg-rect(72,72,100,100)
    prism(wall,0,16.4,ochre)
    prism(corner,.15,16.22,glass,4)
    for a in np.linspace(-.57,2.92,18):
        box(80.7+7.93*cos(a),75.8+7.93*sin(a),.14,.145,.1,16.31,coal,9,a)
    for z in np.arange(.18,16.4,2.02):prism(corner.buffer(.09)-corner,z,.094,coal,9)
    prism(pg,16.36,1.99,ochre)
    roof(pg,18.35,frame,.27)
    for w,t,p,f in edges(wall):
        if w<5:continue
        for j,x in enumerate(np.arange(1.25,w-1.6,2.13)):
            a=(1.13,.54,.48,1.05)[j%4]
            f(x,x+a,1.1,15.19,.08,glass)
            for z in [4.12,8.19,12.25]:f(x,x+a,z,.19,.15,frame,9)
        if w>43:
            f(4,14,.19,16.18,.19,glass)
            for x in np.arange(4,14.1,1.25):box(*p(x,.26,.19),.12,.25,16.2,coal,9,t)
            strip(p(3,1.95,0),p(15,1.95,0),4.17,4,.29,frame)

def kaiwu(pg):
    pale=(215,210,196)
    prism(pg,0,17.5,pale)
    roof(pg,17.5,pale,.48)
    box(-22,-58,17.51,16,34,5.82,pale)
    box(-22,-58,23.34,16.46,34.34,.33,shell,9)
    for x in np.arange(-29,-14,1.38):box(x,-75.08,18.16,.63,.13,4.38,glass,4)
    for w,t,p,f in edges(pg):
        if w<5:continue
        for j,x in enumerate(np.arange(1.28,w-1.14,1.74)):
            d=.57 if j%4 else .82
            f(x,x+d,.73,15.94,.08,glass)
            for z in (4.4,8.65,12.9):f(x,x+d,z,.16,.11,frame,9)
            if j%2==0:box(*p(x-.19,.17,.16),.23,.45,17.4,pale,22,t)
        if w>65:
            lo=w*.41
            f(lo,lo+23,.21,14.71,.51,glass)
            for x in np.arange(lo,lo+21,2.45):
                f(x,x+.73,.19,14.8,1.06,pale,22,2.7)
                for k in (x,x+.73):
                    quad(p(k,.46,.19),p(k,1.06,.19),p(k+2.7,1.06,14.99),p(k+2.7,.46,14.99),shell,22)
            strip(p(lo,.46,0),p(lo+24,.46,0),14.94,1.3,2.54,pale,22)

def build(i,pg,name):
    angle,create={266170483:(40,quake),384612823:(60,decai),263927458:(55,tongda),
                  384612824:(-31,ningyuan),384612822:(.5,kaiwu)}[i]
    # 基准点取原始 way 首节点，避免 buffer 修复反转轮廓后坐标发生漂移。
    x,y={266170483:(-388.097,667.974),384612823:(-307.581,329.497),263927458:(-6.265,380.399),
         384612824:(-364.788,489.732),384612822:(-193.349,514.202)}[i]
    create(rotate(translate(pg,-x,-y),-angle,(0,0)))
    finish(name,x,y,angle*pi/180)
