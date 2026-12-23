from 几何 import *
import 科研馆, 同心同德, 济人济事, 风与水
from shapely.ops import unary_union
rng=np.random.default_rng(527)
theta=-34*pi/180
def randcol(col,s=.08):
    return np.array(col)*rng.uniform(1-s,1+s)
def curtain(x,y,z,w,d,h,nx,ny,nz,col=steel,width=.11,depth=.19):
    box(x,y,z,w,d,h,glass,4)
    for side in (-1,1):
        for u in np.linspace(x-w/2,x+w/2,nx+1):
            box(u,y+side*d/2,z,width,depth,h,col,9)
        for v in np.linspace(y-d/2,y+d/2,ny+1):
            box(x+side*w/2,v,z,depth,width,h,col,9)
    for zz in np.linspace(z,z+h-.15,nz+1):
        box(x,y,zz,w+.18,d+.18,.14,col,9)
def library():
    # 双面石墙、双面玻璃。倾斜轴线与嘉图底图一致。
    box(0,0,0,55,55,1.15,shell)
    for i in range(8):box(0,31-i*.54,.105+i*.13,25,1,.14,ivory)
    box(0,0,1.15,51.45,51.45,63.45,glass,4)
    for side in (0,1):
        def panel(x,y,z,w,d,h,col,k=9):
            if side:box(-y,x,z,d,w,h,col,k)
            else:box(x,y,z,w,d,h,col,k)
        for j in range(15):
            panel(0,-25.79,1.15+j*4.48,51.74,.31,.61,(65,87,101))
            panel(0,-25.81,4.55+j*4.48,51.6,.2,.087,frame)
        for j in range(41):
            x=-25.65+j*1.2825
            panel(x,-25.84,1.18,.095,.48,63.6,steel)
            if j in (0,7,14,27,40):
                panel(x,-26.09,1.18,.45,.76,63.9,coal)
                panel(x,-26.51,1.19,.11,.16,63.85,steel)
            if j%5==0:panel(x,-25.9,1.18,.15,.48,63.81,ivory)
        a=-26
        for w in [16.5,16.5,9.5,9.5]:
            panel(a+w/2,25.91,1.13,w-1.16,.94,63.96,randcol((206,200,186),.03),22)
            for xx in np.arange(a+1,a+w-.7,1.18):
                panel(xx,26.4,1.16,.068,.12,63.91,steel,9)
            a+=w
        for z in np.arange(1.2,64,4.48):
            panel(0,25.79,z,52,.23,.63,frame)
        for z in np.arange(2.6,65,1.48):panel(0,26.4,z,51.8,.04,.022,(150,148,141))
    box(0,0,64.63,51.85,51.85,.47,(133,149,151),9)
    box(0,28,6.45,25.5,7,.49,steel)
    for x in [-11,11]:box(x,29.5,1,.46,.54,5.45,frame)
    for x in [-17,0,17]:
        for y in [-15,13]:
            box(x,y,65.1,10,8,1.04,steel)
            for u in range(-4,5):box(x+u,y,66.14,.21,7.8,.14,frame,9)
    # Keep the glass crown clean. The former roof-edge cross beams read as a
    # black line in the top-floor exterior view, so the roof edge is left open.
    # Two exposed elevator bays on the library's south glass wall.  Every
    # floor has its own door jamb, landing light and car reveal so the 1F–14F
    # camera move reads as a real vertical sequence instead of a texture cue.
    for x in (-17.,17.):
        box(x,-25.73,1.18,4.35,.46,63.7,glass,4)
        for dx in (-2.05,2.05):
            box(x+dx,-26.02,1.18,.16,.18,63.8,steel,9)
        for floor in range(14):
            z=1.18+floor*4.48
            box(x,-26.18,z,3.72,.09,3.52,coal,9)
            box(x,-26.24,z+.55,1.48,.035,2.45,porcelain,11)
            box(x,-26.27,z+2.94,1.04,.04,.09,(255,210,120),12)
            box(x-1.72,-26.23,z+3.58,.18,.08,.12,steel,9)
            box(x+1.72,-26.23,z+3.58,.18,.08,.12,steel,9)
        # Two visible car shells sit at staggered landings, while the repeated
        # doors make the full shaft legible during the upward camera move.
        box(x,-26.31,1.18+4.48*4.15,3.08,.16,2.72,(58,66,70),9)
        box(x,-26.42,1.18+4.48*4.15+.5,1.32,.03,2.18,(255,194,92),12)
        box(x,-26.31,1.18+4.48*9.1,3.08,.16,2.72,(58,66,70),9)
        box(x,-26.42,1.18+4.48*9.1+.5,1.32,.03,2.18,(255,194,92),12)
    # Control panel and a pale hand establish the click-to-14F beat before
    # the camera rises.  The hand is built from simple rods so it stays sharp
    # at the close-up distance used by the dedicated library shot.
    panel_x, panel_y = -14.72, -20.65
    box(panel_x, panel_y, 2.05, .18, .08, 2.55, coal, 9)
    for j in range(14):
        z = 2.2 + j*.17
        box(panel_x-.13, panel_y-.055, z, .055, .035, .09,
            (255,194,92) if j == 13 else porcelain, 12)
    skin = (246, 211, 187)
    rod((-16.0,-20.18,3.52), (panel_x-.19,panel_y-.12,4.41), .16, skin, 9)
    rod((panel_x-.19,panel_y-.12,4.41), (panel_x-.055,panel_y-.13,4.41), .115, skin, 9)
    for off in (-.16,-.05,.06,.17):
        rod((panel_x-.19+off*.18,panel_y-.12,4.36),
            (panel_x-.19+off*.18,panel_y-.13,4.08), .045, skin, 9)
    # Shared hall and reading floors visible from the interior camera.
    # The real building uses a four-storey atrium with a straight stair and
    # open stacks and reading areas on the upper floors.
    for floor in range(1, 15):
        z = 1.2 + floor*4.48
        # Floors 7 and 8 form one connected reading volume. Keep the atrium
        # open between them instead of inserting a solid intermediate slab.
        if floor == 8:
            continue
        # Keep a vertical elevator opening with a short north-facing reveal.
        # This lets the upward camera see each reading floor instead of
        # colliding visually with a solid slab at every stop.
        floor_poly = rect(-21.5,-21.5,21.5,21.5)
        shaft = rect(-19.65,-24.8,-14.35,-12.8)
        slab(floor_poly.difference(shaft), z, ivory, 9)
        for x in (-20., 20.):
            box(x, 0, z+.72, .12, 42, 1.35, steel, 9)
        for y in (-20., 20.):
            box(0, y, z+.72, 42, .12, 1.35, steel, 9)
        if floor <= 11:
            # Open stacks on the west side, reading tables on the east side.
            for x in np.arange(-18, 19, 3.0):
                box(x, 17.5, z+.9, 1.7, .5, .72, shell, 9)
                box(x, 17.5, z+.57, 1.78, .54, .08, frame, 9)
                for shelf_z in (.78, 1.02, 1.26):
                    box(x, 17.5, z+shelf_z, 1.55, .46, .045, porcelain, 9)
                for sx in (-.72, .72):
                    box(x+sx, 17.5, z+.95, .07, .46, .78, frame, 9)
                box(x, 15.8, z+.9, 1.2, .7, .72, shell, 9)
            for x in (-12., 0., 12.):
                box(x, -10., z+.46, 5.2, 1.35, .10, shell, 9)
                for sx in (-1.8, 1.8):
                    box(x+sx, -10., z+.82, .08, 1.2, .7, frame, 9)
                box(x, -10., z+1.45, .08, .08, .55, frame, 9)
                box(x, -10., z+1.72, .34, .34, .05, (255,205,125), 12)
        elif floor == 12:
            # Research and office floor with smaller desks and partitions.
            for x in (-14., -5., 4., 13.):
                box(x, 12., z+.9, 6.0, .12, 1.8, ivory, 9)
                box(x, 7.5, z+.46, 4.6, 1.2, .10, shell, 9)
        else:
            # Upper specialist reading floor beside the roof garden.
            for x in (-15., -5., 5., 15.):
                box(x, 8., z+.9, 2.5, .45, 1.5, shell, 9)
                box(x, -8., z+.46, 4.6, 1.2, .10, shell, 9)
                for sx in (-1.7, 1.7):
                    box(x+sx, -8., z+.82, .08, 1.05, .7, frame, 9)
                box(x, -8., z+1.62, .08, .08, .5, frame, 9)
                box(x, -8., z+1.88, .32, .32, .05, (255,205,125), 12)
        # Recessed ceiling lights and a compact service rail make each floor
        # read as an occupied library interior during the vertical move.
        for x in (-16., -8., 0., 8., 16.):
            box(x, -2., z+3.9, .38, .38, .05, (255,205,125), 12)
            box(x, 10., z+3.9, .38, .38, .05, (255,205,125), 12)
        for x in (-19., -13., -7., -1., 5., 11., 17.):
            box(x, 20., z+.74, .08, .08, 1.42, frame, 9)
        for x in np.arange(-19., 18., 6.):
            box(x+3., 20., z+1.38, 6., .08, .08, frame, 9)
    # A straight stair and warm lobby fixtures make the upward move readable.
    for floor in range(1, 5):
        z = 1.2 + floor*4.48
        box(-8 + floor*.8, -3 + floor*3.0, z-.22, 3.2, 5.8, .18, shell, 9)
        box(-8 + floor*.8, -3 + floor*3.0, z+.9, 3.0, .08, 1.2, steel, 9)
    for z in np.arange(3.2, 62, 4.48):
        box(0, -18.5, z, 2.2, .16, .12, (255,205,125), 12)
    finish('图书馆 · 两侧电梯逐层实化',-174.55,232.1,theta)
    finish('嘉定校区图书馆 · 玻璃与花岗岩',-174.55,232.1,theta)
    disk=Point(-149,165).buffer(18,48)
    slab(disk,.138,ivory,24)
    for r,w in [(15,.29),(12,.15),(9,.32),(6,.16)]:
        slab(disk.buffer(r-18).difference(disk.buffer(r-w-18)),.145,frame,9)
    prism(Point(-149,165).buffer(4.6,32),.14,.38,shell)
    finish('嘉图 · 圆形广场')
def oculus():
    # 中央大道上方两层教学连廊，贯穿屋面与吊顶的圆洞
    void=Point(0,0).buffer(15.5,48)
    roof=rect(-22.5,-28.3,22.5,28.3)-void
    for z in [10.35,14.76,19.12]:prism(roof,z,.42,ivory)
    slab(roof,19.56,(115,125,127),11)
    for side in (-1,1):
        box(19.56*side,0,0,5.7,56.18,10.37,glass,4)
        for y in np.linspace(-27.8,27.8,27):
            box(16.67*side,y,0,.23,.13,10.36,steel,9)
        for y in [-26,-14,-2,10,22]:
            box(16.68*side,y,.11,.89,1.53,10.58,frame,9)
        box(side*22.31,0,10.71,.24,56.48,8.44,glass,4)
        box(0,side*28.16,10.71,44.86,.22,8.44,glass,4)
        for x in np.linspace(-21.9,21.9,30):
            box(x,side*28.28,10.71,.62,.28,8.44,randcol(shell,.046))
        for y in np.linspace(-27.65,27.65,37):
            box(side*22.42,y,10.71,.25,.56,8.44,shell)
        for x in [-19.55,-16.81,-22.32]:box(x,side*28.18,0,.31,.39,10.35,steel,9)
    for t in np.linspace(0,2*pi,96,endpoint=False):
        box(15.51*cos(t),15.51*sin(t),10.68,.36,.13,8.6,steel,9,t)
        box(15.69*cos(t),15.69*sin(t),10.73,.14,1.044,8.48,glass,4,t)
        box(15.61*cos(t),15.61*sin(t),19.52,.09,.08,.7,steel,9,t)
    for z in [10.21,14.82,19.45,20.18]:
        prism(void.buffer(.09)-void.buffer(-.11),z,.12,steel,9)
    for x in np.arange(-15,16,2.5):
        t=sqrt(15.55**2-x*x)
        for s in [-1,1]:box(x,s*(28.3+t)/2,10.18,.12,28.3-t,.18,steel,9)
    for y in np.arange(-27,28,3):
        t=sqrt(max(0,15.55**2-y*y))
        for s in [-1,1]:box(s*(16.7+t)/2,y,10.23,16.7-t,.11,.15,frame,9)
    for s in [-1,1]:
        for u in range(-20,21,4):
            rod((u,s*27.6,19.62),(u+2,s*22,20.85),.09,steel)
            rod((u+2,s*22,20.85),(u+4,s*27.6,19.62),.09,steel)
        for u in [-21,21]:
            rod((u,-27,20.85),(u,27,20.85),.13,steel)
        rod((-21,s*22,20.85),(21,s*22,20.85),.13,steel)
    finish('仰望星空 · 天井与空中连廊',120.75,173.83,theta)
def yijia():
    box(0,0,0,79,92,.28,shell,24)
    curtain(0,0,.28,66,77,5.2,32,38,1,frame)
    court=rect(-36,-42,36,42)-rect(-28,-19,-9,10)-rect(-1,-33,22,-19)
    prism(court,5.48,6.29,ivory)
    slab(court,11.78,(216,220,218),9)
    for x in (-18.5,10.5):
        y= -4.5 if x<0 else -26
        box(x,y,5.44,18 if x<0 else 22,28 if x<0 else 13,.2,(124,150,77),2)
    for s in [-1,1]:
        box(0,41.95*s,5.45,72,.2,6.35,glass,4)
        box(s*35.98,0,5.45,.2,84,6.35,glass,4)
        for xx in np.linspace(-35.65,35.65,36):box(xx,42.14*s,5.44,.61,.66,6.44,porcelain,9)
        for yy in np.linspace(-41.6,41.6,41):box(36.1*s,yy,5.44,.65,.67,6.45,porcelain,9)
        for yy in np.linspace(-36,36,10):box(32.8*s,yy,.23,.6,.69,5.22,frame,9)
        for j in range(30):box(j*2.37-34.4,s*39.7,11.87,.18,5,.34,porcelain,9,.45)
    box(14,-1,11.8,34,27,5.27,ivory)
    curtain(-10.43,28.25,11.77,50.6,27,27.76,25,13,7,porcelain,.43,1.07)
    box(-10.43,28.25,39.5,51,27.33,.27,ivory)
    for j in range(39):
        strip((-35.7+j*1.22,14.87),(-30+j*1.22,41.5),39.8,.18,.95,ivory)
    box(-11,29,39.8,23,8,1.21,shell)
    for j in range(8):box(j*2.5-20,29,41,1.36,5,.3,frame,9)
    for s in [-1,1]:
        for j in range(4):
            box(s*(39.3+j*.68),0,.04,.69,79,.24-.06*j,ivory)
    finish('艺嘉楼 · 双院与遮阳格栅',298.1,-105.8,theta)
def tongxin():
    for i in range(72):
        a=i*pi/36;b=(i+1)*pi/36
        def p(t,r,h):return (r*cos(t),r*sin(t),h)
        for j in range(4):
            h=3.95*j+3.6;r=16.45+.97*j
            quad(p(a,r,h),p(b,r,h),p(b,r+.97,h+3.95),p(a,r+.97,h+3.95),glass,4)
            rod(p(a,r,h),p(a,r+.97,h+3.95),.088,steel,9,5)
            for u in [0,.29,.94]:
                rr=r+.97*u+.074
                strip(p(a,rr,0),p(b,rr,0),h+u*3.95,.25,.139 if u else .47,frame if u else steel,9)
        if i%3==0:rod(p(a,18,17.1),p(a,20.9,21.1),.155,ivory,9)
        if i%4==0:rod(p(a,15,.05),p(a,15,4.28),.23,frame,9)
    prism(Point(0,0).buffer(14.91,36),.12,3.49,glass,4)
    prism(Point(0,0).buffer(22.28,48),21.04,.69,ivory,9)
    prism(Point(0,0).buffer(19.8,48),19.34,.16,frame,9)
    prism(Point(0,0).buffer(21.4,48)-Point(0,0).buffer(20.5,48),20.62,.42,steel,9)
    for x in [-20,20]:
        box(x,-2,.01,2.83,5.3,3.7,shell)
        box(x,-2,3.7,2.95,5.4,.21,steel)
    finish('同心楼 · 倒圆台会议厅',-266.3,-60)
def gates():
    for name,x,y,ang in [('承前门',-145.2,-83.16,0),('启后门',15.6,-228,pi/2)]:
        for s in (-1,1):
            box(12.2*s,0,0,4.69,13.9,28.7,(221,215,202))
            for i in range(22):
                box(12.2*s,0,i*1.27+.46,4.72,13.93,.027,(164,157,147),9)
            for z in [5,9.3,13.6,17.9]:
                box(s*10,0,z,2.44,3.22,.34,shell)
                box(s*8.88,0,z+.34,.13,3.1,1,steel,9)
                box(s*9.8,0,z+.34,.32,2,3.34,glass,4)
        box(0,0,25.32,19.78,13.91,3.38,(221,215,202))
        finish(name,x,y,ang)
def sporthall():
    # 北场双馆，游泳馆在西；体育馆主屋盖 60 × 76.5 m，最高 18.9 m。
    plaza=Polygon([(150,535),(226,535),(232,680),(170,680),(175,602),(147,574)])
    slab(plaza,.123,(149,148,143),24)
    for j in range(-110,160,4):
        slab(plaza.intersection(LineString([(132+j,532),(285+j,685)]).buffer(.34)),.14,ivory,11)
    for j in range(32):
        box(183,555+j*.85,.16,13,.88,.185*(j+1),shell)
        for a in [-6.25,0,6.25]:box(183+a,555+j*.85,.21+.185*(j+1),.22,.856,.81,steel,9)
    box(181,587,5.86,25,12,.57,steel,9)
    box(178,611,0,26,48,8.4,glass,4)
    for j in range(8):box(175+j*1.86,616,8.4,.12,48,.2,steel,9)
    for east in (False,True):
        if east:
            x=178;w=60;front=590;d=76.5
            trace=[(x+u,14.25+4.65*sin(pi*u/w)) for u in np.linspace(0,w,43)]
        else:
            x=125;w=48;front=576;d=69
            trace=[(132-7*sin(t),7-6.75*cos(t)) for t in np.linspace(0,pi,25)]
            trace+=[(132+u,13.75+u*.111) for u in np.linspace(1,41,28)]
        surf=Polygon([(trace[0][0],0),*trace,(x+w,0)])
        for y in (front,front+d):
            # 墙面以 XZ 为局部平面，保留波形檐口下的采光玻璃。
            start=len(faces)
            slab(surf,y,glass,4,down=y>front)
            for j in range(start,len(faces)):
                a=faces[j]
                faces[j]=tuple(a[k] for k in [0,2,1,3,5,4,6,8,7,9,10,11,12])
            for z in np.arange(1.12,17.8,1.74):
                line=surf.intersection(LineString([(x-2,z),(x+w+1,z)]))
                if not line.is_empty:
                    a,b=line.bounds[0],line.bounds[2]
                    box((a+b)/2,y-.4,z,b-a,1.1,.39,ivory,9)
            for a in np.arange(x+1.2,x+w,2.14):
                hit=surf.intersection(LineString([(a,-1),(a,23)]))
                top=hit.bounds[3]
                box(a,y-.22,hit.bounds[1],.17,.63,top-hit.bounds[1],steel,9)
        for a,b in zip(trace,trace[1:]):
            l,z=a;r,h=b
            quad((l,front-1.2,z),(r,front-1.2,h),(r,front+d+1,h),(l,front+d+1,z),ivory,9)
            for y in (front-1.18,front+d+.99):rod((l,y,z),(r,y,h),.43,porcelain,9)
            box(l,front+d/2,z,.074,d+2,.098,steel,9)
        if not east:
            for j in range(7):
                x0=134+j*5.06
                box(x0,610,14.15+(x0-134)*.111,4.75,33,.85,porcelain,9)
                for t in [-16.24,16.24]:box(x0,610+t,13.5+(x0-134)*.111,4.75,.28,1.2,glass,4)
        else:
            box(178,628,.1,.34,d,14.1,steel,9)
            for j in range(8):
                for k in range(5):
                    u=(k+1)*10
                    rod((178+u,595+9.5*j,14.29+4.65*sin(pi*u/w)),(178+u,595+9.5*j,14.6+4.65*sin(pi*u/w)),.28,steel,9)
        box(x+w,front+d/2,.1,.3,d,trace[-1][1],shell)
    finish('嘉定同济体育中心 · 弧形双馆')
def hall_roof(i):
    if i==266233208:
        for j in range(24):
            box(351,321+j*1.18,5.27+.68*cos(j*.24),8,1.19,.24,(143,98,64),10,.1)
        for j in range(9):box(354,322+j*3.2,.1,.39,.41,5.47,frame,9)
def plaza():
    # 入校时看到的赭色题名石和铜字，外形沿实景正面折线。
    for r,z,h,col,k in [(10,.124,.018,(134,133,126),24),(6.36,.14,.23,(92,89,77),13),(6.01,.37,.17,(105,105,89),13),(5.72,.54,.12,(118,144,58),2),(4.8,.66,.48,(135,36,35),37)]:
        prism(Point(0,0).buffer(r,48),z,h,col,k)
    for t,r in rng.uniform([0,1.9],[2*pi,4.85],(4300,2)):
        x,y=r*cos(t),r*sin(t);z=rng.uniform(1.06,1.24)
        col=randcol([(162,39,46),(134,41,43),(213,66,58)][rng.integers(3)],.26)
        tri((x-.12,y-.13,z),(x+.11,y-.05,z-.08),(x,y+.11,z+.15),col,37)
        tri((x+.1,y,z),(x-.1,y,z),(x,y-.2,z+.1),col,37)
    outline=[(-2.78,.87),(-3.31,1.51),(-3.47,2.11),(-2.68,4.02),(-2.11,4.96),(-.93,4.76),(1.37,4.17),(2.81,4.09),(3.33,2.49),(3.15,2.02),(2.04,.87)]
    opening=[(-2.14,2.44),(-2.14,3.60),(2.21,3.60),(2.21,2.44)]
    def rocky(x,z):
        return .07*sin(3.5*x+z)*cos(z*4.6-1.4*x)+.028*sin(x*10-4*z)*sin(8.1*z+1.5*x)
    # 共享细分边，石面过渡至平整铭牌
    def rockface(a,b,c,depth):
        if depth:
            u=(a+b)*.5;v=(b+c)*.5;w=(c+a)*.5
            for f in [(a,u,w),(b,v,u),(c,w,v),(u,v,w)]:rockface(*f,depth-1)
        else:
            def relief(q):
                x,y,z=q
                gap=max(0,abs(x-.035)-2.175,abs(z-3.02)-.58)
                return x,y+rocky(x,z)*min(1,gap*3),z
            tri(relief(a),relief(b),relief(c),randcol((183,121,70),.026),35)
    edge=[np.array([x,-1.13+rng.uniform(-.17,.26),z]) for x,z in outline]
    rim=[np.array([x,-1.32,z]) for x,z in opening]
    back=[np.array([.81*x,1.26+rng.uniform(-.17,.42),z*.91]) for x,z in outline]
    for i in range(len(edge)):
        a,b=edge[i-1],edge[i];c,d=back[i],back[i-1]
        rockface(a,b,c,4);rockface(c,d,a,4);rockface(c,d,np.array([0,1.95,2.3]),4)
    pts=edge+rim
    if mapbox_earcut is not None:
        ids=mapbox_earcut.triangulate_float64(np.array(outline+opening),np.array([11,15],'u4')).reshape(-1,3)
        for a,b,c in ids:rockface(pts[a],pts[b],pts[c],4)
    else:
        from shapely.ops import triangulate
        pg=Polygon(outline,[opening])
        for q in triangulate(pg):
            if pg.covers(q.representative_point()):
                v=list(q.exterior.coords)[:3]
                rockface(np.array([v[0][0],pts[0][1],v[0][1]]),
                         np.array([v[1][0],pts[0][1],v[1][1]]),
                         np.array([v[2][0],pts[0][1],v[2][1]]),4)
    box(.035,-1.307,2.44,4.35,.033,1.16,(233,198,146),22)
    box(.035,-1.371,3.586,4.39,.146,.055,(123,74,38),13)
    for x in [-2.14,2.21]:box(x,-1.352,2.44,.055,.11,1.18,(146,90,51),13)
    a=np.load(work/'题字.npy')
    for row in a:
        points=[((x-.045)*.94,-1.346+(y+.92)*.28,(z-5.3988)*1.03+2.99) for x,z,y in row[:9].reshape(3,3)]
        tri(*points[::-1],(72,42,29),9)
    for j in range(-7,8):
        for k in range(-6,7):
            if hypot(j,k)<3 or hypot(j,k)>7:continue
            box(j*3.54,k*3.54,.13,3.424,3.424,.025,randcol((150,135,120),.059),3)
    for x in [-3,0,3]:
        box(x,-4.98,.62,.24,.4,.22,coal,9);box(x,-4.98,.84,.21,.33,.02,ivory,12)
    for s in [-1,1]:
        for i in range(5):box(.38*s,-11-i*1.93,.15,.34,.62,.34,ivory)
    finish('嘉园广场 · 校名石与花坛',-132.52,-227.39,-.721)
    strip((-159,-257),(-113,-205),.075,28,.07,(151,144,133),24)
    for z,r,h in [(.102,12,.16),(.262,10,.18),(.442,8,.19)]:
        prism(Point(-79,-151).buffer(r,40),z,h,ivory)
    for i in range(3):
        x,y=-79+(i-1)*2.7,-151-(i-1)*1.78
        rod((x,y,.6),(x,y,19.8),.092,steel,9,12)
    finish('嘉园广场 · 旗台')
    风与水.flags()
def butterfly():
    for i in range(56):
        def h(x):return .16+1.02*(1-(x/16.)**2)
        a=i*32/56-16;b=a+32/56
        quad((a,-3.2,h(a)),(b,-3.2,h(b)),(b,3.2,h(b)),(a,3.2,h(a)),(178,159,135),10)
        for s in (-1,1):
            y=s*3.18
            quad((a,y,h(a)-.6),(b,y,h(b)-.6),(b,y,h(b)),(a,y,h(a)),porcelain,9)
            rod((a,y,h(a)+1.16),(b,y,h(b)+1.16),.063,steel,9)
            for j in range(1,6):strip((a,y),(b,y),h((a+b)/2)+j*.19,.024,.021,steel)
            if i%2==0:rod((a,y,h(a)),(a,y,h(a)+1.16),.035,coal,9,6)
            def rib(t):return (15.84*sin(t),s*(3.19+4.8*cos(t)),.17+7.78*cos(t))
            t=pi*i/56-pi/2
            rod(rib(t),rib(t+pi/56),.205,porcelain,9,12)
            if i%3==1:
                j=rib(t)[0]*.93
                rod((j,y,h(j)-.22),rib(t),.035,frame,9,5)
    for x in (-14,14):box(x,0,-1.2,1.72,6.6,1.56,shell)
    finish('蝴蝶桥 · 双斜拱与拉索',-254.39,24.20,-.652)
def block(pg,name,n,wall,dorm=False,base=0,story=3.95):
    pg=orient(pg.simplify(.38))
    h=n*story
    prism(pg,base,h,wall,22)
    roof=pg.buffer(.31,join_style=2)
    prism(roof,base+h,.29,(149,147,136),3)
    prism(roof-roof.buffer(-.33,join_style=2),base+h+.26,.63,wall)
    if pg.area<175:return
    large=pg.area>650
    x,y=pg.representative_point().coords[0]
    for ring in [pg.exterior,*pg.interiors]:
        for a,b in zip(ring.coords,ring.coords[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1];w=hypot(dx,dy)
            if w<3.2:continue
            ux=dx/w;uy=dy/w;t=atan2(dy,dx)
            def local(u,z,v):return (a[0]+ux*u+uy*v,a[1]+uy*u-ux*v,base+z)
            def facade(u,z,v,d,height,col,k):
                quad(local(u,z,v),local(u+d,z,v),local(u+d,z+height,v),local(u,z+height,v),col,k)
            m=max(1,int((w-1)/3.35));p=(w-1)/m
            if w>16 and large:
                for u in [.38,w-.38]:
                    box(*local(u,0,.12),.72,.38,h,wall,22,t)
            for j in range(n):
                z=story*j
                if large and w>8:
                    box(*local(w/2,z+.61,.09),w-.18,.29,.174,steel if dorm else wall,9,t)
                for i in range(m):
                    u=.5+p*i;gap=.33 if dorm else .20
                    bw=p*(1-gap);u+=(p-bw)/2
                    zh=story*.606 if dorm else story*.652
                    facade(u,z+.79,.051,bw,zh,randcol(glass,.17),4)
                    facade(u+bw*.51,z+.79,.084,.074,zh,steel,9)
                    facade(u,z+.79+zh*.72,.082,bw,.079,frame,9)
                    if dorm and j and w>16:
                        facade(u-.12,z+.49,.48,bw+.24,.72,(183,181,166),9)
                        box(*local(u+bw/2,z+.4,.24),bw+.29,.64,.135,ivory,9,t)
            if w>23:
                for i in range(0,m+1,2):
                    box(*local(.5+i*p,0,.092),.35,.4,h,wall,22,t)
                if not dorm:
                    box(*local(w/2,.17,.2),7,.27,3.4,glass,4,t)
                    box(*local(w/2,3.62,1.4),8.5,3.6,.28,steel,9,t)
                    for s in [-3,3]:box(*local(w/2+s,0,2.68),.2,.21,3.62,frame,9)
    if large:
        box(x,y,base+h+.29,6,4.8,2.27,wall)
        box(x,y,base+h+2.56,6.37,5.13,.17,frame,9)
        pts=rng.uniform(pg.bounds[:2],pg.bounds[2:],(int(pg.area/37),2))
        inside=pg.buffer(-3)
        for x1,y1 in pts:
            if hypot(x-x1,y-y1)<6 or not inside.contains(Point(x1,y1)):continue
            box(x1,y1,base+h+.29,2.32,1.26,1.08,steel,9,theta)
            box(x1,y1,base+h+1.37,1.84,1.04,.06,frame,9,theta)
def buildings(data):
    library();oculus();yijia();gates();sporthall();tongxin();butterfly();plaza()
    skip={628240638,263926504,263926505,1456432428,1456310339,482219605}
    for i,(t,pg) in data.items():
        if i in skip:continue
        name=t.get('name','附属建筑 '+str(i))
        if i in (266170483,384612823,263927458,384612824,384612822):
            科研馆.build(i,pg,name);continue
        if i in (135405204,135405205):济人济事.build(i,pg,name);continue
        if i==263925946:同心同德.tongde(block);continue
        if i==263913988:同心同德.tongxin(pg,block);continue
        typ=t.get('building')
        dorm=typ in ('dormitory','residential','apartments')
        color=randcol((203,183,159) if dorm else (206,202,191),.058)
        if i in (384792927,384792928,384792929,384792930,266171110,266171112):
            if i in (266171110,266171112):pg=pg.buffer(3,cap_style=2)
            prism(pg,10.6,3.9,glass,4)
            for z in (10.26,14.5):prism(pg.buffer(.24),z,.34,ivory,9)
            finish('教室连廊 '+str(i));continue
        if pg.area<75:prism(pg,0,3.4,shell);finish(name);continue
        levels=int(t.get('building:levels',6 if dorm else 4 if pg.area>1150 else 2))
        if i in (266233208,1560972528,266233207,266233212,266233209):levels=2
        if i==263927455:levels=3;color=(188,111,75)
        story=3.26 if dorm else 4.04
        if i in (1540669968,1540669969,1540669970):
            levels=17;story=3.70;color=(182,101,70)
        if i==266345018:block(pg,name,4,(193,173,146),False,0,4.7)
        elif i in (266345019,1459780532):
            prism(pg,0,17,steel);prism(pg.buffer(.4),17,.7,shell,9)
        else:
            if not isinstance(pg,Polygon):pg=max(pg.geoms,key=lambda p:p.area)
            block(pg,name,levels,color,dorm,0,story)
        hall_roof(i)
        if i in (266167562,266169310,263922904,263922903):
            a,b=pg.centroid.coords[0]
            if i==263922903:a,b=65,243
            z=levels*story+.35
            box(a,b,z,38,9,1.69,frame,9,theta)
            box(a,b,z+1.69,38,9,.34,(139,173,185),9,theta)
            for u in range(-18,19,2):
                box(a+.829*u,b-.559*u,z+2.02,.14,9,.1,steel,9,theta)
            for v in [-4.5,0,4.5]:box(a+.559*v,b+.829*v,z+2.02,38,.12,.12,steel,9,theta)
        finish(name)
    for a,b in [((103,63),(117,82)),((40,119),(59,151)),((191,100),(238,67)),((172,52),(209,29))]:
        strip(a,b,8,4.8,3.66,glass,4)
        for z in [7.66,11.66]:strip(a,b,z,5.22,.35,ivory)
    finish('教学区 · 过街连廊')
