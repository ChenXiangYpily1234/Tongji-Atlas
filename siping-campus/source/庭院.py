"""从模型的台阶、墙面和路缘放样。只为镜头添加校园小景。"""
from pathlib import Path
import sys,os
from math import pi,sin,cos
import numpy as np
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src/'渲染'))
from campus_features import Mesh
os.chdir(src.parent/'.work')
rng=np.random.default_rng(1983)
stone=(174,169,156);timber=(116,80,48);metal=(62,66,62);edge=(116,123,117)
m=Mesh()
def plate(x,y,z,dx,h,dz,col=stone,k=13):
    m.box([x,y,z],[dx,h,dz],col,k)
def pipe(a,b,r,c=edge):m.tube(a,b,r,c,9,7)
# Granite apron, a staggered walk up to the door, and drainage from the tile roof.
plate(-155,.056,613.48,4.56,.117,9.16)
plate(-155,.042,608.37,26,.092,1.34)
for side in [-1,1]:
    plate(-155+side*2.323,.06,613.48,.093,.175,9.16,(145,145,138))
    plate(-155+side*5.264,.035,616.56,5.78,.115,2.68,(162,160,148))
    for u in [4.74,7.89]:
        x=-155+side*u
        pipe((x,.32,621.89),(x,14.92,621.89),.053)
        pipe((x,.33,621.89),(x,.134,621.57),.053)
        for h in np.arange(.85,15.,2.26):
            plate(x,h,621.975,.153,.044,.269,metal,9)
    for i in range(5):
        x=-155+side*(2.42+.74*i)
        plate(x,.111,617.72,.04,.041,.31,metal,9)
        pipe((x,.123,617.55),(x,.57,617.55),.022)
        pipe((x,.57,617.55),(x,.57,617.94),.022)
        pipe((x,.57,617.94),(x,.123,617.94),.022)
# Vertical rain leaders, masonry reveals, seals and projecting drip rails.
for z in [157.14,170.967,184.802,198.595,212.437]:
    x=71.29
    pipe((x,.3,z),(x,15.079,z),.048,(115,83,65))
    for h in np.arange(.92,15.,1.78):
        plate(x+.061,h,z,.295,.055,.151,(92,72,56),9)
# A parked bicycle is built in its wheel plane; sweep two rings and fit spokes at the hubs.
tyre=(35,34,33);spoke=(142,148,151)
def bicycle(x,y,z,heading,frame):
    def pt(u,h,d=0):
        return np.array([x+u*cos(heading)-d*sin(heading),y+h,z+u*sin(heading)+d*cos(heading)])
    def rod(a,b,w=.018,c=frame):m.tube(pt(*a),pt(*b),w,c,9,6)
    for cx in [-.517,.517]:
        for r,th,col in [(.301,.021,tyre),(.275,.008,spoke)]:
            rings=[]
            for t in np.arange(30)*2*pi/30:
                rings.append([pt(cx+(r+th*cos(a))*cos(t),.322+(r+th*cos(a))*sin(t),th*sin(a)) for a in np.arange(6)*pi/3])
            for i,q in enumerate(rings):
                last=rings[i-1]
                for j in range(6):m.quad(last[j-1],q[j-1],q[j],last[j],col,9)
        for i,t in enumerate(np.arange(14)*pi/7):
            rod((cx,.322,(-1)**i*.033),(cx+.278*cos(t),.322+.278*sin(t)),.0028,spoke)
        rod((cx,.322,-.058),(cx,.322,.058),.027,edge)
    for d in [-.036,.036]:
        rod((-.517,.322,d),(-.133,.734),.011)
        rod((-.517,.322,d),(-.071,.307),.011)
        rod((.517,.322,d),(.381,.764),.014)
        rod((-.519,.35,d),(-.553,.69,d),.008,metal)
        rod((-.681,.688,d),(-.201,.688,d),.011,metal)
    rod((-.071,.307),(.398,.665),.024)
    rod((-.071,.307),(-.137,.782),.022)
    rod((-.119,.614),(.38,.718),.016)
    rod((-.137,.78),(-.174,.89),.014,spoke)
    rod((-.264,.908),(-.063,.923),.047,tyre)
    rod((.408,.681),(.335,.99),.021)
    rod((.332,.98,-.268),(.332,.98,.268),.012,spoke)
    for side in [-1,1]:
        rod((.32,.98,.203*side),(.189,1.02,.257*side),.019,tyre)
        rod((-.064,.309),(-.061+.12*side,.311+.052*side,.093*side),.012,metal)
        rod((-.061+.12*side,.311+.052*side,.093*side),(-.061+.12*side,.311+.052*side,.17*side),.019,tyre)
    rod((-.28,.332),(-.34,.018,.191),.009,metal)
    for h in [.722,.809,.894]:rod((.432,h),(.698,h),.006,tyre)
    for j in range(7):rod((.444+.039*j,.722),(.422+.048*j,.9),.005,tyre)
    for u in [.43,.7]:rod((u,.89,-.139),(u,.89,.139),.008,tyre)
paint=[(37,92,97),(195,146,52),(69,93,118),(175,177,158),(38,53,62),(107,53,46)]
for i,x in enumerate([-160.49,-159.54,-158.8,-158.02,-151.92,-151.02,-149.91]):
    bicycle(x,.093,616.695+rng.uniform(-.123,.108),pi*.5+rng.uniform(-.32,.26),paint[i%6])
for i,(x,z) in enumerate([(-173.12,422.26),(-185.59,431.79),(-192.14,422.54),(-204.67,432.19)]):
    bicycle(x,.214,z,.04+.03*i,paint[i])
# Cast drain grates against kerbs. The road is skewed relative to the world axes.
for side in [-1,1]:
    for j in range(5):
        x=-154.-j*12.8
        z=426.765-(x+173)*.035+3.26*side
        plate(x,.174,z,.675,.007,.291,(62,59,53),9)
        for u in range(13):plate(x-.295+.049*u,.18,z,.019,.009,.269,(111,104,91),9)
# Leaf clusters arch over soil beds, with finer broken edges at the foot of the wall.
fixed=m.array()
def bed(x,y,z,rx,rz,h,n):
    u=rng.random(n)*2*pi
    r=np.sqrt(rng.random(n))
    d=h*np.sqrt(1-r*r*.75)*rng.uniform(.23,1.01,n)
    p=np.stack([x+r*np.sin(u)*rx,y+d,z+r*np.cos(u)*rz],1)
    a=rng.random(n)*2*pi
    L=rng.uniform(.05,.143,n)
    axis=np.stack([np.cos(a)*L,L*rng.uniform(-.43,.81,n),np.sin(a)*L],1)
    across=np.stack([-np.sin(a)*L,L*rng.uniform(-.23,.23,n),np.cos(a)*L],1)*.44
    c=np.array([79.,112.,49.])[None,:]*rng.uniform(.68,1.23,(n,1))*(.58+.52*d[:,None]/h)
    return np.c_[p-axis,p+axis,p+across,c,np.full(n,15.)].astype('f')
beds=[]
for side in [-1,1]:
    for j in range(14):
        x=-155+side*(5.47+.295*j)
        beds.append(bed(x,0,620.03+np.sin(j*.41)*.32,.64,.972,rng.uniform(.72,1.28),1350))
    for j in range(10):
        beds.append(bed(-155+side*(2.89+j*.43),0,614.5,.58,.621,rng.uniform(.45,.78),805))
for j in range(40):
    beds.append(bed(-168+j*.9,.0,647,.95,.78,1.02,610))
for side in [-1,1]:
    for j in range(50):
        x=-147.-j*1.46
        z=426.765-(x+173)*.035+5.26*side
        beds.append(bed(x,.32,z,.816,.244,rng.uniform(.436,.61),470))
out=np.vstack([fixed,*beds])
print('courtyard',len(out))
np.save('庭院',out)
