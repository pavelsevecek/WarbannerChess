"""Sculpted portrait, eyelids and miniature enamel drops. Work in thousandths of a square."""
from math import sin, cos, exp, pi, radians, degrees, sqrt
from mathutils import Quaternion
import numpy as np
from forge import V, SKIN, HIDE, HORSE, VOID, GOLD, TRIM, FELT, GEM, TAU
from soldier import tube


def _mouth(x):
    a=np.abs(x)
    line=886.5-.86*np.exp(-((a-4.3)/3)**2)+.18*np.exp(-((a-10)/1.4)**2)
    width=np.maximum(0.,1.-(a/12.8)**2)
    return (line,line+(3.45+1.54*np.exp(-((a-3.7)/2.5)**2))*width,
            line-4.48*width**1.36)


def _eye(t):
    height=np.maximum(0.,1.-t*t)**.72
    tilt=924.45+.76*t
    return tilt+3.22*height,tilt-2.13*height


def paint(x,y):
    """The upper field is the skin unwrap. Reserve the lower strip for the irises."""
    z=(y-.215)/.00536+852
    a=abs(x-.5)*100
    skin=np.empty((*x.shape,3))
    skin[:]=[.831,.617,.482]

    def spot(cx,cz,rx,rz):
        return np.exp(-((a-cx)/rx)**2-((z-cz)/rz)**2)

    def tint(mask,color):
        skin[:]+=np.clip(mask,0.,1.)[:,:,None]*(color-skin)

    # Cheeks, the reflected light along the cheekbone and shadow under the jaw.
    tint(.6*spot(25,909,15,10),[.882,.509,.419])
    tint(.26*spot(26,914,8,3),[.971,.753,.579])
    tint(.39*spot(31,891,8,13)+.37*spot(19,863,23,8),[.659,.37,.27])
    tint(.22*spot(0,868,10,6)+.31*spot(0,943,32,10),[.96,.77,.597])
    tint(.45*spot(37,935,6,22)+.32*spot(0,964,41,9),[.592,.329,.208])
    # Bridge, alae, inset nostrils and the shadow between nose and philtrum.
    tint(.66*spot(4.5,906.5,8,3),[.794,.437,.336])
    tint(.42*spot(0,917,2.6,8)+.68*spot(0,909.2,2.1,1.6),[1.,.785,.627])
    tint(.31*spot(7,917,3,9)+.32*spot(0,901,8.5,2.5),[.513,.276,.203])
    tint(spot(4.53,903.1+.16*a,2.17,.86)*1.04,[.285,.114,.086])
    tint(.39*spot(0,895.6,2,5),[.643,.312,.256])
    tint(.29*spot(2.25,895.8,1.25,4),[.99,.753,.531])
    # The lips have a softer vermilion border than the contact between them.
    line,top,bottom=_mouth(a)
    contour=np.minimum(1.,np.maximum(0.,(13-a)*1.18))
    lips=np.clip(1.17+np.minimum(top-z,z-bottom)*1.08,0.,1.)*contour
    tint(lips,[.702,.313,.301])
    tint(lips*spot(0,line-2.2,11,1.91),[.833,.395,.35])
    tint(.5*spot(0,line+1.3,9,1.31),[.51,.162,.134])
    tint(.94*spot(0,line,12,.68)*contour,[.245,.061,.051])
    tint(.63*spot(12,886.3,1.47,1.24),[.439,.161,.116])
    tint(.35*spot(0,879.5,9,1.72),[.457,.238,.18])
    tint(.31*spot(4,883.1,2.6,.58),[1.,.73,.564])
    # Brown underpainting on the mobile lid, orbital shadows and eyebrow bed.
    u=(a-17.6)/8.5
    upper,lower=_eye(u)
    tint(.41*spot(18,925,14,7)+.37*spot(9,924,3,5),[.51,.269,.182])
    tint(.42*spot(21,929,8,4)+.72*spot(26,925.5,3.3,3.5),[.398,.198,.154])
    tint(.42*spot(18,upper+2.64,8.98,.62),[.39,.159,.107])
    tint(.6*spot(20,lower-.21,8,.52),[.276,.104,.085])
    tint(.28*spot(17,917.5,8,2),[.922,.756,.632])
    tint(.35*spot(18,933,8,1.52),[.925,.76,.62])
    tint(.25*spot(19,936.7,12,2),[.41,.217,.137])
    # Faint sun freckles and uneven pigmentation across the bridge of the nose.
    rng=np.random.default_rng(1192)
    for _ in range(85):
        cx=rng.uniform(-29,29)
        cz=rng.normal(912.2,2.57)
        r=rng.uniform(.12,.55)
        tint(.16*np.exp(-(((x-.5)*100-cx)**2+(z-cz)**2)/(r*r)),[.441,.204,.113])
    # Upper edge of the iris in the shadow of the lashes, limbal ring and pupil.
    dx,dz=(x-.5)*20.6,(y-.106)*49.7
    eye=(y<.2)&(x>.055)&(x<.945)
    rad=np.hypot(dx,dz)
    shade=np.clip(.68+.26*np.exp(-(dx/6)**2)-.07*dz,.4,1.)
    tint(eye,shade[:,:,None]*[.967,.910,.819])
    rays=np.sin(np.arctan2(dz,dx)*38.+.82*rad)
    tone=(.86+.13*rays-.16*dz-.29*np.exp(-((rad-3.44)/.46)**2))[:,:,None]
    tint(eye*(rad<3.74),[.056,.084,.091])
    tint(eye*(rad<3.39),tone*[.162,.403,.473])
    tint(eye*(rad<1.85),[.025,.02,.021])
    tint(eye*(np.hypot(dx-1.14,dz-1.04)<.48),[.907,.952,1.])
    return np.clip(skin*(1+rng.normal(0,.017,x.shape))[:,:,None],0.,1.)


# z, half-width, face plane, occiput. The jaw slopes upward towards the ear.
_PROFILE=[
    (858.5,3,46,41),(860.5,10,50.1,33),(863,16,52,19),
    (867,21.7,52.2,6),(871,26.3,51.1,-4),(876,30.2,51,-11),
    (881,33.1,51.6,-19),(887,36,52,-27),(893,38.55,52.55,-31),
    (900,41,53,-36),(911,42.8,52.6,-42.3),(918,43.3,51.5,-45),
    (925,43,50.7,-46),(931,43.2,51,-46),(937,43.8,52,-46),
    (942,44,52,-45.7),(950,43,52,-45),(961,41,51,-42),
    (971,38,46,-38),(980,32,36,-31),(989,21,22,-18),(993,1,1,-1)]
_NOSE=[
    (899,0,5),(901,.34,4),(903,3.4,3.4),(905,10.7,4.2),
    (907.5,15.5,5),(910,14.6,4.94),(914,11.4,4.34),
    (920,8.9,4.17),(925,5.82,4.2),(931,2.4,5.8),(939,0,5)]


def _profile(z,rows):
    """Hermite interpolation keeps the silhouette and nose smooth across landmarks."""
    if z<=rows[0][0]:
        return rows[0][1:]
    if z>=rows[-1][0]:
        return rows[-1][1:]
    i=next(i for i in range(len(rows)-1) if rows[i+1][0]>=z)
    a,b,c,d=rows[max(i-1,0)],rows[i],rows[i+1],rows[min(i+2,len(rows)-1)]
    diff=c[0]-b[0]
    t=(z-b[0])/diff
    def value(k):
        v0,v1=b[k],c[k]
        m0=(c[k]-a[k])*diff/(c[0]-a[0])
        m1=(d[k]-b[k])*diff/(d[0]-b[0])
        return v0+(v1-v0)*t*t*(3-2*t)+t*(1-t)*(m0*(1-t)-m1*t)
    return tuple(value(k) for k in range(1,len(b)))


def _orb(u,z):
    return 50.49-2.71*u-2.2*u*u-.045*(z-925)**2


def _surface(x,z,rx,front,back):
    """Malar, orbital and nasal planes share one continuous surface."""
    def g(cx,cz,dx,dz):
        return exp(-((x-cx)/dx)**2-((z-cz)/dz)**2)
    k=max(0.,1.-(x/rx)**2)
    mid=.5*(front+back)
    y=mid+(front-mid)*sqrt(k)
    y+=3.32*g(24,912,10,10)+1.3*g(22,900,10,9)
    y+=1.65*g(17,935,12,4.1)+1.46*g(0,933,8,5.4)
    y-=1.58*g(34,927,5.7,8.9)+1.22*g(21,893,7,12)
    y+=1.42*g(10,892,6,8)+.79*g(2.3,895,1.43,5)
    y-=.73*g(0,895,1.7,4)+.82*g(13,886,2.1,2.5)
    y+=2.44*g(8,870,8,5.6)-.67*g(0,879.4,9,1.66)
    line,_,_=_mouth(x)
    y+=3.36*g(0,line+1.91,10,2.34)+3.39*g(0,line-2.13,10,2.02)-.37*g(0,line,8,.46)
    height,radius=_profile(z,_NOSE)
    y+=height*exp(-(x/radius)**2)+5.63*g(6.21,906,3.09,3.1)
    y-=.96*g(4.27,903.8,2.25,1.26)+.42*g(9.1,905,1.23,3)
    u=(x-17.6)/8.5
    if abs(u)<1.50 and abs(z-925)<11.:
        upper,lower=_eye(u)
        fold=max(lower-z,z-upper)
        lid=_orb(u,z)+min(.91,max(-1.15,fold*.81+.16))+.39*exp(-((u-1.)/.24)**2)
        blend=exp(-max(0.,abs(u)-.96)**2/.088-max(0.,fold-1.95)**2/6.6)
        y+=blend*(lid-y)
    return y


def _portrait(pt):
    return .5+pt.x*10,.215+(pt.z*1000-852)*.00536


def _plain(pt):
    return .027+pt.x*.16,.117+(pt.z-.90)*.87


def _skull(p):
    # Extra edge loops for the lips and nostrils. Parameterise the front
    # separately from the back so the portrait never projects onto the neck.
    rows=[]
    levels=[858.5,859.2,860.7,862.3,864.4,867,870,873,875,877,879,880.5,882,883,884,885,
            886,886.7,887.5,888.5,889.5,891,893,895,897,899,900.5,902,903,904,905,906,
            907,908,909,910,912,914,916,918,920,921.3,922.5,923.7,925,926.3,927.4,928.5,
            929.6,931,932.5,934.5,936.5,939,942,945,950,955,960,965,970,975,980,984,987,990,992,993]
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


def _sheet(p,rows,s,mat,uv=None):
    start=len(p.verts)
    width=len(rows[0])
    p.verts.extend(pt for row in rows for pt in row)
    for i in range(len(rows)-1):
        for k in range(width-1):
            a=start+i*width+k
            face=[a,a+width,a+width+1,a+1]
            p.face(face if s==1 else face[::-1],mat,True,uv)


def blink(s,angle):
    """Euler degrees about the two canthi, from neutral to -32 degrees closed."""
    return tuple(map(degrees,Quaternion((.953,-s*.304,0),radians(angle*.866)).to_euler()))


def _eyes(p,lid,s):
    # Sclera and iris are one continuous patch. The eyelid and the lash line
    # follow the cornea, rolling beneath the brow ridge when the eye opens.
    count=24
    samples=[.995*(2*i/count-1) for i in range(count+1)]
    def point(u,z,depth=0):
        return V((s*(17.6+8.5*u),_orb(u,z)+depth,z))*.001
    def eye_uv(pt):
        return .5+(abs(pt.x)*1000-17.49)/20.6,.106+(pt.z*1000-925.1)/49.7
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
            thickness=(.71+.22*u)*(1-u**6)
            row.append(point(u,a+(k/3-.4)*thickness,.54+.45*k/3-.64*u**8))
        lash.append(row)
    _sheet(lid,lash,s,HIDE)
    tube(lid,VOID,lash[1][3:-2],.00021,5)
    for i in range(8):
        u=.06+.099*i
        h=_eye(u)[0]
        _sheet(lid,[[point(u-.024,h,.64),point(u+.02,h,.64)],
                    [point(u+.055,h+.44,1.34),point(u+.077,h+.5,1.32)]],s,VOID)
    # A tapered arc of dark blond eyebrow hairs follows the orbital rim.
    def brow(t,v):
        x=7.46+23.42*t
        thickness=(1.95+1.08*sin(pi*t))*(1-t**2.33)*min(1.,.21+14*t)
        z=934.48+2.79*sin(pi*(t-.085))+.88*t-1.32*t**6+v*thickness
        y=_surface(x,z,*_profile(z,_PROFILE))+.42
        return V((s*x,y,z))*.001
    _sheet(p,[[brow(i/20,v) for i in range(20)] for v in [-.44,0,.48]],s,HORSE)
    for i in range(22):
        t=i*.042
        a=.025+.04*t
        start=brow(t,-.47)
        end=brow(t+a,.46)
        offset=V((0,.00013,0))
        _sheet(p,[[start+offset,brow(t+.011,-.44)+offset],[end+offset,brow(t+a+.004,.44)+offset]],
               s,HIDE)


def _ears(p,s):
    # Helix, tragus, conchal shadow and earlobe. A small drop hangs clear of the jaw.
    start=len(p.faces)
    p.ball(SKIN,(s*.042,.001,.912),(.0067,.0098,.0168),(16,s*9,0),14,9)
    rim=[]
    for k in range(14):
        t=TAU*k/14.
        rim.append((.0455*s+.00094*s*cos(t),.0015+.0077*sin(t)-.0037*cos(t),.912+.0146*cos(t)))
    tube(p,SKIN,rim,.00147,6,True)
    tube(p,SKIN,[(.0475*s,-.003,.921),(.048*s,-.003,.913),(.047*s,0,.91),
                 (.0465*s,.004,.908)],.00102)
    p.ball(SKIN,(s*.045,.007,.91),(.003,.003,.0047),n=8,m=5)
    # These small surfaces use a reserved neutral area of the portrait field.
    ix=len(p.uvs)-sum(len(f) for f in p.faces[start:])
    for k in range(ix,len(p.uvs)):
        u,v=p.uvs[k]
        p.uvs[k]=((SKIN%4+.021+(4*u-SKIN%4)*.014)/4,
                  (SKIN//4+.032+(4*v-SKIN//4)*.13)/4)
    p.rod(GOLD,(s*.043,.004,.901),(.049*s,.004,.901),.0021,n=10)
    p.ball(FELT,(s*.049,.004,.901),(.00143,.00152,.00151),n=8,m=5)
    p.rod(GOLD,(s*.047,.004,.9),(s*.047,.004,.893),.00079,n=6)
    p.loft(TRIM,[(.886,.0006,.0006,s*.047,.004),(.89,.0029,.0029,s*.047,.004),
                (.894,.001,.001,s*.047,.004)],10,smooth=False)
    p.ball(GEM,(s*.047,.005,.89),(.00258,.00265,.00347),n=8,m=5)


def build(p,joint):
    _skull(p)
    rows=[]
    for z,w,r,y in [(810,34,34,5),(826,32,32,6),(844,28,27.5,6),
                    (860,26,26,5),(873,27,27,6),(885,30,28,7),(890,31,28,9)]:
        ring=[]
        for i in range(30):
            t=TAU*i/30
            muscle=1.57*exp(-((abs(cos(t))-.71+(z-844)*.006)/.14)**2)
            ring.append((.001*(w+muscle)*cos(t),.001*(y+(r+muscle)*sin(t)),z*.001))
        rows.append(ring)
    p.rings(rows,SKIN,True,True,_plain)
    for s,name in [(-1,'Left'),(1,'Right')]:
        _ears(p,s)
        lid=joint(('lid',s),name+'Eyelid',(s*.0176,.03915,.925),'head')
        _eyes(p,lid,s)
