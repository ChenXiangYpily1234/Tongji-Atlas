"""西南一楼的阳台、木窗、檐下构件，爱校路篮架和球网。坐标沿用校园模型。"""
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path
from math import cos,sin,pi
import sys,os
src=Path(__file__).resolve().parent
old=src/'渲染'
sys.path.insert(0,str(old))
from campus_features import Mesh
os.chdir(src.parent/'.work')
m=Mesh()
red=(112,56,47);wood=(60,70,78);ivory=(237,230,211);edge=(167,158,147)
def box(x,y,z,l,h,w,c=ivory,k=0):
    m.box([x,y,z],[l,h,w],c,k)
def beam(a,b,r,c=red,k=10):
    m.tube(a,b,r,c,k,8)
def lettering(x,y,z,ch):
    mask=Image.new('L',(154,154))
    ImageDraw.Draw(mask).text((77,74),ch,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',130,index=2),anchor='mm',fill=255)
    assert mask.getbbox(),ch
    for j,r in enumerate(np.array(mask)):
        for l,h in np.flatnonzero(np.diff(np.r_[False,r>100,False])).reshape(-1,2):
            box(x+((l+h)*.5-77)*.0095,y-(j-77)*.0095,z,(h-l)*.0095,.0098,.018,(67,58,48),10)
# 修缮照中的“西 南 樓”在二层窗上方，三跨各一字。
box(-155,7.426,621.928,9.19,1.70,.194)
for j,ch in enumerate('西南樓'):
    lettering(-158.08+j*3.08,7.439,621.817,ch)
    x=-158.08+j*3.08
    frame=(116,47,39) if j!=1 else (41,64,57)
    box(x,3.09,621.618,2.27,.102,.09,frame,10)
    for d in [-1,1]:
        box(x+.547*d,.706,621.614,1.079,1.061,.105,frame,10)
        box(x+.547*d,.715,621.551,.775,.731,.061,tuple(v*.8 for v in frame),10)
        box(x+1.09*d,1.883,621.57,.142,3.37,.156,frame,10)
        box(x+.052*d,1.906,621.58,.096,3.19,.135,frame,10)
        box(x+.547*d,1.271,621.601,1.082,.13,.142,frame,10)
        box(x+.547*d,2.716,621.61,1.082,.081,.127,frame,10)
        for u in [1,2]:box(x+d*.363*u,2.239,621.612,.036,1.89,.095,frame,10)
        box(x+.16*d,1.519,621.491,.029,.297,.044,(177,143,82),9)
    box(x,3.576,621.604,2.391,.22,.186,red,10)
    box(x,3.747,621.49,2.493,.145,.266,red,10)
for j in range(4):
    x=-159.61+3.071*j
    box(x,7.856,621.755,.309,6.78,.387)
    box(x,12.957,620.724,.279,3.21,.353)
    for h,w in [(11.28,.68),(11.07,.51),(14.48,.55),(14.78,.74)]:
        box(x,h,620.8,w,.165,.752,edge if h<12 else red)
    box(x,10.996,621.088,.31,.366,1.67)
    box(x,3.26,618.985,.43,1.46,.42,ivory)
    box(x,1.332,618.985,.43,2.37,.42,ivory)
    box(x,.33,618.985,.595,.37,.59,edge)
for i in range(5):
    x=-161.17+i*3.08
    for j in range(4):
        if 1<=i<=3 and j==0:continue
        y=.79+3.6*j
        c=red if j==3 and i in [1,2,3] else wood
        width=.809
        for u in [-1,0,1]:
            box(x+u*width,y+1.235,621.903,.068,2.472,.107,c,10)
        for h in [.03,.77,1.57,1.95,2.413]:
            box(x,y+h,621.913,1.7,.053,.099,c,10)
        box(x,y-.045,621.956,1.97,.113,.349,edge)
        for u in [-1,1]:box(x+u*.902,y+1.21,622.05,.106,2.522,.296,ivory)
        if j==3 and i in [1,2,3]:
            box(x,14.308,621.76,2.975,.575,.243,red,10)
            for u in [-1,1]:box(x+u*1.12,12.874,621.861,.575,2.363,.147,red,10)
            for u in [-1,1]:
                box(x+u*.39,12.925,621.82,.043,2.32,.074,red,10)
                for dx in [.91,1.335]:box(x+u*dx,12.948,621.777,.045,2.15,.073,(145,77,58),10)
                for hh in range(6):
                    box(x+u*1.12,11.889+hh*.423,621.77,.46,.046,.058,(149,84,65),10)
                for a in range(8):
                    box(x+u*(.67+.045*a),13.93-.015*a*a*.55,621.796,.082,.23,.105,red,10)
for i in range(20):
    x=-159.32+i*.455
    for h,dx in [(.49,-.102),(.75,.094)]:box(x+dx,11.52+h,620.354,.252,.095,.141,edge)
    box(x,11.983,620.36,.086,.598,.132,edge)
for z,y,a,b,h in [(620.29,15.04,19.2,2.2,.125),(618.23,4.101,11.95,.51,.141)]:
    for j in range(3):
        box(-155,y-.119*j,z+.105*j,a-j*.185,h,b-.09*j,(83,48,38) if j else (66,66,61),10)
    for x in np.arange(-155-a/2+.1,-155+a/2,.269):
        box(x,y-.154,z-b/2+.131,.137,.124,.492,(113,65,47),10)
for x in np.arange(-160.44,-149.55,.28):
    beam((x,4.26,617.96),(x,5.196,622.51),.055,(89,88,83),11)
# 教学北楼朝中轴面的窗洞内缘有侧壁，水平窗台在下方投出短影。
a=np.load(old/'核对建筑.npz')['教学北楼 · 清水砖、镂空女儿墙与楼梯花窗']
centers=set()
for row in a[(a[:,12]==4)&(a[:,0]<73.)]:
    p=row[:9].reshape(3,3)
    low,high=p.min(0),p.max(0)
    if not (1.96<high[1]-low[1]<2.38 and 1.6<high[2]-low[2]<2.5):continue
    a0,b0,c0=low;u,v,w=high
    center=tuple(np.round((low+high)/2,3))
    if center in centers:continue
    centers.add(center)
    x,y,z=center
    for z1 in [c0,w]:box(x-.052,y,z1,.135,v-b0,.062,(63,62,54),9)
    box(x-.114,v+.021,z,.275,.072,w-c0+.134,(151,114,89),7)
    box(x-.161,b0-.061,z,.322,.081,w-c0+.182,(222,212,188))
    for h in [b0+.54,b0+1.061]:box(x-.024,h,z,.068,.034,w-c0,(61,70,69),9)
# 篮板线框与交织的锥形球网
for x,z in [(-171.57,448.36),(-139.26,447.77),(-204.68,447.84)]:
    scale=min((27.2-1.2)/28,(14.5-1.1)/15)
    for j in [-1,1]:
        hoop=x+j*(14-1.575)*scale
        board=x+j*(14-1.2)*scale
        for z1 in [z-.869,z+.869,z-.29,z+.29]:
            outer=abs(z-z1)>.6
            box(board-j*.048,3.91 if outer else 3.71,z1,.033,1.03 if outer else .44,.043,wood,9)
        for h in [3.421,4.394,3.51,3.942]:
            box(board-j*.049,h,z,.036,.045,1.755 if h<3.5 or h>4 else .623,wood,9)
        for u in range(12):
            for d in [-1,1]:
                def point(t):
                    theta=(u+.5*t*d)*pi/6; r=.217-.094*min(1,t*.39)+.012*max(0,t-3.)
                    return (hoop+r*cos(theta),3.46-.102*t,z+r*sin(theta))
                for j1 in range(4):m.tube(point(j1),point(j1+1),.0068,(241,235,214),9,5)
out=m.array()
print('教学北楼窗洞',len(centers),'新增细节',len(out))
np.save('外立面',out)
