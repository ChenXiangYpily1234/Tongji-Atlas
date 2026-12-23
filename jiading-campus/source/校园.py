from 几何 import *
from 地标 import buildings
import json,运动场,shapely,风与水,羽毛球馆,满天星
from shapely.ops import unary_union

rng=np.random.default_rng(9506)
ways={r['id']:(r['tags'],r['xy']) for r in json.load(open(src.parents[1]/'参考资料/底图/jiading.json'))}
def area(i):return Polygon(ways[i][1]).buffer(0)
campus=area(384531657)
water=unary_union([area(i) for i,(t,p) in ways.items() if t.get('natural')=='water' or i==135382301]) - area(135485398)-area(135382300)
land=rect(-1850,-1850,1850,1850)
slab(land-water,0,(108,143,67),2)
prism(water.buffer(.4)-water,-1.4,1.421,(158,146,126),13)
slab(water,-.73,(48,125,132),6)
finish('同舟河与济海 · 水岸')
data={};outer=[]
for i,(t,p) in ways.items():
    if 'building' not in t and i!=482219605:continue
    pg=area(i) if len(p)>2 else LineString(p)
    if campus.contains(pg.centroid):data[i]=(t,pg)
    elif pg.area>200:outer.append(pg)
print('校内轮廓',len(data),flush=True)
buildings(data)
for j,pg in enumerate(outer):
    h=float(rng.integers(4,15))*3.56
    prism(pg,0,h,(197,190,175),26)
    prism(pg.buffer(.3),h,.59,steel,9)
for s in range(4):
    for i in range(-14,15):
        x,y=930+rng.uniform(85,490),i*84+rng.uniform(-12,12)
        for j in range(s):x,y=-y,x
        box(x,y,0,63,32,rng.integers(5,23)*3.56,(186,184,173),26,.06)
finish('城际远景 · 周边街区')
运动场.build()
羽毛球馆.build()
满天星.build()
roads=[];squares=[];foot=[];avenues=[];hedges=[]
for i,(t,p) in ways.items():
    kind=t.get('highway');name=t.get('name','')
    if not kind or i==164316004:continue
    if t.get('area')=='yes':foot.append(area(i));continue
    line=LineString(p).intersection(rect(-995,-962,1002,964))
    if line.is_empty:continue
    small=kind in ('pedestrian','path','footway','steps')
    w=(8 if name in ('桃李大道','栋梁大道') else 1.48) if small else 7 if kind in ('trunk','primary') else 3.97 if t.get('oneway')=='yes' else 4.82
    pg=line.buffer(w,quad_segs=4)
    (foot if small else roads).append(pg)
    if name and not small and kind not in ('trunk','primary'):avenues.append((line,w))
    if 'bridge' in t and line.length>7:
        if name=='栋梁大道':w=8.08
        prism(pg,-.51,.58,shell)
        for side in (-1,1):
            edge=line.offset_curve(side*(w-.17))
            if edge.geom_type!='LineString':continue
            for a,b in zip(edge.coords,edge.coords[1:]):
                for h in [.22,.53,.79,1.18]:strip(a,b,h,.1,.085,frame)
            for u in np.linspace(0,edge.length,max(2,round(edge.length/2.5))):
                x,y=edge.interpolate(u).coords[0];box(x,y,.07,.37,.37,1.21,shell)
for r in [Point(83.7,103).buffer(26.1)-Point(83.7,103).buffer(18.25),
          LineString([(68,104),(101,149),(142,209),(169,242)]).buffer(8.44)]:
    roads.append(r)
finish('校园桥梁 · 桥面栏杆')
buildArea=unary_union([p.buffer(0) for t,p in data.values() if p.area>0])
road=unary_union(roads);walk=unary_union(foot)
square=unary_union([buildArea.buffer(4.8,join_style=2),Point(-132.52,-227.39).buffer(31),Point(-149,165).buffer(24),Point(-80,-150).buffer(14)])-water
slab(square,.059,(185,177,156),24)
slab(walk,.091,(195,182,159),24)
slab(road,.103,(95,100,99),25)
slab(road.buffer(.46)-road,.103,(191,186,164),13)
finish('道路与建筑铺地')
# 交叉路口、行道树和路灯
plant=[]
def tree(x,y,k,scale):
    t=rng.uniform(0,2*pi)
    plant.append((x,-.01,y,rng.uniform(.93,1.07),scale*cos(t),scale*sin(t),scale,k))
def lamp(x,y,ang):
    box(x,y,0,.4,.4,.45,frame,9)
    rod((x,y,.41),(x,y,6.36),.082,steel,9,6)
    rod((x,y,6.28),(x+1.34*cos(ang),y+1.34*sin(ang),6.94),.066,steel,9,6)
    box(x+1.47*cos(ang),y+1.47*sin(ang),6.91,.93,.38,.18,steel,9,ang)
    box(x+1.47*cos(ang),y+1.47*sin(ang),6.87,.69,.29,.05,porcelain,12,ang)
def garden(x,y,r):
    a=Point(x,y).buffer(r,48)
    slab(a,.118,(183,181,155),13)
    slab(a.buffer(-.86),.136,(120,151,58),2)
    for j,c in enumerate([(134,49,52),(147,178,55),(137,42,41)]):
        points=[]
        for u in np.arange(0,2*pi,.036):
            v=r*(.73-j*.166+.081*sin(5*u))
            points.append((x+v*cos(u),y+v*sin(u)))
        prism(Polygon(points),.142,.29+j*.09,c,37)
def addtrees(line,spacing,k,scale):
    for dist in np.arange(2,line.length,spacing):
        x,y=line.interpolate(dist).coords[0]
        tree(x,y,k,rng.uniform(.89,1.11)*scale)
garden(83.7,103,17.97)
tree(83.7,103,2,1.33)
for i in range(2):
    strip((108.54+.29*i,154.7),(134.15+.29*i,194.54),.115,.1,.012,(226,164,43),11)
for j in range(2):
    for x in np.arange(-9,9,.86):
        u=-37.7 if j==0 else 37.7
        box(120.75+.829*x+.559*u,173.83-.559*x+.829*u,.117,.39,3.54,.009,porcelain,11,-.593)
for u in [-42,-32,32,42,52]:
    for x in (-12,12):
        tree(120.75+.829*x+.559*u,173.83-.559*x+.829*u,4,1.06)
for u in [-24,-16,-8,8,16,24]:
    for x in (-13,13):tree(120.75+.829*x+.559*u,173.83-.559*x+.829*u,4,.75)
for x,y in [(-124,-239),(-146,-221),(-152,-224),(-127,-245)]:
    tree(x,y,0,1.18)
for a in np.linspace(-2.73,1.85,32):
    if sin(a)<-.63:continue
    x,y=-101+40*cos(a),-182+40*sin(a)
    if not road.contains(Point(x,y)):tree(x,y,0,rng.uniform(.88,1.14))
for x in (-1,1):
    a,b=(-9.9,-.3) if x<0 else (23.5,-21.7)
    line=LineString([(a+5.93*x*.82,b-5.93*x*.56),(83.7+26*x*.82,103-26*x*.56)])
    addtrees(line,6.83,4,1.05)
    for j in range(9):
        p=line.interpolate(j*12.6+3)
        lamp(p.x,p.y,pi-.594 if x>0 else -.594)
for side in [-1,1]:
    line=LineString([(-146+side*10,-60),(-148+side*10,18)])
    addtrees(line,6.1,3,1.04)
    hedges.append(line.buffer(.73))
    for j in range(5):lamp(-147+8.94*side,-50+j*15,pi if side>0 else 0)
for p in hedges:prism(p,0,.66,(81,118,48),37)
# 双桥之间的台阶、灌木和滨水花池
for j in range(7):
    box(8-.31*j,-9-.46*j,.01-.088*j,20.6,.68,.3,ivory,22,-.59)
for s in (-1,1):
    for j in range(3):
        box(13+s*9.4*.83+.56*j*5,-2-s*9.4*.56+.83*j*5,.05,2.55,4.38,.62,(95,114,53),37,-.59)
        tree(13+s*9.4*.83+.56*j*5,-2-s*9.4*.56+.83*j*5,5,.58)
for s in [-1,1]:
    for j in range(7):
        x=149+j*12;y=-227.93+s*6.59
        box(x,y,.12,4.22,1.79,.51,shell)
        box(x,y,.61,3.96,1.55,.42,(78,124,58),37)
        tree(x,y,0,.54)
finish('花坛与道路照明')
sports=unary_union([area(i).buffer(6.2) for i in [135406216,135406217,263914852,263914853,263914854,1456432429,1456432430]]+[rect(257,538,348,709)])
empty=unary_union([water.buffer(1.8),road.buffer(1.8),walk.buffer(.66),buildArea.buffer(2.28),sports,Point(-132,-227).buffer(29),Point(-100,-180).buffer(39),Point(-148,165).buffer(17.9),Point(83.7,103).buffer(24),LineString([(-148,-100),(-148,30)]).buffer(14)])
shapely.prepare(empty)
for line,w in avenues:
    if line.length<18 or line.geom_type!='LineString':continue
    for s in [-1,1]:
        edge=line.offset_curve(s*(w+2.8))
        for j,d in enumerate(np.arange(3,edge.length,8.3)):
            x,y=edge.interpolate(d).coords[0]
            if shapely.contains_xy(empty,x,y):continue
            if j%5==1:
                a,b=line.interpolate(d).coords[0]
                lamp(x,y,atan2(b-y,a-x))
            tree(x,y,rng.choice([0,0,0,2,1]),rng.uniform(.71,1.14))
    for d in np.arange(2,line.length-4,7):
        p=line.interpolate(d).coords[0];q=line.interpolate(d+2.95).coords[0]
        strip(p,q,.11,.139,.01,porcelain,11)
finish('道路 · 标线与庭灯')
# 林间保留整片草场，水岸、道路和教学区树群加密。
cloud=rng.uniform([-848,-785],[852,809],(63500,2))
x,y=cloud.T
f=.13+.15*(np.sin(x*.034)+np.cos(y*.039)+np.sin(.017*x-.045*y))+.17*(y>0)
near=shapely.contains_xy(water.buffer(14.5),x,y)
ok=(~shapely.contains_xy(empty,x,y))&shapely.contains_xy(campus.buffer(15),x,y)&(rng.random(len(x))<np.where(near,.85,np.maximum(.046,f)))
cell=set()
for a in plant:cell.add((round(a[0]/6),round(a[2]/6)))
for x,y in cloud[ok]:
    key=round(x/6),round(y/6)
    if key in cell:continue
    cell.add(key)
    tree(x,y,int(rng.choice([0,1,2,3,4,5],p=[.46,.18,.08,.065,.165,.05])),rng.uniform(.62,1.31))
for x,y in rng.uniform([-966,-931],[978,965],(4700,2)):
    if not campus.contains(Point(x,y)) and not empty.contains(Point(x,y)):tree(x,y,0,rng.uniform(.84,1.49))
# 入画范围避让通航水面、花圃和中央草带。
clear=unary_union([rect(125,533,240,675),Point(-338,-42).buffer(7),LineString([(-289,-2),(-271,-11)]).buffer(10.85),LineString([(8,-10),(59,65)]).buffer(10.5),LineString([(-157,-248),(-132,-227)]).buffer(5.4),Point(-266,-60).buffer(22.5)])
for x,y in [(-101,-182),(-112,-170)]:
    for side in (-1,1):
        arc=[(x+side*(16+2.8*sin(i*.28))+.64*i,y+1.03*i-15.*side) for i in range(-10,11)]
        prism(LineString(arc).buffer(.85),.06,.59,(73,112,42),37)

finish('校前区 · 绿篱')
# 艺嘉楼西侧开敞草坪。南北两片以弧形园路分开，南缘接成排花池。
meadow=Polygon([(138,-68),(159,-58),(187,-19),(238,-54),(230,-77),(254,-97),(244,-118),
               (277,-155),(245,-173),(218,-175),(173,-150),(149,-129),(140,-106)])
side=Polygon([(338,-163),(369,-111),(431,-157),(353,-213),(337,-214)])
green=(meadow.union(side)-water.buffer(.6)-walk.buffer(.12)-road.buffer(.44)-square)
tile=Polygon([(197,-157),(236,-119),(271,-156),(224,-170)])
paths=LineString([(162,-146),(191,-131),(201,-115),(211,-105)]).buffer(1.17)
slab(green,.044,(123,157,65),2)
slab(paths & green,.121,(182,120,88),24)
for j in range(6):
    x,y=205.6+j*4.08,-97.75+3.11*sin((j-1)*.57)
    box(x,y,.057,.89,3.72,.392,ivory,22,.27-j*.11)
    box(x,y,.449,.98,3.79,.082,porcelain,22,.27-j*.11)
for i in range(-4,5):
    for j in range(-3,4):
        pg=rect(220+i*9.15,-148+j*9,228+i*9.15,-140+j*9)&tile&green
        if pg.area>10:prism(pg,.072,.28,(83+(i%3)*7,122+(j%3)*5,57),37)
slab((tile&green)-paths,.081,(169,166,144),24)
for n in range(11):
    box(252+n*2.88,-158-n*1.65,.122,.1,8.19,.015,steel,9,-.55)
finish('艺嘉楼西侧 · 大草坪与花园')
风与水.blades(green-paths-tile)
clear=unary_union([clear,meadow,side,rect(-116,-117,-71,-97),Point(-78,-147).buffer(12),rect(-118,-146,-73,-97),rect(-64,-191,0,-128),rect(-64,-210,-27,-176),Point(-81,-167).buffer(9),Point(-288,-61).buffer(13),Point(363,301).buffer(20.1),rect(349,278,397,313)])
plant=[a for a in plant if not clear.contains(Point(a[0],a[2]))]
for x,y,k,s in [(215,-76,0,1.24),(211,-80,0,1.16),(217,-82,0,1.09),(221,-74,2,1.02),
                (150,-110,0,1.12),(151,-116,0,1.25),(179,-129,0,1.34),(173,-130,0,1.02),
                (179,-34,0,1.1),(226,-57,0,1.23),(211,-46,0,1.15),(234,-161,4,1)]:
    tree(x,y,k,s)
trees=np.array(plant,'f')
np.save(work/'园林.npy',trees)
np.savez(work/'校园.npz',**parts)
print(len(parts),'objects',sum(map(len,parts.values())),'triangles',len(trees),'trees')
