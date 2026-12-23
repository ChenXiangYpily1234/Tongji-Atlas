"""济海三人艇。局部 +X 指向艇首，+Y 为左舷，Z=0 是静水面。"""
from 几何 import *

seats=(1.74,0.,-1.74)
ink=(25,38,51); graphite=(45,56,65)
blue=(14,98,137); teal=(32,167,174); gold=(255,174,37)
orange=(249,83,28); white=(248,244,224); tape=(222,228,199)
shirts=[(22,67,101),(34,108,119),(62,74,109)]
caps=[white,(246,170,54),(51,136,171)]
skin=[(208,145,105),(232,171,134),(189,126,88)]
hip=.139
upper=.305;lower=.313;grip=.354

def loft(x,y,rows,col,n=14,k=11):
    # 各横截面按高度、前后半径、左右半径、前移量给出。
    prev=None
    for z,a,b,u in rows:
        ring=[(x+u+a*cos(j*2*pi/n),y+b*sin(j*2*pi/n),z) for j in range(n)]
        for j in range(n):
            if prev is None:tri((x+u,y,z),ring[j],ring[j-1],col,k)
            else:quad(prev[j-1],prev[j],ring[j],ring[j-1],col,k)
        prev=ring
    for j in range(n):tri((x+u,y,z),ring[j-1],ring[j],col,k)

def oval(x,y,z,a,b,c,col,n=10,k=11):
    loft(x,y,[(z+c*sin(t),a*cos(t),b*cos(t),0.) for t in np.linspace(-1.51,1.51,7)],col,n,k)

def lid(x,y,a,b):
    return Polygon([(x+a*cos(t),y+b*sin(t)) for t in np.arange(40)*pi/20])

def hull():
    # 以水线以下的 V 形龙骨、舭部、白色舷条、甲板封边形成连续船壳。
    profile=[(0,-.141),(.46,-.109),(.76,-.045),(.925,.023),(.994,.081),
             (1,.113),(.995,.133),(.98,.155),(.91,.182)]
    tones=[ink,blue,blue,teal,white,ink,gold,gold]
    xvals=np.linspace(-3.35,3.35,85)
    def beam(x):
        u=abs(x)/3.35
        return .013+.417*(1-u**3.9)**.89
    for s in (-1,1):
        prev=None
        for x in xvals:
            bulge=(abs(x)/3.35)**6
            ring=[(x,s*a*beam(x),z+(.182-z)*.87*bulge) for a,z in profile]
            if prev is not None:
                for j,c in enumerate(tones):
                    q=[prev[j],prev[j+1],ring[j+1],ring[j]]
                    quad(*(q if s>0 else q[::-1]),c,11)
            if x==xvals[0] or x==xvals[-1]:
                for j in range(len(tones)):
                    a,b=ring[j:j+2]
                    tri((x,0,.182),*((a,b) if x*s>0 else (b,a)),gold,11)
            prev=ring
    deck=Polygon([(x,.91*beam(x)) for x in xvals]+[(x,-.91*beam(x)) for x in xvals[::-1]])
    for i,x in enumerate(seats):
        hole=lid(x+.173,0,.553,.284)
        deck=deck-hole
        prism(hole.buffer(.031)-hole,.036,.158,ink,11)
        prism(hole.buffer(.044)-hole.buffer(-.004),.193,.021,graphite,11)
        slab(hole,.034,(34,42,45),11)
        oval(x-.035,0,.086,.216,.207,.056,ink)
        oval(x-.17,0,.189,.062,.203,.113,graphite)
        oval(x,0,hip,.144,.165,.097,ink)
        # 膝盖略向上弯曲，脚伸到前甲板下。
        for s in (-1,1):
            rod((x,s*.083,.138),(x+.4,s*.119,.206),.086,ink,11,12)
            oval(x+.399,s*.119,.207,.085,.083,.084,ink)
            rod((x+.421,s*.11,.195),(x+.822,s*.08,.055),.061,graphite,11,10)
            oval(x+.84,s*.081,.08,.087,.066,.074,ink)
        for s in (-1,1):
            for j in range(3):
                a=x-.53-j*.077
                p=Polygon([(a,s*.09),(a-.047,s*.09),(a+.064,s*.31),(a+.117,s*.31)])
                slab(p.intersection(deck),.186,white if j==0 else blue,11)
    prism(deck,.148,.034,gold,11)
    for x in (-2.66,2.74):
        prism(lid(x,0,.183,.164),.182,.034,ink,11)
        slab(lid(x,0,.147,.129),.221,graphite,11)
        box(x,0,.222,.156,.024,.016,ink,11)
        for side in (-1,1):
            for u in (-.175,.175):
                oval(x+u,.167*side,.19,.029,.029,.018,ink,8)
            rod((x-.175,.167*side,.212),(x+.175,-.167*side,.215),.008,ink,11,5)
    for s in (-1,1):
        rod((s*2.99,0,.184),(s*3.025,0,.257),.016,graphite)
        rod((s*3.025,0,.257),(s*3.19,0,.223),.023,ink)
        rod((s*3.19,0,.223),(s*3.212,0,.182),.016,graphite)
    box(-3.31,0,-.201,.125,.024,.33,ink,9)
    rod((-3.3,0,.11),(-3.29,0,.203),.031,steel)

def torso(i):
    shirt=shirts[i];tan=skin[i];hat=caps[i]
    loft(0,0,[(-.047,.098,.14,0),(.12,.124,.148,0),(.26,.123,.155,.01),
              (.42,.135,.181,.018),(.509,.104,.196,0),(.552,.085,.116,0)],shirt,20)
    # 救生衣前后分层泡棉、两道束带、扣具和反光肩条。
    loft(0,0,[(.092,.143,.177,0),(.126,.166,.19,0),(.34,.179,.207,.006),
              (.432,.159,.195,.013),(.483,.131,.162,.01)],orange,22)
    for z,a,b in [(.157,.178,.199),(.306,.189,.213)]:
        loft(0,0,[(z,a,b,.004),(z+.034,a,b,.004)],ink,22)
        box(a+.007,0,z-.004,.021,.079,.043,graphite,9)
        for side in (-1,1):box(a+.019,side*.027,z+.004,.006,.007,.025,steel,9)
    for side in (-1,1):
        y=.111*side
        # 肩带从后背沿锁骨跨向胸前。按曲面分段铺设反光带。
        route=[(-.125,.325),(-.133,.39),(-.108,.467),(-.085,.525),(-.042,.557),(.018,.562),
               (.077,.542),(.112,.498),(.136,.447),(.144,.42),(.151,.388),(.154,.364),(.154,.332)]
        for j,(x,z) in enumerate(route):
            a,c=route[max(0,j-1)]; b,d=route[min(j+1,len(route)-1)]
            u,v=(c-d)/hypot(d-c,b-a),(b-a)/hypot(d-c,b-a)
            r=[(x+u*h,y+w,z+v*h) for h,w in [(-.024,-.043),(-.024,.043),(.018,.043),(.018,-.043)]]
            if j:
                col=tape if j in (2,9,11) else orange
                for l in range(4):quad(q[l],r[l],r[l-1],q[l-1],col,11)
            q=r
        box(-.101,y,.466,.026,.092,.034,ink,11)
    box(.178,0,.206,.018,.013,.101,ink,11)
    rod((0,0,.49),(.004,0,.624),.063,tan,11,14)
    # 下颌、颧骨、颅顶与耳鼻，朝前的运动眼镜和遮阳帽。
    loft(0,0,[(.581,.045,.043,.048),(.604,.078,.073,.027),
        (.651,.096,.092,.014),(.696,.104,.096,.01),(.746,.103,.093,.004),
        (.789,.077,.081,0),(.811,.047,.052,0)],tan,18)
    hair=(44,37,35)
    oval(-.064,0,.703,.061,.093,.103,hair,14)
    if i==1:oval(-.128,0,.683,.061,.061,.06,hair)
    for s in (-1,1):
        oval(-.002,.094*s,.659,.018,.015,.03,tan,8)
        oval(.107,.047*s,.689,.019,.049,.026,ink,12)
        oval(.113,.048*s,.691,.015,.043,.018,(46,82,102),10,9)
        rod((.091,.079*s,.693),(-.02,.107*s,.685),.006,ink,11,5)
    rod((.115,-.027,.687),(.115,.027,.687),.007,ink,11,5)
    oval(.109,0,.663,.021,.016,.025,tan,9)
    rod((.106,-.021,.628),(.106,.021,.628),.003,(133,72,59),11,5)
    loft(0,0,[(.731,.127,.106,-.006),(.774,.125,.104,-.007),
               (.817,.097,.084,-.015),(.839,.043,.044,-.019)],hat,20)
    oval(.107,0,.731,.097,.101,.011,hat,18)
    oval(-.02,0,.842,.016,.016,.008,shirt,8)
    box(.119,0,.759,.013,.039,.021,shirt,11)

def arm(i,fore):
    if fore:
        oval(0,0,0,.051,.051,.05,skin[i],12)
        loft(0,0,[(-.032,.024,.024,0),(0,.048,.049,0),(.087,.052,.049,.006),
                   (.15,.046,.04,.003),(.261,.031,.031,0),(.309,.028,.028,0)],skin[i],12)
        loft(0,0,[(.237,.037,.037,0),(.262,.035,.035,0)],ink,12)
    else:
        loft(0,0,[(-.057,.029,.029,0),(-.021,.065,.066,0),(.055,.078,.073,0),
             (.127,.071,.068,.004),(.195,.062,.063,.005)],shirts[i],14)
        loft(0,0,[(.162,.068,.069,.004),(.176,.067,.068,.004)],white,14)
        loft(0,0,[(.184,.056,.054,0),(.232,.058,.058,.006),(.305,.048,.048,0)],skin[i],12)

def paddle(i):
    rod((0,-.828,0),(0,.828,0),.0154,ink,11,12)
    rod((0,-.061,0),(0,.061,0),.018,steel,9,10)
    for s in (-1,1):
        # 拳头与拇指同握柄绑定，防止第二只手脱离桨轴。
        oval(-.013,s*grip,0,.052,.054,.045,skin[i],10)
        for j in range(4):
            y=s*(grip+(j-1.5)*.021)
            oval(.023,y,-.004,.022,.012,.032,skin[i],8)
        oval(.02,(grip-.044)*s,.019,.029,.022,.025,skin[i],8)
        for y in (.288,.423,.66):rod((0,s*y,0),(0,s*(y+.016),0),.022,gold,11,10)
        rod((0,s*.683,0),(0,s*.693,0),.039,ink,11,12)
        # 凹面桨叶，局部 Y 轴经过筒柄中心；桨叶长 44 cm。
        rings=[]
        for y,w,r in [(.72,.013,0),(.787,.031,.002),(.89,.071,.012),(.97,.09,.014),(1.048,.094,.015),
                      (1.064,.094,.015),(1.117,.091,.013),(1.149,.072,.012),(1.16,.057,.008)]:
            rings.append([(.006*cos(t)-r*sin(t)**2,s*y,w*sin(t)) for t in np.arange(14)*2*pi/14])
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            col=[ink,blue,blue,teal,white,teal,teal,ink][j]
            for k in range(14):
                pts=[a[k-1],b[k-1],b[k],a[k]]
                quad(*(pts if s>0 else pts[::-1]),col,11)
        for k in range(14):
            a,b=rings[-1][k],rings[-1][k-1]
            tri((0,s*1.16,0),*((a,b) if s>0 else (b,a)),ink,11)
        rod((0,.75*s,0),(.006,1.037*s,0),.009,graphite,11,7)

def build():
    names=[]
    def save(name):
        names.append('泛舟 · '+name)
        finish(names[-1])
    hull();save('艇身与座舱')
    for i,label in enumerate(('前席','中席','后席')):
        torso(i);save(label+' · 躯干')
        for side in ('左','右'):
            arm(i,False);save(label+' · '+side+'上臂')
            arm(i,True);save(label+' · '+side+'前臂')
        paddle(i);save(label+' · 双叶桨')
    return names

def unit(v):
    return v/np.linalg.norm(v)

def transform(p,r):
    a=np.eye(4)
    a[:3,:3]=r;a[:3,3]=p
    return a

def attitude(roll,pitch,yaw):
    a,b=cos(roll),sin(roll)
    c,d=cos(pitch),sin(pitch)
    e,f=cos(yaw),sin(yaw)
    return np.array([[e*c,e*d*b-f*a,e*d*a+f*b],[f*c,f*d*b+e*a,f*d*a-e*b],[-d,c*b,c*a]])

def limb(a,b,side):
    z=unit(b-a);x=unit(np.cross([0,0,side],z));y=np.cross(z,x)
    return transform(a,np.column_stack((x,y,z)))

def matrices(t):
    """秒 → 19 个局部到艇空间的矩阵，世界运动和水位由外部叠加。"""
    phase=t*(2*pi/1.68)
    base=transform([0,0,.009*sin(2*phase-.37)+.007*sin(t*2.27)],
                   attitude(.028*cos(phase-.4),.004*sin(2*phase+.22),.005*sin(phase-.2)))
    out=[base]
    for i,x in enumerate(seats):
        u=phase-i*(2*pi*.05/1.68);a,b=cos(u),sin(u)
        rot=attitude(-.067*a,.111+.066*cos(2*u+.41),.454*b)
        origin=np.array([x,0,hip])
        out.append(base@transform(origin,rot))
        axis=np.array([-.714*b,sqrt(1-(.714*b)**2-(.747*a)**2),-.747*a])
        center=origin+np.array([.344+.023*cos(2*u),.12*a,.456-.02*cos(2*u)])
        for side in (1,-1):
            shoulder=origin+rot@np.array([0.,.19*side,.495])
            palm=center+side*grip*axis
            delta=palm-shoulder
            d=np.linalg.norm(delta);f=delta/d
            # 用肩与握点求两段定长骨骼，肘部朝外下方弯折。
            pole=np.array([-.64,.81*side,-.43])
            q=(upper**2-lower**2+d*d)/(2*d)
            elbow=shoulder+q*f+sqrt(upper**2-q**2)*unit(pole-f*np.dot(pole,f))
            out.extend([base@limb(shoulder,elbow,side),base@limb(elbow,palm,side)])
        front=unit(np.array([1.,0,0])-axis*axis[0])
        out.append(base@transform(center,np.column_stack((front,axis,np.cross(front,axis)))))
    return np.array(out,dtype='f')
