"""Loose golden hair and a pierced fleur-de-lis circlet.
The workshop coordinates here are thousandths of a board square.
"""
from math import pi, sin, cos, exp, hypot
from forge import V, TAU, WOOD, GOLD, TRIM, FELT, GEM
from soldier import tube, stud

Z=V((0,0,1))


def _spline(knots,steps):
    """Interpolate positions and cross sections with the same tangent at each knot."""
    path=[V(a) for a in knots]
    result=[]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        da=(b-path[max(i-1,0)])*.5
        db=(path[min(i+2,len(path)-1)]-a)*.5
        for j in range(steps):
            t=j/steps
            result.append(a.lerp(b,t*t*(3-2*t))+t*(1-t)*((1-t)*da-t*db))
    return result+[path[-1]]


def _tangent(pts,k):
    a=pts[max(0,k-1)]
    b=pts[min(k+1,len(pts)-1)]
    return (b-a).normalized()


def _lock(p,path,seed=0,flat=1.,n=8,steps=2,mat=WOOD):
    """Lay the strand normal map along each lock from root to tip."""
    sample=_spline(path,steps)
    pts=[v.xyz for v in sample]
    base=len(p.verts)
    total=0
    seam=[]
    for i,c in enumerate(pts):
        tangent=_tangent(pts,i)
        if i==0:
            up=V((0,-1,0)) if pts[-1].z<805 else c-V((0,0,933))
            if tangent.cross(up).length<.05:
                up=tangent.orthogonal()
        up=(up-tangent*up.dot(tangent)).normalized()
        across=up.cross(tangent)
        width=max(.14,sample[i].w)
        for k in range(n):
            a=k*TAU/n
            p.verts.append(.001*(c+width*(cos(a)*across+flat*sin(a)*up)))
        if i:
            total+=(c-pts[i-1]).length
        seam.append(total)
    # A separate wrap at each longitudinal seam keeps fibre direction coherent.
    u0=.055+.37*((seed*.379)%1)
    v0=.043+.19*((seed*.724)%1)
    du=min(.49,.039*max(q.w for q in sample))
    for i in range(len(pts)-1):
        v1=v0+.704*seam[i]/total
        v2=v0+.704*seam[i+1]/total
        for k in range(n):
            a=base+i*n+k
            b=base+i*n+(k+1)%n
            ua=u0+du*k/n
            ub=u0+du*(k+1)/n
            p.faces.append([a,b,b+n,a+n])
            p.smooth.append(True)
            p.uvs.extend([((mat%4+u)/4,(mat//4+v)/4)
                          for u,v in ((ua,v1),(ub,v1),(ub,v2),(ua,v2))])
    p.face(list(range(base+n-1,base-1,-1)),mat)
    p.face(list(range(len(p.verts)-n,len(p.verts))),mat)


def _scalp(p):
    # Each tuft starts at the widow's peak or the part. The underlayer
    # retreats at the temples to clear the ears.
    profile=[
        (864,22,27,-33),(878,32,39,-43),(893,39,46,-50),
        (909,44,52,-55),(924,46,54,-55),(937,47,55,-54),
        (950,47,55,-51),(961,45,54,-49),(972,42,50,-44),
        (984,36,42,-37),(995,25,29,-26),(1001,9,12,-8),(1002,1,3,1)]
    def surface(a,z):
        for c,d in zip(profile,profile[1:]):
            if z<=d[0]:
                f=(z-c[0])/(d[0]-c[0])
                w,front,back=[q+(r-q)*f for q,r in zip(c[1:],d[1:])]
                return V((w*sin(a),.5*(front+back+(front-back)*cos(a)),z))
    rows=[]
    for i,t in enumerate((0.,.06,.15,.25,.34,.43,.51,.59,.67,.74,.8,.85,.9,.94,.97,.99,1.)):
        row=[]
        for j in range(48):
            a=pi-j*TAU/48
            # A low hairline at the nape and two curved peaks at the brow.
            lower=915+47*cos(a)-3.2*exp(-58*a*a)
            lower-=5.6*exp(-11*(abs(a)-1.16)**2)
            z=lower+t*(1002-lower)
            v=surface(a,z)
            if i==0:
                v.xy*=.87
            row.append(v*.001)
        rows.append(row)
    lining=[V((pt.x*.64,pt.y*.64,pt.z+.008)) for pt in rows[0]]
    p.rings([lining]+rows,WOOD,True,False)
    base=len(p.verts)-48
    p.face(list(range(base,base+48)),WOOD)
    # Coarser locks underlie the fine, more strongly lit surface wisps.
    for s in (-1,1):
        def sweep(coords,seed,flat=.72):
            _lock(p,[(s*x-1.7*(1-k/len(coords)),y,z,w) for k,(x,y,z,w) in enumerate(coords)],
                  seed+2*s,flat,9,3)
        sweep([(0,49,962,2),(10,49,968,7),(25,41,970,8),(39,27,964,8.5),
               (44,7,954,8.6),(44,-20,937,9),(34,-35,913,12),(33,-36,882,9)],4)
        for k in range(6):
            v=k/5
            sweep([(0,47-73*v,966+33*sin(v*pi*.72),2.7),
                   (13,47-73*v,973+28*sin(v*pi*.72),7.8),
                   (28-8*v,36-70*v,976+18*sin(v*pi*.87),8.8),
                   (39-17*v,16-60*v,972+7*v,9.3),
                   (42-24*v,-9-41*v,958,9.3),
                   (37-23*v,-29-25*v,931,9.4),
                   (30-26*v,-39-11*v,908,10),
                   (32-30*v,-33-13*v,879+3*sin(k*3.6),4)],k)
        sweep([(0,51,959,1.4),(10,50,962,4.1),(27,41,960,5.1),(38,31,953,6.2),
               (43,23,943,5.8),(47,6,935,6.2),(43,-17,919,7.6),
               (40,-29,896,8.3),(36,-32,879,4.6)],10)
        sweep([(6,51,963,.45),(24,46,962,1.4),(35,36,956,1.5),(42,28,947,1.7),
               (46,16,940,2.1),(49,-4,933,1.4),(47,-20,921,.32)],14)
        for k in range(3):
            sweep([(40,28,945,1),(42,23,940,2.4),(44,20-k*2,929,2.6),
                   (44,18-k*2,921,1.7),(43,14-k,914,.25)],20+k)
        # Short, free curls frame the cheek, clear of the eye and the jaw.
        for k in range(2):
            offset=3*k
            end=889 if s==1 else 880
            sweep([(39,29,949,1),(43,24+offset,936,1.2),
                   (44+k,23+offset,925,1.45),(45,26+offset,911,1.35),
                   (44+k,26+offset,901,.93),(40+k,22+offset,end,.23)],25+k)
        # Fine, swept strands trail behind the helix of the ear.
        for k in range(4):
            sweep([(48,6-k*6,941,1),(48-k,-13-k*4,924,2.3),
                   (42-k,-21-k*4,902,3.6),(32-k,-23-k*5,885,2.7),
                   (17,-22-k*6,870-k,.24)],31+k)
    # Loose temple strands swept back over the ears meet the long locks.
    for side in (-1,1):
        for k in range(3):
            _lock(p,[(side*(27+k*3),43,959-k,1.5),(side*(43+k),28,950-k*3,2.4),
                     (side*(49+k),9,944-k*4,2.7),(side*(50-k),-15,937-k*5,3.4),
                     (side*(42-k),-30,919-k*4,4.3),
                     (side*(41-3*k),-33,891-k*4,4.5),(side*34,-36,876-k*3,.32)],
                  31+k,.66,7,3)


# Each cross section sets the drift toward the free shoulder, the fan's
# half-width and the arc around the shoulders. The middle lies deepest.
_SECTIONS=[
    (937,0,33,-44,20), (915,0,39,-56,24), (891,-1,44,-61,24),
    (870,-5,47,-69,26), (850,-11,53,-80,25), (827,-22,59,-91,21),
    (802,-32,63,-97,15), (771,-45,64,-102,12), (740,-58,60,-105,10),
    (710,-70,54,-106,9), (680,-79,50,-108,9), (646,-89,46,-109,7),
    (610,-97,42,-108,7), (574,-104,38,-110,10), (520,-116,35,-117,11)]


def _section(z):
    for a,b in zip(_SECTIONS,_SECTIONS[1:]):
        if z>=b[0]:
            f=(z-a[0])/(b[0]-a[0])
            return tuple(x+f*(y-x) for x,y in zip(a[1:],b[1:]))


def _flow(p):
    # Offsetting successive layers gives a broad continuous fall with
    # irregular edges. Each lock keeps its own cut length and wave phase.
    def sweep(seed,u,length,width,layer,edges):
        phase=seed*2.39996
        path=[]
        count=17
        for k in range(count+1):
            t=k/count
            z=930-length*t
            x,spread,y,curve=_section(z)
            ease=min(1.,(930-z)/102)
            # Long S-curves through the shoulder and smaller broken waves
            # toward the ends. Share the main swell across neighboring locks.
            a=(930-z)*.036+2.1*u
            b=(930-z)*(.048+.004*cos(phase))+phase
            s=sin(a)*6+sin(b)*(3.9+4.5*t)+sin(1.85*b)*2.3*t*t
            x+=spread*u+s*ease
            y+=curve*u*u+layer*(.37+.63*ease)
            y+=(4.3*cos(a)+3.9*cos(b)+2.2*sin(1.6*b))*ease
            spread_out=min(1.,t*9)
            taper=1-.85*max(0.,(t-.67)/.33)**1.6
            r=width*(.36+.64*spread_out)*taper*(1+.11*sin(1.26*b))
            path.append((x,y,z,r if k<count else .29))
        _lock(p,path,seed,.63 if width>6 else .78,edges,2)

    for i,length in enumerate((280,333,370,337,385,375,356,369,344)):
        sweep(i,-.95+i*.233,length,12.6+2.2*sin(i*1.87),5,8)
    for i,length in enumerate((307,363,345,387,365,372,345,378,332,295)):
        sweep(12+i,-.975+i*.217,length,11.5+2.7*cos(i*2.36),-4.5,8)
    # Split locks catch the rim light and break up the outline at the hem.
    for i,length in enumerate((273,333,362,337,378,325,350,363,337,312)):
        sweep(30+i,-1.04+.229*i,length,2.9+1.1*sin(i*2.73),-10.,6)
    for i,u in enumerate((-1.145,-1.06,-.44,.13,.69,1.07)):
        sweep(46+i,u,282+49*sin(i*1.7),.78,-9,5)


def _rim(angle,offset,h):
    # Elliptical hoop with a shallow scallop over the temples.
    level=968+4*cos(angle)-2*cos(4*angle)
    return V(((53+offset)*sin(angle),3+(56+offset)*cos(angle),level+h))*.001


def _stone(p,a,c,w,h):
    # A cut garnet or sapphire in a stepped bezel with a raised lip.
    right=V((cos(a),-sin(a),0))
    normal=V((sin(a),cos(a),0))
    def rim(r,depth):
        return [c+.001*(normal*depth+r*(w*cos(k*pi/4)*right-h*sin(k*pi/4)*Z)) for k in range(8)]
    p.rings([rim(1.32,0),rim(1.36,1.1),rim(1.19,2),rim(.95,1.93)],GOLD,False)
    p.rings([rim(1,1.9),rim(.83,3.15),rim(.47,4.12)],GEM,False)


def _fleuron(p,i):
    a=TAU*i/8
    small=i%2
    right=V((cos(a),-sin(a),0))
    out=V((sin(a),cos(a),0))
    base=_rim(a,1.45,15)
    target=(1058 if not i else 1025 if small else 1045)
    length=target-1000*base.z
    width=.74 if small else 1
    def at(x,f,depth):
        return base+.001*(width*x*right+length*f*Z+(depth+7*f*f-2*f-.007*x*x)*out)
    # The center leaf is slightly folded along its midrib. Its two side
    # leaves are narrower and furl out to frame a cutout underneath.
    def leaf(section,s=1):
        rows=[]
        for f,x,w in section:
            rows.append([at(x*s+w*u,f,d) for u,d in
                         [(1,-1),(1,.35),(.72,1.02),(0,2.14),(-.72,1.02),
                          (-1,.35),(-1,-1),(0,-1.75)]])
        p.rings(rows,GOLD,False)
    leaf([(-.052,0,11),(.048,0,13),(.18,0,8),(.34,0,4.9),
          (.52,0,6.3),(.695,0,10.4),(.765,0,9.2),(.892,0,4.3),(1.,0,.83)])
    if not small:
        for s in (-1,1):
            leaf([(.142,0,5.1),(.30,4.3,4.3),(.411,9.4,4.1),
                  (.47,13.1,5.25),(.558,15,4.1),(.66,14,.47)],s)
            tube(p,TRIM,[at(s*x,f,1.98) for x,f in
                         [(1,.212),(5,.319),(10,.427),(13,.482),(15,.54)]],.00067,5)
            stud(p,at(14*s,.65,0),.00181,FELT)
        _stone(p,a,at(0,.69,1.5),4.87,7.29 if not i else 5.86)
        for s in (-1,1):
            tube(p,GOLD,[at(s*x,f,1.21) for x,f in
                         [(19,-.017),(12.5,.08),(8,.17),(5,.236)]],.00123,6)
    else:
        stud(p,at(0,.694,1.14),.00372,FELT)
    stud(p,at(0,1.,.02),.002 if small else .00294,GOLD)
    stud(p,at(0,.316,2.44),.00243,FELT)


def _crown(p):
    def ring(r,z):
        return [_rim(-i*TAU/64,r,z) for i in range(64)]
    p.rings([ring(r,z) for r,z in [(-4,.3),(.4,-.7),(2.25,.4),
             (2.7,2.4),(2.24,4.1),(2.28,12.8),(3,14.5),(2.86,16),
             (1,17),(-4,16),(-4,.3)]],TRIM,False,False)
    for height,radius in ((1,.00134),(4,.00072),(13,.00077),(16,.00132)):
        tube(p,GOLD,ring(2.89,height),radius,6,True)
    for i in range(8):
        a=TAU*i/8
        _fleuron(p,i)
        _stone(p,a,_rim(a,3.7,9.8),6.85 if i==0 else 5.2,9.12 if i==0 else 6.31)
        # A diamond of gold wire and a pale river pearl between each stone.
        b=a+pi/8
        tube(p,GOLD,[_rim(b+t,3.55,z) for t,z in
                     [(-.17,8),(-.08,12.4),(0,14.7),(.08,12.4),(.17,8),(.08,4.6),
                      (0,2.2),(-.08,4.6)]],.00094,5,True)
        stud(p,_rim(b,3.42,8.55),.00336,FELT)
        for sign in (-1,1):
            stud(p,_rim(b+sign*.195,3.54,8.5),.00207,GOLD)


def build(p,joint):
    start=len(p.verts)
    _scalp(p)
    # Tuck the rear locks under the metal rather than through the diadem.
    for pt in p.verts[start:]:
        if pt.z<=.942:
            continue
        f=min(1.,(pt.z-.942)/.019)
        rho=hypot(pt.x/.049,(pt.y-.003)/.052)
        if rho>1.:
            scale=1.+f*(1./rho-1.)
            pt.x*=scale
            pt.y=.003+(pt.y-.003)*scale
    _flow(joint("tresses","LooseHair",(0,0,0),None))
    _crown(p)



