"""Dromedary in a beaded nose halter, facing +Y in the saddle's rest space."""
from math import cos, sin, exp, pi, tau
from forge import V, GEM, VOID, HIDE, GOLD, TRIM, SILVER
from soldier import stud, tube
from camel_coat import COAT, LIGHT, DARK
from egyptians_inlay import TURQUOISE, LAPIS


# Along the skull from the poll to the overhanging upper lip. Each section
# gives distance along Y, half breadth, underside of jaw and bridge of nose.
_SECTIONS=[
    (.350,.014,1.178,1.202),(.356,.039,1.148,1.228),(.371,.059,1.121,1.248),
    (.391,.071,1.105,1.262),(.417,.078,1.097,1.268),(.446,.081,1.094,1.269),
    (.474,.08,1.095,1.265),(.493,.077,1.099,1.256),(.507,.071,1.103,1.245),
    (.525,.062,1.106,1.229),(.544,.054,1.105,1.215),(.562,.048,1.101,1.207),
    (.581,.044,1.094,1.202),(.598,.043,1.085,1.198),(.613,.045,1.079,1.195),
    (.629,.051,1.076,1.19),(.639,.053,1.075,1.186),(.65,.054,1.077,1.181),
    (.659,.054,1.081,1.175),(.666,.052,1.088,1.168),(.673,.047,1.09,1.16),
    (.68,.039,1.092,1.15),(.685,.028,1.093,1.139),(.687,.016,1.097,1.129),
    (.688,.004,1.106,1.119)]


def _point(y,a,lift=0.):
    """Angle zero lies on the nasal ridge. Fit the tack to this same surface."""
    for left,right in zip(_SECTIONS,_SECTIONS[1:]):
        if y<=right[0]:
            break
    t=(y-left[0])/(right[0]-left[0])
    width,low,high=(u+t*(v-u) for u,v in zip(left[1:],right[1:]))
    c=cos(a)
    # Broad cheek muscles and a slightly projecting orbit above the hollow.
    width+=.01*max(0.,-c)*exp(-((y-.46)/.05)**2)
    width+=.009*max(0.,c)*exp(-((y-.482)/.026)**2)
    x=(width+lift)*sin(a)
    z=(low+high)*.5+((high-low)*.5+lift)*c
    # Split the fleshy upper lip into two drooping lobes.
    lip=max(0.,min(1.,(y-.658)/.025))
    z-=.007*lip*max(0.,-c)*sin(2*a)**2
    y-=.009*lip*exp(-(x/.009)**2)
    return V((x,y,z))


def _coat(p):
    n=48
    first=len(p.uvs)
    rows=[[_point(y,tau*k/n) for k in range(n)] for y,*_ in _SECTIONS]
    p.rings(rows,COAT)
    # Carry the nap from cheek to nose without a seam through the eye.
    for i,(y,*_) in enumerate(_SECTIONS):
        if i==0:
            continue
        for k in range(n):
            u=.035+.93*k/n
            a=.032+(_SECTIONS[i-1][0]-.35)*2.73
            b=.032+(y-.35)*2.73
            start=first+n+4*((i-1)*n+k)
            p.uvs[start:start+4]=[((COAT%4+x)/4,(COAT//4+z)/4)
                for x,z in [(u,a),(u+.93/n,a),(u+.93/n,b),(u,b)]]

    for s in (-1,1):
        # A soft lower lip that sweeps back from the cleft to the cheek.
        seam=[(.579,2.025),(.597,2.12),(.613,2.17),(.629,2.191),(.639,2.21),
              (.65,2.254),(.659,2.345),(.665,2.51),(.669,2.78),(.67,pi)]
        tube(p,DARK,[_point(y,s*(a+.044),.001) for y,a in seam],.003)
        tube(p,VOID,[_point(y,s*a,.002) for y,a in seam],.0017)
        tube(p,LIGHT,[_point(y,s*(a-.071),.0006) for y,a in seam[2:-1]],.0028)
    tube(p,DARK,[(0,.662,1.089),(0,.67,1.091),(0,.677,1.1),
                 (0,.68,1.113),(0,.678,1.128),(0,.676,1.139)],.0015)

    # A short fringe along the underside of the jaw.
    for i in range(-12,13):
        x=.0029*i
        y=.53+.013*sin(i*3.6)
        root=V((x,y,1.113+.014*(i/12)**2))
        tip=V((x*1.13,y-.022,1.053+.04*(i/12)**2+.009*sin(i*1.7)))
        bend=root.lerp(tip,.57)+V((0,.008,-.004))
        mat=DARK if i%3 else COAT
        p.rod(mat,root,bend,.009,.005,7)
        p.rod(mat,bend,tip,.005,.0002,7)


def _eye(p,s):
    # Dark, convex almond set in a pale bony rim under a heavy upper lid.
    def point(a,r,d):
        u,v=cos(a)*r,sin(a)*r
        y=.482+.017*u
        angle=1.046-.034*u-.131*v*(.62+.38*abs(sin(a)))
        return _point(y,s*angle,d)
    layers=[(1.68,-.002),(1.35,.004),(1.12,.007),(1,.006),
            (.9,.006),(.71,.009),(.43,.011),(.06,.012)]
    rows=[[point(s*tau*k/24,r,d) for k in range(24)] for r,d in layers]
    p.rings(rows[:2],LIGHT,True,False)
    p.rings(rows[1:3],DARK,True,False)
    p.rings(rows[2:5],VOID,True,False)
    p.rings(rows[4:],GEM,True,False)
    p.face(list(range(len(p.verts)-24,len(p.verts))),GEM)
    stud(p,point(.78,.5,.0115),.0016,SILVER)
    tube(p,VOID,[point(pi*i/16,1.04,.007) for i in range(17)],.0019)
    for k in range(11):
        a=pi*(k+2)/14
        start=point(a,1.05,.007)
        p.rod(VOID,start,start+V((s*(.004+.005*sin(a)),-.004,.003*sin(a))),.001,.0001,5)


def _nostril(p,s):
    # The curved, narrow openings sit high on the sides of the muzzle.
    def point(a,r,d):
        u,v=r*cos(a),r*sin(a)
        y=.652+.024*u
        angle=.909+.285*u+.105*u*u-.13*v*(.91+.15*u)
        return _point(y,s*angle,d)
    rows=[[point(s*tau*k/28,r,d) for k in range(28)]
          for r,d in [(1.29,-.001),(1.14,.003),(1,.004),(.76,.002),(.05,.001)]]
    p.rings(rows[:2],LIGHT,True,False)
    p.rings(rows[1:4],DARK,True,False)
    p.rings(rows[3:],VOID,True,False)
    p.face(list(range(len(p.verts)-28,len(p.verts))),VOID)


def _ear(p,s):
    # Rounded cups with curled edges and a tuft of short hair inside.
    rows=[]
    for h,w,r,d in [(0,.015,.015,0),(.023,.018,.015,.003),(.034,.022,.015,.012),
                    (.05,.024,.014,.02),(.063,.024,.014,.019),(.077,.019,.012,.012),
                    (.085,.012,.009,.005),(.089,.003,.003,0)]:
        row=[]
        yaw=-s*.64+.12
        for k in range(24):
            a=tau*k/24
            x=-w*sin(a)
            y=r*cos(a)-d*max(0.,cos(a))**2
            row.append(p.pivot+V((s*.36*h+cos(yaw)*x-sin(yaw)*y,
                                  -.31*h+sin(yaw)*x+cos(yaw)*y,h)))
        rows.append(row)
    for i,row in enumerate(rows):
        base=len(p.verts)
        p.verts.extend(row)
        if i==0:
            continue
        for k in range(-12,12):
            a,b=base+k%24,base+(k+1)%24
            mat=COAT
            if 3<=i<=6 and -5<=k<5:
                mat=DARK if -4<=k<4 else LIGHT
            p.face([a-24,b-24,b,a],mat,True)
    p.face(list(range(len(p.verts)-24,len(p.verts))),COAT)
    for k in range(-3,4):
        foot=rows[2][k]
        p.rod(LIGHT,foot,foot+V((s*.004,.004,.018+.005*sin(3*k))),.003,.0002,6)


def bit(s):
    return V((s*.064,.568,1.127))


def _halter(p):
    def nose(a,t,d):
        return _point(.586+.01*t-.005*(1-cos(a)),a,d)
    # Leather band edged in gold, with interlocking faience beads on top.
    rows=[[nose(tau*k/48,t,d) for k in range(48)] for t,d in
          [(-1,-.001),(-.98,.004),(-.82,.005),(.82,.005),(.98,.004),(1,-.001)]]
    p.rings(rows,HIDE,True,False)
    for i in (2,3):
        tube(p,GOLD,rows[i],.0016,closed=True)
    for i in range(-8,9):
        a=i*.171
        p.rod(LAPIS if i%2 else TURQUOISE,nose(a,-.58,.005),nose(a,.58,.005),.004,n=8)
    for s in (-1,1):
        # Crown strap passes behind the eye and meets the long cheek leather.
        path=[_point(.447-.022*sin(a),s*a,.003) for a in (i*.095 for i in range(21))]
        tube(p,HIDE,path,.007,9)
        tube(p,GOLD,[q+V((0,.006,0)) for q in path],.0016)
        cheek=[_point(y,s*(1.86-.32*(y-.425)),.004)
               for y in [.425,.446,.474,.493,.507,.525,.544,.562,.581]]
        tube(p,HIDE,cheek,.0065,9)
        tube(p,GOLD,[q+V((s*.005,0,.003)) for q in cheek],.0014)
        for i in (0,3,6):
            c=cheek[i]+V((s*.005,0,0))
            p.rod(GOLD,c,c+V((s*.004,0,0)),.011,.009,n=16)
            stud(p,c+V((s*.004,0,0)),.006,TURQUOISE)
        center=bit(s)+V((0,.014,.005))
        p.rod(HIDE,cheek[-1],center,.006)
        tube(p,GOLD,[center+V((0,.015*cos(a),.015*sin(a)))
                     for a in (tau*i/22 for i in range(22))],.0026,8,True)
        stud(p,center,.005,TRIM)


def build(p,joint):
    _coat(p)
    for s,label in [(-1,"Left"),(1,"Right")]:
        ear=joint(("ear",s),"Ear_"+label,(s*.049,.403,1.247),"poll")
        _ear(ear,s)
        _eye(p,s)
        _nostril(p,s)
    _halter(p)
