"""校前区西侧。总图轮廓与 A02、B11、B15–18 交叉核对。"""
from 几何 import *
stone=(158,158,151)
def tongxin(pg,block):
    # 圆厅另建。两翼之间仅留悬空横廊。
    north=pg.intersection(rect(-255,-47.57,-159,-6))
    south=pg.intersection(rect(-251,-96,-159,-71.53))
    south=south.union(Polygon([(-251,-80),(-243,-57.92),(-226,-71.2),(-225,-84)]))
    for wing,poly,n,edge in [('南',south,5,[(-251,-82),(-241.9,-89.18),(-236.5,-92.48),(-230,-94.26),(-224,-95),(-162,-95.2)]),
                              ('北',north,4,[(-240.9,-8.17),(-222,-24.43),(-216,-27.3),(-166,-27.49)])]:
        if poly.geom_type!='Polygon':poly=max(poly.geoms,key=lambda p:p.area)
        block(poly,'同心楼',n,stone,False,0,4.03)
        h=n*4.03+.88
        line=LineString(edge)
        for d in [.18,.82,1.51,2.24,2.94]:
            offset=line.offset_curve(-d if n==5 else d)
            prism(offset.buffer(.098),h,.15,ivory,9)
        for dist in np.arange(.15,line.length-1,3.3):
            a,b=line.interpolate(dist),line.interpolate(dist+1)
            side=3 if n==5 else -3
            rod((a.x,a.y,h-1.55),(a.x+side*(b.y-a.y),a.y-side*(b.x-a.x),h),.094,steel,9)
        if n==5:
            for j in range(25):
                box(-249+j*.52,-97.4,.11,.55,5.2,.165*(j+1),ivory)
            box(-229.8,-97.4,0,13.3,5.18,4.23,stone)
            box(-218,-95.52,.25,12,1,15.6,glass,4)
            for x in np.arange(-224,-211,1.48):box(x,-96,.22,.125,.41,15.95,steel,9)
        else:
            for j in range(4):
                box(-239,-8.72,4.03*j,6,3.74,.38,ivory,9,-.68)
                box(-239,-8.72,4.03*j+1.18,6.12,3.8,.09,steel,9,-.68)
        finish('同心楼 · '+wing+'翼')
    for j in range(4):
        z=4.25+4.3*j
        strip((-183.2,-73),(-183,-46.5),z,9.9,.41,shell)
        strip((-168,-83.2),(-154.81,-83.2),z,4.04,.39,shell)
        for q in (-1,1):
            box(-183+4.8*q,-59.59,z+.4,.21,24,1.06,steel,9)
            box(-161.3,-83.2+q*1.96,z+.4,12.87,.16,1,frame,9)
    finish('同心楼 · 内庭连桥')

def tongde(block):
    # 东楼巨框朝向嘉园广场，门厅上方围合露台，后部与西楼通过架空廊相接。
    angle=-.328
    block(Polygon([(-17.65,35.1),(-14.3,15),(-13.1,1.28),(12.45,1.28),(13.8,35.1)]),'同德东',3,stone,False,0,4.42)
    block(Polygon([(-18.33,46.2),(-17.65,35.1),(13.8,35.1),(14.92,47.5)]),'同德北',5,(169,171,166),False,0,4.13)
    for x in [-11.84,11.84]:
        box(x,.02,0,2.84,3.6,21.48,stone)
        for z in np.arange(2.12,21,1.38):box(x,-1.82,z,2.85,.082,.036,frame,9)
        box(x,18,13.24,1.12,33,1.37,stone)
    box(0,.02,15.12,20.84,3.59,6.36,stone)
    box(0,-.86,1.82,21.14,.68,13.32,glass,4)
    for x in np.linspace(-10.3,10.3,15):
        box(x,-1.27,1.84,.086,.16,13.44,steel,9)
    for x in np.linspace(-8.6,8.6,9):
        box(x,-1.86,16.37,.175,.13,3.65,steel,9)
    for z in np.arange(5.1,15.2,.872):
        box(0,-1.51,z,20.95,.94,.131,steel,9)
    for x in (-7.4,-4,4,7.4):
        box(x,-1.53,1.88,2.91,.4,3.24,glass,4)
        for s in [-1.31,0,1.31]:box(x+s,-1.78,1.91,.084,.15,3.12,ivory,9)
    for j in range(12):box(-9,-10.11+j*.435,.109,45,.44,.149*(j+1),shell)
    box(-9,-2.03,.109,45,6.25,1.79,shell)
    for j in range(5):
        box(12.65,17.99,4.04*j,.87,34.8,.46,stone)
        box(-12.65,18,4.04*j,.83,34.8,.46,stone)
    for x in [-12.74,12.74]:
        for y in [1.62,33.12]:box(x,y,.07,1.01,1.7,20.6,stone)
        box(x,18,20.62,1.05,35,1.01,stone)
    for y in (2,34.4):
        box(0,y,21.18,25.25,1.06,.39,ivory)
    finish('同德楼 · 东楼展厅与高台',-85.53,-96.42,angle)
    block(rect(-119.67,-92.2,-110.69,-43.78),'同德西',5,stone,False,0,4.12)
    for j in range(4):
        z=4.25+4.3*j
        box(-123,-83.24,z,16.38,5.78,.28,ivory)
        for k in (-1,1):
            box(-123,-83.24+k*2.75,z+1.13,16.47,.145,.12,frame,9)
            for x in np.arange(-130,-116,1.58):box(x,-83.24+k*2.75,z,.076,.076,1.1,steel,9)
    for j in range(3):
        strip((-113,-77),(-91,-78.58),4.03*(j+1),11,.38,stone)
    box(-102.45,-81.09,.17,17.26,15.1,13.4,stone)
    box(-102.03,-88.8,1.71,12.1,.45,7.74,glass,4)
    for j in range(9):box(-108+j*1.51,-89.03,1.72,.105,.18,7.72,steel,9)
    for j in range(4):box(-105+j*1.88,-89.05,10.41,.26,.33,1.94,frame,9)
    finish('同德楼 · 西楼与连廊')
