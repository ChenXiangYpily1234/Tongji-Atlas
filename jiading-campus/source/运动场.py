"""嘉定运动区。各场在局部 XY 平面绘制，X 沿球场长轴，最后转到校园坐标。"""
from 几何 import *

white=(247,245,230)
blue=(43,100,150)
green=(39,99,80)
red=(193,75,57)
ink=(55,68,76)

def panel(x,y,w,d,z,col,k=11):
    a,b=x-w/2,y-d/2
    quad((a,b,z),(a+w,b,z),(a+w,b+d,z),(a,b+d,z),col,k)

def border(x,y,w,d,t=.105):
    pg=rect(x-w/2,y-d/2,x+w/2,y+d/2)
    slab(pg-pg.buffer(-t),.211,white,11)

def arc(x,y,r,a=0,b=2*pi,t=.105):
    angles=np.linspace(a,b,max(16,round((b-a)*sqrt(r)*6))+1)
    line=LineString([(x+r*cos(u),y+r*sin(u)) for u in angles])
    slab(line.buffer(t/2,cap_style='flat'),.214,white,11)

def goal(s):
    x=52.5*s
    for y in (-3.66,3.66):
        rod((x,y,.2),(x,y,2.64),.063,white)
        rod((x,y,2.64),(x+1.9*s,y,.2),.029,white,n=5)
        rod((x,y,.22),(x+1.9*s,y,.22),.029,white,n=5)
        for j in range(1,10):
            rod((x,y,.2+.244*j),(x+1.9*s*(1-j/10),y,.2+.244*j),.009,white,n=3)
            rod((x+.19*j*s,y,.2),(x+.19*j*s,y,2.64-.244*j),.009,white,n=3)
    rod((x,-3.66,2.64),(x,3.66,2.64),.063,white)
    for j in range(11):
        xx=x+1.9*s*(1-j/10)
        rod((xx,-3.66,.2+.244*j),(xx,3.66,.2+.244*j),.01,white,n=3)
    for y in np.linspace(-3.66,3.66,36):
        rod((x+1.9*s,y,.2),(x,y,2.64),.01,white,n=3)

def football(north):
    # 两块草坪在影像中的明度不同，保留相同的球场标线。
    palette=((88,151,79),(104,163,82)) if north else ((40,112,74),(48,127,84))
    for j in range(18):
        panel((j-8.5)*6,0,6,66.8,.195,palette[j%2],25)
    border(0,0,105,65,.15)
    panel(0,0,.15,65,.212,white)
    arc(0,0,9.15,t=.15)
    slab(Point(0,0).buffer(.23),.216,white,11)
    for s in (-1,1):
        border(s*44.25,0,16.5,40.32,.15)
        border(s*49.75,0,5.5,18.32,.15)
        a=pi if s>0 else 0
        arc(41.5*s,0,9.15,a-.926,a+.926,.15)
        slab(Point(41.5*s,0).buffer(.22),.216,white,11)
        for t in (-1,1):
            a=atan2(-t,-s)
            arc(52.5*s,32.5*t,1,a-pi/4,a+pi/4)
            x,y=52.72*s,32.75*t
            rod((x,y,.2),(x,y,1.85),.026,white,n=5)
            tri((x,y,1.85),(x+.42,y+.1,1.65),(x,y,1.48),(247,179,59),11)
        goal(s)

def lights(x,y,h):
    rod((x,y,.16),(x,y,h),.14,steel)
    box(x,y,h,2.82,.22,.12,ink,9)
    for j in range(5):
        box(x+(j-2)*.56,y,h+.11,.51,.24,.73,frame,9)
        for s in (-1,1):box(x+(j-2)*.56,y+s*.126,h+.15,.46,.018,.65,porcelain,11)

def numbers():
    # 主直道终点后沿跑进方向排列道次。
    segments=[(-.58,0,.09,.64),(0,0,.09,.64),(.58,0,.09,.64),
              (.29,.29,.57,.09),(.29,-.29,.57,.09),(-.29,.29,.57,.09),(-.29,-.29,.57,.09)]
    for j,mask in enumerate(('46','01245','01246','1346','01236','012356','246','0123456')):
        for i in mask:
            x,y,w,d=segments[int(i)]
            panel(43.55+x,-37.11-j*1.22+y,w,d,.196,white)

def track(north):
    axis=LineString([(-42.195,0),(42.195,0)])
    oval=axis.buffer(47,quad_segs=56).union(rect(-64,0,64,46.9))
    oval=oval.union(rect(-42 if north else -64,-46.9,64,0))
    prism(oval,.02,.16,red,25)
    for j in range(9):
        ring=axis.buffer(36.5+j*1.22,quad_segs=56)
        slab(ring-ring.buffer(-.084),.192,white,11)
        for s in (-1,1):
            side=s*(-36.46-j*1.22)
            panel(s*53.1,side,21.81,.084,.193,white)
            if not north:panel(-s*53.1,side,21.81,.084,.193,white)
    for s in (-1,1):
        for x in (-42.195,42.195 if north else 57.805):
            panel(x*s,41.36*s,.115,9.82,.194,white)
        for j in range(8):
            y=s*(37.11+1.22*j)
            for x in range(-3,4):panel(x*10,y,.07,.28,.194,white)
            panel(s*(-40+j*3.78),y,.14,.95,.194,(249,202,85))
        lights(57*s,48.4,17)
        lights(-27 if north and s<0 else 57*s,-48.4,17)
    numbers()
    if not north:
        for s in (-1,1):
            pg=Polygon([(-60,4*s),(-60,23*s),(-71,12*s)]).buffer(1.5)
            slab(pg,.19,(93,141,82),25)
    football(north)

def stands():
    # 北场西侧阶梯看台，浅蓝座席之间留出白色疏散通道。
    box(0,58,.02,122,15,.32,shell)
    for j in range(10):
        y=52+j*1.15
        box(0,y,.34,121,1.15,.34*(j+1),porcelain)
        for x in range(-50,51,20):
            box(x,y,.68+j*.34,17.8,.51,.18,(105,164,187) if j%3 else (126,185,204),11)
    for x in range(-60,61,4):
        box(x,63,3.74,.075,.075,1.1,steel,9)
    for z in (4.2,4.82):box(0,63,z,120,.06,.06,steel,9)

def hoop(x,y,s):
    base=x+s*15.12
    board=x+s*12.8
    rim=x+s*12.425
    box(base,y,.18,.34,.42,2.6,green,9)
    box(base,y,.19,.53,.57,.84,(34,112,120),11)
    rod((base,y,2.54),(board,y,3.52),.12,green,n=6)
    for t in (-1,1):
        rod((base,y,2.24),(board,y+t*.65,3.37),.037,green,n=5)
        box(board-.043*s,y+t*.86,3.09,.04,.05,1.05,white,11)
        box(board-.043*s,y+t*.29,3.25,.04,.045,.45,white,11)
    box(board,y,3.09,.064,1.8,1.05,(97,148,160),9)
    for z,w in [(3.1,1.77),(4.12,1.77),(3.25,.62),(3.68,.62)]:
        box(board-.044*s,y,z,.04,w,.045,white,11)
    box(board-.09*s,y,3.22,.18,.14,.045,red,9)
    for j in range(16):
        a=j*pi/8
        p=(rim+.225*cos(a),y+.225*sin(a),3.25)
        rod(p,(rim+.225*cos(a+pi/8),y+.225*sin(a+pi/8),3.25),.016,(226,91,46),n=4)
        if j%2==0:
            for d in (-.55,.55):
                rod(p,(rim+.14*cos(a+d),y+.14*sin(a+d),2.87),.009,white,n=3)

def basketball(x,y):
    border(x,y,28,15)
    panel(x,y,.1,15,.212,white)
    arc(x,y,1.8)
    for s in (-1,1):
        panel(x+11.1*s,y,5.8,4.9,.199,blue)
        border(x+s*11.1,y,5.8,4.9)
        arc(x+s*8.2,y,1.8)
        a=pi if s>0 else 0
        arc(x+12.425*s,y,6.75,a-1.36,a+1.36)
        for t in (-1,1):panel(x+12.51*s,y+t*6.6,2.99,.105,.212,white)
        hoop(x,y,s)

def tennis(x,y):
    panel(x,y,23.77,10.97,.19,(55,104,155),25)
    border(x,y,23.77,10.97)
    for s in (-1,1):
        panel(x,y+s*4.115,23.77,.086,.212,white)
        panel(x+s*6.4,y,.086,8.23,.213,white)
        rod((x,y+s*6.38,.18),(x,y+s*6.38,1.265),.051,green)
        rod((x,y,1.105),(x,y+s*6.38,1.265),.033,white,n=5)
    panel(x,y,12.8,.086,.214,white)
    for u in np.linspace(-6.35,6.35,87):
        rod((x,y+u,.2),(x,y+u,1.1+abs(u)*.025),.011,ink,n=3)
    for j in range(7):rod((x,y-6.36,.25+j*.13),(x,y+6.36,.25+j*.13),.012,ink,n=3)

def fence(w,d):
    box(0,0,.02,w,d,.16,(64,124,91),25)
    for s in (-1,1):
        x,y=s*(w/2-.1),s*(d/2-.1)
        for a in np.linspace(-x,x,round(w/3)+1):
            box(a,y,.18,.08,.08,3.6,green,9)
        for b in np.linspace(-y,y,round(d/3)+1)[1:-1]:
            box(x,b,.18,.08,.08,3.6,green,9)
        for z in (.35,1.93,3.74):
            box(0,y,z,w,.055,.055,green,9)
            box(x,0,z,.055,d,.055,green,9)
        for a in np.linspace(-x*.91,x*.91,4):lights(a,y,.09*w+4.5)

def build():
    track(False)
    finish('主田径场 · 八道与绿茵',213.21,412.24,56.5*pi/180)
    track(True)
    stands()
    finish('北田径场 · 球门与看台',300.8,624.97,87.48*pi/180)
    fence(67.8,94.8)
    for x in (-16.68,16.68):
        for j in range(-2,3):basketball(x,j*18.86)
    finish('篮球场 · 十片',97.42,329.3,54.94*pi/180)
    fence(94,32.5)
    for x in (-31,0,31):
        for y in (-8.05,8.05):tennis(x,y)
    finish('网球场 · 六片',150.35,453.93,53.9*pi/180)
