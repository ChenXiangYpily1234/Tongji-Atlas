"""校前区东侧。济人楼双门厅与斜坡广场，济事楼双翼、内院与悬挑阶梯教室。"""
from 几何 import *
from PIL import Image, ImageFont, ImageDraw
import cv2

stone=(146,148,145)
light=(195,197,190)
sash=(88,99,103)
tint=(55,82,97)
white=(226,227,216)

class Wall:
    """沿立面的横坐标向右，进深朝室外。"""
    def __init__(self,a,b):
        self.x,self.y=a
        dx,dy=b[0]-self.x,b[1]-self.y
        self.w=hypot(dx,dy)
        self.t=atan2(dy,dx)
        self.c,self.s=dx/self.w,dy/self.w
    def p(self,x,d,z):
        return (self.x+self.c*x+self.s*d,self.y+self.s*x-self.c*d,z)
    def beam(self,x,d,z,w,depth,h,col,k=9):
        box(*self.p(x,d,z),w,depth,h,col,k,self.t)
    def pane(self,x,d,z,w,h,col=tint,k=4):
        a,b=x-w*.5,x+w*.5
        quad(self.p(a,d,z),self.p(b,d,z),self.p(b,d,z+h),self.p(a,d,z+h),col,k)
    def curtain(self,x,d,z,w,h,cols,rows):
        self.pane(x,d,z,w,h)
        for u in np.linspace(x-w/2,x+w/2,cols+1):
            self.beam(u,d+.075,z,.083,.145,h,sash)
        for v in np.linspace(z,z+h,rows+1):
            self.beam(x,d+.09,v,w,.17,.085,frame)
    def doors(self,x,z,d):
        self.beam(x,d+1.61,z+3.56,10.6,3.46,.135,(111,146,155),4)
        for u in np.linspace(x-5.18,x+5.18,8):
            self.beam(u,d+1.64,z+3.47,.093,3.51,.12,frame)
            rod(self.p(u,d+2.93,z+3.7),self.p(u,d+.06,z+4.8),.029,steel,n=5)
        for j in range(6):
            u=x+(j-2.5)*1.21
            self.pane(u,d+.21,z,1.19,2.85,(39,61,69))
            self.beam(u-.58,d+.26,z,.074,.1,2.89,steel)
            self.beam(u+(.46 if j%2==0 else -.46),d+.38,z+.73,.047,.09,.98,white)
        self.beam(x+3.58,d+.26,z,.074,.1,2.89,steel)
        self.beam(x,d+.25,z+2.83,7.26,.16,.1,steel)
    def letters(self,text,x,d,z,size,col,vertical=True):
        font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',148,index=2)
        for j,ch in enumerate(text):
            im=Image.new('L',(170,170))
            ImageDraw.Draw(im).text((85,85),ch,font=font,fill=255,anchor='mm')
            loops,tree=cv2.findContours((np.asarray(im)>102).astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
            dx=x if vertical else x+size*(j-(len(text)-1)/2)
            dz=z-1.58*j*size if vertical else z
            for k,entry in enumerate(tree[0]):
                if entry[3]!=-1:continue
                rings=[cv2.approxPolyDP(a,.78,True).reshape(-1,2) for n,a in enumerate(loops) if n==k or tree[0][n][3]==k]
                rings=[r for r in rings if len(r)>=3]
                if not rings:continue
                uv=np.concatenate(rings).astype('d')
                if mapbox_earcut is not None:
                    ids=mapbox_earcut.triangulate_float64(uv,np.cumsum(list(map(len,rings)),dtype='u4')).reshape(-1,3)
                    pt=[self.p(dx+(u-85)*size/148,d,dz+(85-v)*size/148) for u,v in uv]
                    for a,b,c in ids:tri(pt[a],pt[c],pt[b],col,9)
                else:
                    from shapely.ops import triangulate
                    pg=Polygon(rings[0],rings[1:])
                    for q in triangulate(pg):
                        if not pg.covers(q.representative_point()):
                            continue
                        v=list(q.exterior.coords)[:3]
                        pt=[self.p(dx+(u-85)*size/148,d,dz+(85-vv)*size/148) for u,vv in v]
                        tri(pt[0],pt[2],pt[1],col,9)

def roof(pg,z):
    slab(pg.buffer(-.15),z+.03,(103,107,109),25)
    prism(pg-pg.buffer(-.33),z-.02,.66,stone)
    prism(pg.buffer(.06,join_style=2)-pg.buffer(-.37),z+.64,.09,steel,9)

def windows(a,b,n,wide=False):
    f=Wall(a,b)
    if f.w<3:return
    count=max(1,round((f.w-1)/3.41))
    pitch=(f.w-1)/count
    for j in range(n):
        z=.77+4.32*j
        f.pane(f.w/2,.052,z-.27,f.w,.068,frame,9)
        for i in range(count):
            x=.5+(i+.5)*pitch
            w=pitch*(.88 if wide else .67)
            f.pane(x,.082,z,w,3.08,(68+6*(i%3),93+7*(j%2),110))
            for u in [-.31,.31]:f.pane(x+w*u,.115,z,.071,3.08,steel,9)
            for h in [.59,2.53]:f.pane(x,.136,z+h,w,.074,steel,9)
            f.beam(x,.155,z-.14,w+.14,.34,.14,light,22)
            if wide and j==n-1:f.beam(x,.34,z+2.87,w+.32,.81,.135,steel)

def bridge(near,far):
    for z in [5,9.3,13.6,17.9]:
        length=abs(far-near)
        bottom=min(near,far)
        box(15.6,(near+far)/2,z,4.35,length,.59,stone,22)
        for x in [13.51,17.69]:
            for h in [.86,1.08,1.49]:box(x,(near+far)/2,z+h,.068,length,.064,white,9)
            for y in np.arange(bottom+.15,bottom+length,1.41):box(x,y,z+.58,.068,.07,.94,white,9)

def jiren(pg):
    # 弧形广场面双开间，入口平台标高 1.9 米。
    prism(pg,0,18.91,stone)
    roof(pg,18.91)
    ring=list(orient(pg).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        if a[0]<1 and b[0]<1:continue
        windows(a,b,4,abs(a[1]-b[1])>16)
    facade=LineString([(-31.869,-133.415),(-25.994,-140.711),(-17.196,-153.228),(-13.283,-160.901),(-10.35,-166.666),(-4.094,-181.468),(.6,-200.15)])
    def bay(a,b):return Wall(facade.interpolate(a).coords[0],facade.interpolate(b).coords[0])
    for start in (0,26.25):
        f=bay(start,start+23.2);c=f.w*.5
        f.beam(c,2.28,.02,f.w+.12,5.64,1.88,light,22)
        f.curtain(c,.62,1.90,f.w-5.68,11.91,14,8)
        for side in (-1,1):
            f.beam(c+side*(c-1.38),.42,1.9,2.8,2.05,17.9,stone,22)
            f.beam(c+side*10.25,6.79,.12,3.62,4.16,1.63,ivory,22)
            f.beam(c+side*10.25,6.79,1.76,3.24,3.86,.41,(88,121,56),37)
        f.beam(c,.41,13.76,f.w,2.08,6.08,stone,22)
        f.pane(c,1.475,15.37,f.w-5.4,2.31,(134,134,127),22)
        for u in np.linspace(2.84,f.w-2.84,8):
            f.beam(u,1.51,15.38,.13,.11,2.32,ivory,9)
        for z in np.arange(6.17,13.61,.631):
            f.beam(c,1.12,z,f.w-5.53,.76,.157,(107,119,122))
        f.doors(c,1.9,.68)
        for j in range(12):f.beam(c,9.43-.37*j,.12,16.8,.38,(j+1)*1.78/12,ivory,22)
        for x in np.arange(.45,f.w,.59):f.pane(x,1.462,14,.037,5.61,(177,179,174),9)
    for a in (23.2,49.45):
        f=bay(a,a+3.05);f.curtain(f.w/2,.24,1.86,f.w,14.31,3,9)
    f=bay(52.5,facade.length)
    f.beam(f.w/2,.49,.08,f.w,2.25,19.41,stone,22)
    for j in range(4):
        z=2.74+j*4.16
        for x in [5.48,7.04,8.60,10.16]:
            f.pane(x,1.647,z,.54,2.64)
            f.beam(x-.29,1.69,z,.083,.17,2.74,light)
        f.curtain(1.73,1.65,z-.16,1.81,2.83,2,3)
    for x in np.arange(12.4,22.3,2.16):
        for z in np.arange(2.1,19.3,.58):f.pane(x,1.648,z,.31,.068,light,9)
    f.letters('济人楼',17.49,1.706,15.92,1.04,white)
    # 中部玻璃天窗，东北侧通风设备。
    box(9.8,-159.7,18.96,14,24,.36,glass,4,.42)
    for j in range(-5,6):
        box(9.8+j*1.25*cos(.42),-159.7+j*1.25*sin(.42),19.32,.113,24,.085,steel,9,.42)
    for j in range(-8,9):
        box(9.8-j*1.4*sin(.42),-159.7+j*1.4*cos(.42),19.4,14,.1,.063,frame,9,.42)
    for x,y in [(-8,-128),(48,-186)]:
        box(x,y,18.96,8,6,1.68,frame,9)
        for u in (-2.7,0,2.7):
            box(x+u,y,20.64,2.4,4.3,.44,steel,9)
            for v in np.arange(-1.7,1.91,.42):box(x+u,y+v,21.08,1.9,.22,.066,coal,9)
    bridge(-200,-213.8)

def jishi(pg):
    # 东端退让首层，抬升悬挑阶梯教室。院落两侧分别四、五层。
    end=Wall((66.071,-372.05),(80.154,-354.964))
    cap=Polygon([end.p(x,d,0)[:2] for x,d in [(-2,-14),(24,-14),(24,3),(-2,3)]])
    north=pg.intersection(Polygon([(23,-238),(23,-294),(63,-327),(73.698,-321.037),(104,-303),(103,-239)]))
    south=pg-north
    h=21.62
    prism(north,0,17.31,stone);roof(north,17.31)
    prism(south-cap,0,h,stone);roof(south,h)
    prism(south.intersection(cap),6.21,h-6.21,stone)
    for x in np.linspace(2.01,end.w-2.01,4):
        rod(end.p(x,-6.91,.04),end.p(x,-1.04,6.37),.564,light,22,18)
    end.curtain(end.w/2,.13,7.01,end.w-1.8,12.35,13,5)
    end.beam(end.w/2,1.31,21.33,end.w+1,3.18,.39,ivory)
    for x in np.linspace(1.2,end.w-1.2,8):
        rod(end.p(x,.13,19.63),end.p(x,2.8,21.34),.13,steel,n=6)
    ring=list(orient(pg).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        if a[0]<1 and b[0]<1:continue
        if max(a[1],b[1])<-354:continue
        mid=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
        n=4 if north.distance(mid)<.26 else 5
        f=Wall(a,b)
        if cap.intersects(LineString([a,b])):
            for j in range(3):f.pane(f.w/2,.16,7.43+4.45*j,f.w-.67,3.19)
        else:windows(a,b,n,n==4)
    for z in (4.4,8.74,13.06,17.36):
        strip((55,-333),(74,-309),z,5.81,.46,stone,22)
        for d in (-2.74,2.74):
            for a in (.71,1.1,1.46):strip((55+d*.78,-333-d*.62),(74+d*.78,-309-d*.62),z+a,.068,.071,white)
    # 正面通高玻璃门厅、悬挑玻璃雨棚与灰砖题字墙。
    front=Wall((-1.009,-253.625),(-.038,-304.406))
    front.curtain(24.46,.21,.82,15.32,16.37,12,9)
    front.doors(24.46,.82,.26)
    for j in range(5):front.beam(24.46,5.62-.42*j,.12,15.34,.43,.14*(j+1),light,22)
    front.beam(24.46,1.79,.12,15.34,3.6,.695,light,22)
    for j in range(4):
        front.curtain(10.18,.18,1.03+4.3*j,2.32,3.44,2,3)
        for x in np.arange(34,50,3.39):front.curtain(x,.11,1.08+4.3*j,2.33,3.01,2,2)
    for z in np.arange(.44,17.37,.46):
        for x in (1.7,4.16,6.52,12.5,15.6):front.pane(x,.121,z,.28,.067,light,9)
    front.letters('济事楼',14.04,.218,15.81,1.08,white)
    front.beam(11.67,6.27,.04,3.58,.34,.47,coal)
    front.beam(11.67,6.27,.51,4.51,.29,1.56,ivory)
    front.letters('同济大学软件学院',11.67,6.43,1.31,.474,coal,False)
    # 顶层弧形连续格架沿南翼外侧折转，厚梁与斜撑分别建模。
    path=LineString([(-1.009,-253.625),(-.038,-304.406),(2.504,-313.52),(7.789,-323.997),(21.672,-338.111),(66.071,-372.05)])
    for d in np.arange(-.41,3.42,.71):
        points=path.offset_curve(-d).coords
        for a,b in zip(points,points[1:]):strip(a,b,22.42,.17,.19,white)
    for u in np.linspace(.21,path.length-.21,32):
        a,b=path.interpolate(u-.18).coords[0],path.interpolate(u+.18).coords[0]
        f=Wall(a,b)
        rod(f.p(.18,.18,20.44),f.p(.18,3.28,22.38),.111,steel,n=6)
        strip(f.p(.18,-.54,0),f.p(.18,3.43,0),22.18,.26,.24,white)
    for x,y,ang in [(10.8,-260,0),(60,-355,-.67)]:
        for j in range(-7,8):
            box(x+1.55*j*cos(ang),y+1.55*j*sin(ang),22.41,.19,15.6,.34,white,9,ang)
        for j in (-7,-3,3,7):
            box(x-j*sin(ang),y+j*cos(ang),22.13,22,.24,.26,steel,9,ang)
    for x in [-.33,22.96]:front.beam(x+4.3,.19,18.16,6.3,.29,2.78,glass,4)
    box(2.1,-308,0,5.54,5.67,24.62,stone)
    for i in range(6):box(2.1,-308,24.63+i*.63,4.01,4.4,.12,frame,9)
    for x in (.12,4.08):
        for y in (-310.16,-305.84):box(x,y,24.64,.17,.17,3.26,frame,9)
    bridge(-254.54,-242.4)

def build(i,pg,name):
    if i==135405204:jiren(pg)
    else:jishi(pg)
    finish(name)
