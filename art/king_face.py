"""The elder monarch. Facial landmarks use thousandths of a square."""
from math import sin, cos, exp, pi, radians, degrees, sqrt
from mathutils import Quaternion
import numpy as np
from forge import V, SKIN, HIDE, HORSE, VOID, WOOD, TAU
from soldier import tube
from queen_face import _profile, _portrait, _plain, _sheet
from queen_hair import _lock


def _eye(t):
    lid=np.maximum(0.,1.-t*t)**.72
    tilt=924.42+.31*t-.4*t*t
    return tilt+2.77*lid,tilt-2.03*lid


def _lips(x):
    return 885.45-.59*np.exp(-((x-5)/4.1)**2)-2.45*(x/15.5)**3


def _furrow(x,i):
    return 941.77+4.76*i+.88*np.cos(.262*x-.62*i)-.18*np.sin(.61*x+i)-.0032*x*x


def paint(x,y,iris=(.334,.578,.738)):
    """Unwrap the features at their sculpted positions, with a strip for the irises."""
    z=(y-.215)/.00536+852.
    signed=(x-.5)*100.
    a=abs(signed)
    skin=np.empty((*x.shape,3))
    skin[:]=[.788,.547,.409]
    rng=np.random.default_rng(1257)

    def spot(cx,cz,rx,rz):
        return np.exp(-((a-cx)/rx)**2-((z-cz)/rz)**2)

    def tint(mask,color):
        skin[:]+=np.clip(mask,0.,1.)[:,:,None]*(color-skin)

    def crease(cx,cz,rx,rz,weight):
        tint(weight*spot(cx,cz,rx,rz),[.34,.153,.101])
        tint(.45*weight*spot(cx,cz-.95*rz,rx,rz),[.989,.737,.553])

    # Tanned cheeks, temples, beard roots, wind-burned nose and forehead.
    tint(.61*spot(25,910,11,8),[.851,.432,.319])
    tint(.36*spot(27,914,8,3),[.979,.737,.567])
    tint(.54*spot(36,901,9,15)+.57*spot(19,863,23,8),[.534,.291,.21])
    tint(.26*spot(0,944,32,12),[.924,.697,.524])
    tint(.55*spot(39,939,8,12)+.39*spot(0,965,41,9),[.521,.272,.175])
    tint(.51*spot(26,887,14,16)+.69*spot(6,869,17,10),[.458,.37,.326])
    tint(.82*spot(4,904,10,5),[.775,.366,.276])
    tint(.48*spot(0,917,2.86,10)+.79*spot(0,906.7,2.61,1.55),[1.,.77,.633])
    tint(.54*spot(7,916,3,9)+.49*spot(0,900,9.5,2.5),[.513,.268,.194])
    tint(spot(5.4,900.6+.21*a,2.89,1.02)*1.16,[.253,.098,.069])
    crease(10.32+.75*(901-z),900,1.20,6.8,.49)
    crease(14+.51*(897-z),894,1.28,8.1,.40)
    crease(9.7,905.4,1.13,3.52,.51)
    # Narrow, firm lips over a strong chin cleft.
    line=_lips(a)
    tint(spot(0,line-1.28,15.5,2.97),[.689,.354,.282])
    tint(.52*spot(0,line-1.9,9.5,1.13),[.907,.547,.396])
    tint(1.36*spot(0,line,15.8,.76),[.259,.073,.051])
    tint(.64*spot(13.4,883.4,3.97,2.4),[.314,.148,.102])
    tint(.58*spot(0,878.96,10.4,2.27),[.431,.219,.159])
    # Deep-set sockets, lowered lids, tear troughs and crow's feet.
    u=(a-18.2)/8.5
    top,bottom=_eye(u)
    tint(.52*spot(18,925,15,7)+.6*spot(9,923,3,5),[.464,.251,.187])
    tint(.27*spot(21,929,8,4)+.66*spot(26,925,3.3,3.5),[.369,.189,.142])
    crease(17.6,top+1.93,8.98,.53,.75)
    crease(19,bottom-.32,7.84,.57,.72)
    crease(18,bottom-2.04,7.48,.61,.53)
    crease(18,916.19+9.4*(u-.1)**2,7.2,.73,.48)
    tint(.38*spot(19,919,8,1.86),[.948,.711,.584])
    tint(.6*spot(19,933.4,14,3.8),[.409,.244,.171])
    for i in range(4):
        crease(30+i*.56,924.75+(.47-.41*i)*(a-25)+.43*np.cos(.5*a+1.5*i),4.58,.41,.58-.064*i)
    # Compression lines around the brows are steeper than the forehead seams.
    for i in range(4):
        crease(7.+i*1.8,_furrow(a,i)+.23*np.sin(.142*signed+.51*i),17.9,.56,.48-.047*i)
    crease(2.7+.025*(z-935)**2,935.6,.64,5.42,.72)
    crease(6.9+.15*(z-935),936.2,.64,4.7,.54)
    crease(0,930.4+.11*a,4.47,.73,.46)
    # Slight sun spots on the high planes of the cheeks and forehead.
    for _ in range(126):
        cx=rng.uniform(-36,36)
        cz=rng.normal(910.6,4.4) if rng.random()<.72 else rng.normal(947,5.7)
        r=rng.uniform(.17,.75)
        tint(.22*np.exp(-((signed-cx)**2+(z-cz)**2)/(r*r)),[.42,.218,.117])
    dx,dz=(x-.5)*20.6,(y-.106)*49.7
    eye=(y<.2)&(x>.055)&(x<.945)
    rad=np.hypot(dx,dz)
    shade=np.clip(.638+.29*np.exp(-(dx/6)**2)-.09*dz,.41,1.)
    tint(eye,shade[:,:,None]*[.936,.905,.823])
    rays=np.sin(np.arctan2(dz,dx)*45.+.94*rad)
    tone=(.94+.19*rays-.153*dz-.35*np.exp(-((rad-3.42)/.54)**2))[:,:,None]
    tint(eye*(rad<3.68),[.051,.083,.105])
    tint(eye*(rad<3.31),tone*iris)
    tint(eye*(rad<1.81),[.025,.029,.031])
    tint(eye*(np.hypot(dx-1.06,dz-.88)<.51),[.944,.983,1.])
    return np.clip(skin*(1+rng.normal(0,.026,x.shape))[:,:,None],0.,1.)


# Height, half-width, facial plane and occiput. The boxier jaw, angled
# cheekbone, sunken temple and long convex nose establish the side portrait.
_PROFILE=[
    (857,4,47,41),(859,15,51,31),(863,23,54,17),
    (867,28,54,5),(871,32.5,52,-7),(876,36,51.7,-13),
    (881,38.6,52.8,-21),(887,40.1,53.1,-28),(893,41.8,53.3,-34),
    (900,43,54,-37),(912,45,53,-44),(918,45.3,52,-46),
    (925,45,51,-47),(931,45.5,51.9,-47),(937,46,53,-47),
    (942,46,52.9,-46.7),(950,45,52,-46),(961,43,50,-43),
    (971,40,45,-39),(980,34,36,-31),(989,22,22,-18),(993,1,1,-1)]
_NOSE=[
    (896,0,6),(898,.75,5.8),(899,2.59,4.9),(900,8.77,4.75),
    (901,15.7,4.87),(902.7,19.47,5.55),(905,20.35,5.93),(908,18.9,5.44),
    (915,15.3,4.89),(919,13.5,4.7),(925,7.32,5.03),(930,3.06,6.1),(939,0,5)]


def _orb(u,z):
    return 49.16-2.51*u-2.4*u*u-.044*(z-925)**2


def _surface(x,z,rx,front,back):
    def g(cx,cz,dx,dz):
        return exp(-((x-cx)/dx)**2-((z-cz)/dz)**2)
    mid=.5*(front+back)
    y=mid+(front-mid)*sqrt(max(0.,1.-(x/rx)**2))
    y+=4.87*g(26,913.8,10,7.84)+1.76*g(22,907,10,8)
    y+=4.11*g(16,933.7,13,4.34)+2.49*g(4.1,933,6,5.6)
    y-=3.13*g(38,927,6.6,9.4)+1.92*g(25,896,8,10)
    y+=2.02*g(11,890,7,8)+1.22*g(2.7,894,1.69,6)
    y-=.73*g(0,895,1.7,4)+1.04*g(15,884,2.66,3.7)
    y+=3.29*g(10,870,9,5.6)-1.21*g(0,879.4,11,1.69)
    line=_lips(x)
    y+=2.81*g(0,line+1.9,12,2.1)+3.64*g(0,line-2.06,12,2.24)-.61*g(0,line,12,.72)
    height,radius=_profile(z,_NOSE)
    y+=height*exp(-(x/radius)**2)+7.39*g(7.41,904.4,3.21,3.1)
    y-=1.27*g(5,901.5,1.93,1.41)+1.17*g(10.2,904,1.1,3)
    y-=1.11*g(11+.66*(901-z),896,1.82,8)
    y-=.97*g(2.7+.025*(z-935)**2,935.6,1.36,5.42)
    if 937<z<962:
        y-=sum(.49*g(8.,_furrow(x,i),17.9,1.) for i in range(4))
    u=(x-18.2)/8.5
    y+=1.26*g(18.9,919.1,7.7,2.1)-.73*g(19,916.19+9.4*(u-.1)**2,7.2,1.05)
    if abs(u)<1.5 and abs(z-925)<11.:
        upper,lower=_eye(u)
        fold=max(lower-z,z-upper)
        lid=_orb(u,z)+min(.94,max(-1.14,fold*.87+.16))+.32*exp(-((u-1.)/.24)**2)
        blend=exp(-max(0.,abs(u)-.96)**2/.093-max(0.,fold-1.44)**2/6.6)
        y+=blend*(lid-y)
    return y


def _skull(p):
    # Extra edge loops for the lips and nostrils. Parameterise the front
    # separately from the back so the portrait never projects onto the neck.
    rows=[]
    levels=[857,858.5,860.7,863.3,866,870,874,877,879,880.5,882,883,884,885,886,887,
            888,889,891,893,895,897,898,899,900,901,902,903,904,905,906,907.5,909,911,
            913,915,916.3,917.5,919,920,921.3,922.5,923.7,925,926.3,927.4,928.5,929.6,
            931,932.5,934,935.5,937,*range(939,960),961,965,970,975,980,984,987,990,992,993]
    for z in levels:
        rx,f,b=_profile(z,_PROFILE)
        row=[]
        for k in range(73):
            # Uniform sampling around the lips with gradually widening quads out to the ears.
            t=1-k/36.
            x=rx*(.89*t+.37*t**3-.26*t**7)
            y=_surface(abs(x),z,rx,f,b)
            row.append(V((x,y,z))*.001)
        for k in range(1,17):
            rad=pi*k/17.
            row.append(V((-rx*cos(rad),(f+b)/2-(f-b)/2*sin(rad),z))*.001)
        rows.append(row)
    base=len(p.verts)
    count=len(rows[0])
    p.verts.extend(v for row in rows for v in row)
    p.face(list(range(base+count-1,base-1,-1)),SKIN,False,_plain)
    for i in range(len(rows)-1):
        for k in range(count):
            a=base+k
            b=base+(k+1)%count
            p.face([a,b,b+count,a+count],SKIN,True,_portrait if k<72 else _plain)
        base+=count
    p.face(list(range(base,base+count)),SKIN,False,_plain)


def blink(s,angle):
    """Euler degrees about the two canthi, from neutral to -32 degrees closed."""
    return tuple(map(degrees,Quaternion((.953,-s*.304,0),radians(angle*.784)).to_euler()))


def _eyes(p,lid,s):
    # Sclera and iris are one continuous patch. The eyelid and the lash line
    # follow the cornea, rolling beneath the brow ridge when the eye opens.
    count=24
    samples=[.995*(2*i/count-1) for i in range(count+1)]
    def point(u,z,depth=0):
        return V((s*(18.2+8.5*u),_orb(u,z)+depth,z))*.001
    def eye_uv(pt):
        return .5+(abs(pt.x)*1000-18.07)/20.6,.106+(pt.z*1000-924.68)/49.7
    rows=[]
    for k in range(9):
        row=[]
        for u in samples:
            a,b=_eye(u)
            row.append(point(u,b+(a-b)*k/8,.145))
        rows.append(row)
    _sheet(p,rows,s,SKIN,eye_uv)
    rows=[]
    for h,depth in [(0,.39),(.6,.71),(1.6,.91),(2.4,.56),(3.7,.6),
                    (4.8,.7),(6.2,.78),(7.7,.73),(9.4,.22),(10.5,-.9)]:
        row=[]
        for u in [-1.22,-1.11]+samples+[1.11,1.22]:
            a,_=_eye(u)
            row.append(point(u,a+h,depth-.42*abs(u)**10))
        rows.append(row)
    def eyelid_uv(pt):
        u,v=_portrait(pt)
        return u,.215+(79.+.61*(pt.z*1000-932))*.00536
    _sheet(lid,rows,s,SKIN,eyelid_uv)
    lash=[]
    for k in range(4):
        row=[]
        for u in samples:
            a,b=_eye(u)
            thickness=(.49+.14*u)*(1-u**6)
            row.append(point(u,a+(k/3-.4)*thickness,.54+.45*k/3-.64*u**8))
        lash.append(row)
    _sheet(lid,lash,s,HIDE)
    tube(lid,VOID,lash[1][3:-2],.00016,5)


def _brow(p,s):
    """A brushed silver arch tapering into individual lifted hairs."""
    def brow(t,h,extra=0):
        x=5.61+27.16*t
        w=(3.59+1.18*sin(pi*t))*(1-t**2.24)*min(1.,.31+9*t)
        z=932.57+3.03*sin(pi*(t-.121))+.56*t-2.41*t**5+h*w
        y=_surface(x,z,*_profile(z,_PROFILE))+.39+extra
        return V((s*x,y,z))*.001
    _sheet(p,[[brow(i/20,v) for i in range(20)] for v in [-.48,0,.55]],s,HORSE)
    for i in range(29):
        t=.029*i
        a=.028+.106*t
        roots=[]
        for k,w in [(0,.47),(.48,.63),(1,.1)]:
            c=brow(t+k*a,k-.38+.17*sin(i*8),.18+.63*k)*1000
            roots.append((*c,w*(1-.31*t)))
        _lock(p,roots,i+3*s,.88,5,1)


def _ear(p,s):
    # Outer rim and folded antihelix over an elongated lobe.
    start=len(p.uvs)
    p.ball(SKIN,(s*.044,.001,.910),(.0076,.0102,.0193),(15,s*11,0),14,9)
    rim=[]
    for k in range(14):
        t=TAU*k/14.
        rim.append((.0477*s+.0011*s*cos(t),.0015+.0081*sin(t)-.004*cos(t),.910+.0168*cos(t)))
    tube(p,SKIN,rim,.00167,6,True)
    tube(p,SKIN,[(.0505*s,-.003,.922),(.051*s,-.003,.913),(.050*s,0,.909),
                 (.0495*s,.004,.907)],.0011)
    p.ball(SKIN,(s*.047,.008,.909),(.003,.003,.005),n=8,m=5)
    for k in range(start,len(p.uvs)):
        u,v=p.uvs[k]
        p.uvs[k]=((SKIN%4+.021+(4*u-SKIN%4)*.014)/4,
                  (SKIN//4+.032+(4*v-SKIN//4)*.13)/4)


def _beard(p,moving):
    """A dense undercoat, broad S-curves and a few light flyaways following each lock."""
    # The shadowed fill is recessed from the visible locks along the chin.
    moving.loft(HORSE,[(.779,.007,.005,0,.119),(.790,.018,.012,0,.108),(.810,.026,.017,0,.090),
                       (.828,.030,.019,0,.066),(.849,.036,.022,0,.045),(.865,.040,.025,0,.034),
                       (.873,.041,.024,0,.033),(.880,.035,.014,0,.031)],24)
    # The cheek fringe grows outward from the skin, with silver-grey roots
    # shadowing the larger curls where they wrap underneath the jaw.
    rows=[[] for _ in range(6)]
    for k in range(-30,31):
        u=k/30.
        t=abs(u)
        x=42*sin(1.31*u)
        z=881.71+26*t**1.58+.82*sin(k*1.34)+.38*sin(k*2.36)
        y=_surface(abs(x),z,*_profile(z,_PROFILE))
        for row,(dx,depth,h) in zip(rows,[(1,y-.92,z),(1.02,y+1.28,z-1.94),
                (1.05,y+4.71,z-5.35),(1.1,60-30*t**1.86,871+17*t*t),
                (1.11,63-21*t**1.7,861+16*t*t),(1.08,57-20*t*t,854+13*t*t)]):
            row.append(V((dx*x,depth+.43*sin(k*2.25),h))*.001)
    _sheet(p,rows,-1,WOOD,lambda pt:(.5+pt.x*9,.22+(pt.z-.857)*12))
    for i in range(-14,15):
        u=i/14.
        a=1.27*u
        t=abs(u)
        wave=sin(1.97*i)
        z=882+22*t**1.39+1.77*wave
        x=42*sin(a)
        y=_surface(abs(x),z,*_profile(z,_PROFILE))
        path=[(x,y-2.54,z,.36),
              (x*1.04,y+.97,z-4.28,2.19),
              (x*1.13,57-25*t**1.56,869+18*t*t,3.84),
              (x*1.12+2.32*wave,60-19*t*t,857+15*t*t,4.41),
              (x*1.08+wave,67-15*t*t,844+7*t*t,.17)]
        _lock(p,path,73+i,.91,6,2)
    # A wash of short silver hairs at the sideburns joins the swept scalp.
    for s in (-1,1):
        for i in range(4):
            path=[(43-i*1.8,12+i*3,933-3*i,2.1),(44-i,15+3*i,919-3*i,3.9),
                  (44-2*i,20+4*i,905-4*i,4.7),(43-2*i,26+4*i,896-4*i,5.2),
                  (41-2*i,33+3*i,877-2*i,4.7),(38-i*2,44+i*4,861-i*2,.22)]
            _lock(p,[(s*x,y,z,w) for x,y,z,w in path],18*s+i,.87,7)
        # Brush the moustache sideways from the philtrum, leaving the
        # center of the mouth readable beneath a pair of descending ends.
        for i in range(4):
            path=[(1.21+i*.28,52,899-i*1.73,.55),(2.83,58+i,896-i*1.55,2.06),
                  (8,62+.93*i,894-i*1.76,2.83),(16,61+1.68*i,891-1.52*i,3.56),
                  (23,61+1.91*i,884-1.61*i,4.52),(25-i,64+2*i,873,4.83),
                  (24-1.31*i,66+2.4*i,863,3.53),(19-i,70+i*2,854+1.03*i,2.6),
                  (21-1.8*i,75+1.7*i,846+i*.92,.18)]
            _lock(p,[(s*x,y,z,w) for x,y,z,w in path],42*s+i,.83,7)
            _lock(p,[(s*(x+.8),y+w*.96,z+.59*sin(j*2+i),min(.52,w*.44))
                     for j,(x,y,z,w) in enumerate(path)],29*s+i,.8,5)
    # Alternating long and short locks turn over the front of the gorget.
    for i in range(-8,9):
        u=i/8.
        f=abs(u)
        a=1.43*u
        wave=sin(2.8*i+.3)
        off=3.1*sin(1.53*i)
        path=[
            (40*sin(a),44*cos(a)+4,876+29*f**1.53,.91),
            (44*sin(a)+.3*off,55-37*f**1.59,869+24*f**1.61,6.28),
            (45*sin(a)+off,60-29*f**1.68,858+16*f+wave,7.83),
            (43*sin(a)+1.3*off,66-24*f**1.67,846+10*f,7.52),
            (41*sin(a)-2*wave,75-20*f**1.85,835+7*f,7.31),
            (37*sin(a)-off,91-22*f**1.5,822+6*f+wave,7.04),
            (32*sin(a)+off,105-17*f**2,805+7*f+2*wave,6.41),
            (27*sin(a)+off*1.12,117-17*f**2,791+12*f+wave,5.85),
            (21*sin(a)-.6*off,123-17*f**2,778+21*f+2*wave,4.1),
            (14*sin(a)-1.3*off,122-17*f**2,768+27*f+3*wave,.21)]
        _lock(moving,path,52+i,.89,8)
        for j in (-1,1):
            wisp=[]
            for k,(x,y,z,w) in enumerate(path):
                b=.83*a+.49*j+.21*sin(1.94*k+i)
                r=w*(.94+.19*sin(.87*k+1.28*i))
                wisp.append((x+r*sin(b),y+r*cos(b),z+.37*j*w,min(.78,.43*w)))
            _lock(moving,wisp,87+i*2+j,.72,5,1)
    # Shorter locks over the breast and at the central cleft of the chin.
    for i in range(-4,5):
        u=i/4.
        wave=sin(i*1.8+.31)
        off=3.1*sin(1.53*i+1.37)
        path=[(28*u,49-18*u*u,879+9*u*u,.49),
              (32*u+off*.43,60-14*u*u,871+7*u*u,4.3),
              (35*u+off*.9,65-11*u*u,861+5*u*u,5.19),
              (34*u+off*.56,69-8*u*u,851+5*u*u,4.94),
              (31*u-off*.67,79-8*u*u,839+6*u*u,5.14),
              (28*u-off,94-10*u*u,826+6*u*u,4.38),
              (25*u+off*.2,105-11*u*u,814+6*u*u+3*wave,3.16),
              (19*u+off*1.2,111-9*u*u,807+7*u*u+3*wave,.17)]
        _lock(moving,path,48+i,.82,7)
        _lock(moving,[(x+.54*w,y+.69*w,z+wave,min(.67,.39*w))
                       for x,y,z,w in path],74+i,.76,5,1)


def portrait(p,joint):
    """The male head, neck and articulated eyelids shared with the bishop."""
    _skull(p)
    rows=[]
    for z,w,r,y in [(810,41,39,6),(826,38,35,7),(844,32,29,6),
                    (860,30,29,5),(873,32,31,6),(885,35,33,7),(890,36,31,9)]:
        ring=[]
        for i in range(30):
            t=TAU*i/30
            muscle=1.86*exp(-((abs(cos(t))-.71+(z-844)*.006)/.14)**2)
            ring.append((.001*(w+muscle)*cos(t),.001*(y+(r+muscle)*sin(t)),z*.001))
        rows.append(ring)
    p.rings(rows,SKIN,True,True,_plain)
    for s,name in [(-1,'Left'),(1,'Right')]:
        _ear(p,s)
        lid=joint(('lid',s),name+'Eyelid',(s*.0182,.0378,.925),'head')
        _eyes(p,lid,s)
        _brow(p,s)


def build(p,joint):
    portrait(p,joint)
    _beard(p,joint('beard','RoyalBeard',p.pivot,'head'))
