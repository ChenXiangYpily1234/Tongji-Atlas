"""Rock pigeon, local +Z forward, +Y up. Dimensions below in millimetres."""
import numpy as np

UP = np.array([0.,1.,0.])

def bird(white):
    triangles = []
    rng = np.random.default_rng(406)
    def add(V,rgb):
        V = np.array(V).reshape(-1,3,3)
        rgb = np.broadcast_to(rgb,(len(V),3))
        triangles.append(np.column_stack((V.reshape(-1,9)*.001,rgb.clip(0,255),np.full(len(V),23))))
    def finish():
        m = np.concatenate(triangles).astype('f')
        triangles.clear()
        return m
    def loft(points,colour):
        """Join successive elliptical or lenticular sections, including ends."""
        a,b = points[:-1],points[1:]
        c,d = np.roll(a,-1,1),np.roll(b,-1,1)
        tone = np.broadcast_to(colour,a.shape).reshape(-1,3)
        add(np.stack((a,c,d),2),tone)
        add(np.stack((a,d,b),2),tone)
        for ring,col in ((points[0,::-1],tone[0]),(points[-1],tone[-1])):
            add(np.stack([np.broadcast_to(ring[0],ring[1:-1].shape),ring[1:-1],ring[2:]],1),col)
    def circle(n):
        t = np.arange(n)*2*np.pi/n
        return np.stack((np.cos(t),np.sin(t)),1)
    def oval(p,size,col,n=10):
        a = np.linspace(-1.408,1.408,n//2+1)
        rr = np.cos(a)[:,None,None]*circle(n)[None]
        z = np.broadcast_to(np.sin(a)[:,None,None],(*rr.shape[:2],1))
        loft(np.concatenate([rr,z],2)*size+p,col)
    def taper(start,end,r0,r1,col):
        d = np.subtract(end,start)
        d = d/np.linalg.norm(d)
        u = np.cross(d,UP)
        u /= np.linalg.norm(u)
        v = np.cross(d,u)
        flutes = circle(5)@np.stack([u,v])
        loft(np.stack([start+r0*flutes,end+r1*flutes]),col)
    def silhouette(rows,n,colour):
        z,y,w,h = np.array(rows).T
        ring = circle(n)
        v = np.zeros((len(z),n,3))
        v[:,:,0] = w[:,None]*ring[:,0]
        v[:,:,1] = h[:,None]*ring[:,1]+y[:,None]
        v[:,:,2] = z[:,None]
        loft(v,colour)
    def feather(start,end,width,col,lift=2,rank=0):
        # A bowed rachis, overlapping asymmetric vanes, and a closed convex
        # cross section. The broad side sits above the next feather's edge.
        a = np.array(start)
        d = np.subtract(end,a)
        right = np.array([d[2],0,-d[0]])
        right /= np.linalg.norm(right)
        if rank==0:
            t = np.array([0,.21,.47,.69,.83,.93,.982,1])
            scale = np.array([.29,.79,1,.97,.85,.66,.35,.081])
            ring = np.array([[1,0],[.115,.87],[0,1.14],[-.102,.81],[-.83,0],[0,.34]])
        else:
            t = np.array([0,.41,.79,.948,1])
            scale = np.array([.36,.93,1,.71,.12])
            ring = np.array([[1,0],[0,1],[-.91,0],[0,.25]])
        bow = np.sin(np.pi*t)[:,None]
        centers = a + t[:,None]*d + bow*(lift*UP-.28*width*right)
        u = width*right + (2.2 if rank==0 else 1.32)*UP
        v = (2.7 if rank==0 else 2.2)*UP
        P = centers[:,None] + scale[:,None,None]*(ring@np.stack([u,v]))[None]
        colors = np.ones((len(t)-1,len(ring),3))*col
        colors[:,0] *= .965
        colors[:,-2:] *= .882
        if rank==0:
            colors[:,1:3] = .61*colors[:,1:3]+.39*np.array([254,247,232])
            if not white and d[2]<-93 and abs(d[0])<54:
                colors[4:6] *= .62
            colors[-1] *= 1.023
        if not white and rank in (1,2):
            colors[2:] *= .45 if rank==1 else .53
        loft(P,colors)
    # Single nape-to-underbill contour keeps the head and breast connected.
    profile = [
        (-105,-1,4,4),(-98,-1,18,11),(-86,-1,28,18),(-71,-2,34,24),(-54,-3,39,30),
        (-36,-4,44,37),(-19,-4,47,41),(0,-3,49,44),(18,-2,50,46),(34,0,49,47),
        (47,2,47,46),(57,4,44,44),(65,7,42,41),(73,11,39,36),(80,17,35,31),
        (86,22,31,27),(91,27,28,24),(96,32,26,23),(101,35,25,23),
        (107,37,25,24),(113,38,25,25),(120,38.5,24,24.5),(127,38,22,22.7),
        (133,37,19,20),(138,36,15,16),(142,35,10,11),(144,34,6,7)]
    throat = np.array([[226,225,217],[244,242,236],[254,252,247],[240,238,231]]) if white else np.array(
             [[186,191,200],[116,121,149],[80,135,120],[105,116,136]])
    bands = [0,.32,.64,1.]
    T = np.column_stack([np.interp(np.linspace(0,1,len(profile)-1),bands,ch) for ch in throat.T])
    body = T[:,None]*rng.uniform(.982,1.02,(len(T),28,1))
    if not white:
        body[11:18] *= np.where(circle(28)[None,:,1:]<.1,[.95,.92,1.05],[.89,1.08,.97])
    silhouette(profile,28,body)
    # Two mandibles, pale cere, nostril, skin around the iris, pupil and glint.
    bill = [195,143,123] if white else [84,81,81]
    silhouette([(137,34,8,5),(145,34,7,4.8),(152,33,5.4,4.1),
                (159,31,4,3.4),(165,28,2.1,2.6),(168,25,.6,.5)],10,bill)
    silhouette([(137,28,7,2.7),(147,28,6,2.1),(157,26.4,4,1.48),(165,25,1.2,.62)],8,
               np.array(bill)*.78)
    for side in [-1,1]:
        oval([3.52*side,36.77,145],[3.92,3.08,6.16],[237,225,210],8)
        oval([5.92*side,36.88,148],[1.27,.89,1.97],[85,66,58],6)
        oval([22.5*side,42.4,122],[2.8,6.1,6.6],[187,147,130] if white else [130,126,135])
        oval([24.2*side,42.4,122],[2.6,5.23,5.62],[100,64,46] if white else [227,127,39])
        oval([25.8*side,42.4,122.7],[1.7,4.41,4.63],[24,21,24])
        oval([27.05*side,44.6,123.5],[.61,.99,.97],[242,242,233],6)
        # Tucked feet, three forward toes and a shorter opposed one.
        ankle = [18*side,-32,-69]
        skin = np.array([168,91,85])
        taper([18*side,-38,-31],ankle,4.6,3.4,skin)
        for j in (-1,0,1,2):
            tip = [side*(18+4.66*j),-29,-98+abs(j)*5] if j<2 else [side*26,-25,-60]
            claw = np.add(tip,[side,-2.5,4 if j==2 else -3])
            taper(ankle,tip,1.85,1.14,skin)
            taper(tip,claw,1.23,.26,[87,69,64])
    for j in range(12):
        x = (j-5.5)/5.5
        shade = np.array([239,237,229] if white else [142,154,172])*rng.uniform(.935,1.035)
        feather([x*21,-4,-71],[x*68,-11+4*x*x,-195+18*x*x],10.65,shade,4.4)
    torso = finish()
    # Far side of the right wing is mirrored with reversed winding for the left.
    # Humerus, elbow and forward carpal edge merge into one lenticular section.
    edge = np.array([
        [26,14,16,17,41],[43,16,19,22,51],[62,19,20,22,51],[85,24,22,18,49],
        [107,28,25,15,46],[133,32,32,13,43],[151,34,41,11,39],[168,34,48,10,37],
        [185,32,51,9,34],[209,29,54,7,26],[226,26,55,5,19],[243,23,55,3,12],
        [254,20,54,1.8,8]])
    P = np.broadcast_to(edge[:,None,:3],(len(edge),16,3)).astype(float).copy()
    P[:,:,1:] += edge[:,None,3:]*circle(16)[None]
    cover = np.array([249,247,241] if white else [206,213,221])
    loft(P,cover)
    tips = np.array([[199,-105],[223,-103],[248,-98],[274,-87],[299,-73],
                     [319,-57],[337,-37],[352,-15],[362,8],[356,31]])
    # Ten secondaries including the inner tertials, then the ten conspicuous primaries.
    for j in range(20):
        if j<10:
            f = j/9
            x0,z0 = 43+113*f, 19+18*f*f
            x1,z1 = 43+132*f, -91-18*f-10*np.sin(np.pi*f)
            y0,y1 = 15+14*f, 1+8*f
            width = 15.7
        else:
            f = (j-10)/9
            x0,z0 = 157+65*f, 29+32*f
            x1,z1 = tips[j-10]
            y0,y1 = 28-4*f, 8-22*f*f
            width = 18.65-4.6*f
        A,B = np.array([x0,y0,z0]),np.array([x1,y1,z1])
        color = np.array([246,244,237] if white else [163,175,193])*rng.uniform(.93,1.013)
        if j>10:
            color *= 1-(.077 if white else .27)*f
        feather(A,B,width,color,4)
        # Graduated, overlapping covert rows. One line underneath cushions
        # the transition from the shoulder to the thin flight feathers.
        for k,(extent,root,raise_y) in enumerate([(.63,10,7),(.392,18,10),(.207,25,12),(.47,6,-8)]):
            tip = A+extent*(B-A)+UP*raise_y
            head = A+np.array([-3,raise_y*.47,root*(1-.56*f if j>=10 else 1)])
            feather(head,tip,width*.76,cover*rng.uniform(.925,1.013),2 if k!=3 else -3,k+1)
    right = finish()
    left = right.copy()
    P = left[:,:9].reshape(-1,3,3)
    P[...,0] *= -1
    P[:] = P[:,::-1].copy()
    return torso,left,right

def build():
    return {f'm{12+i}':v for i,v in enumerate(bird(True)+bird(False))}
