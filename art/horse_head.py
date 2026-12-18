"""Warhorse head, fitted chanfron and bridle, in the mount's +Y rest pose."""
from math import cos, sin, pi, tau

from forge import V, SKIN, STONE, GEM, VOID, HIDE, TRIM, PLATE, IRON, SILVER
from soldier import tube, stud


# The profile follows the oblique axis of the face. Each section describes
# distance from poll, breadth, nasal crest and jaw depth. The mandible widens
# behind the cheekbones and narrows again under the soft part of the nose.
_POLL = V((0, .412, 1.097))
_DOWN = V((0, .705, -.7092)).normalized()
_OUT = V((0, -_DOWN.z, _DOWN.y))
_X = V((1, 0, 0))
_SECTIONS = (
    (-.053, .004, .006, -.007),
    (-.045, .036, .032, -.03),
    (-.029, .058, .055, -.058),
    (-.008, .067, .071, -.073),
    (.016, .072, .08, -.09),
    (.046, .078, .083, -.101),
    (.071, .078, .081, -.108),
    (.096, .072, .08, -.103),
    (.117, .065, .078, -.087),
    (.139, .057, .074, -.063),
    (.168, .050, .068, -.051),
    (.199, .045, .060, -.044),
    (.224, .043, .055, -.041),
    (.243, .043, .052, -.04),
    (.261, .046, .052, -.043),
    (.28, .051, .054, -.045),
    (.299, .051, .054, -.047),
    (.314, .046, .05, -.046),
    (.324, .037, .046, -.033),
    (.332, .027, .04, -.009),
    (.338, .009, .027, .012),
)


def _profile(t):
    for a,b in zip(_SECTIONS,_SECTIONS[1:]):
        if t <= b[0]:
            f = max(0., (t-a[0])/(b[0]-a[0]))
            return tuple(v+f*(w-v) for v,w in zip(a[1:],b[1:]))
    return _SECTIONS[-1][1:]


def _point(t, angle, offset=0.):
    """Locate a point on the coat. Angle zero follows the bridge of the nose."""
    w, front, back = _profile(t)
    c,s = cos(angle),sin(angle)
    # A broad jowl behind the eye, with a hollow just below the zygoma.
    jowl = max(0., 1.-abs(t-.088)/.073)
    brow = max(0., 1.-abs(t-.065)/.045)
    hollow = max(0., 1.-abs(t-.139)/.049)
    w += (.007*jowl*max(0.,-c) + .011*brow*max(0.,c)
          - .005*hollow*max(0.,c))
    center = (front+back)*.5
    n = center + ((front-back)*.5+offset)*c
    return _POLL + t*_DOWN + n*_OUT + s*(w+offset)*_X


def _coat(p):
    # Wrap UVs to carry the direction of the short hair down the entire face.
    n = 32
    start = len(p.verts)
    for i,(t,*_) in enumerate(_SECTIONS):
        p.verts.extend(_point(t,-pi+tau*j/n) for j in range(n+1))
        if i==0:
            continue
        for j in range(n):
            k = start+(i-1)*(n+1)+j
            boundary = .26+.011*cos(tau*j/n)
            p.face([k,k+1,k+n+2,k+n+1],STONE if t>=boundary else SKIN,True)
            # Continuous longitudinal UVs even at the transition to soft skin.
            u,v = (.03+j*.94/n, .04+(_SECTIONS[i-1][0]+.053)*2.36)
            y = .04+(t+.053)*2.36
            idx = STONE if t>=boundary else SKIN
            p.uvs[-4:] = [((idx%4+x)/4,(idx//4+z)/4)
                          for x,z in [(u,v),(u+.94/n,v),(u+.94/n,y),(u,y)]]
    p.face(list(range(start+n-1,start-1,-1)),SKIN)
    cap = start+(len(_SECTIONS)-1)*(n+1)
    p.face(list(range(cap,cap+n)),STONE)
    # Separate lip and rounded chin. The mouth corners turn toward the bit.
    for s in (-1,1):
        points = [_point(t,s*a,.001) for t,a in
                  [(.259,1.59),(.272,1.67),(.289,1.76),(.306,1.80),
                   (.32,1.88),(.328,2.15),(.332,2.49),(.333,pi)]]
        tube(p,VOID,points,.00165)
    p.ball(STONE,(0,.609,.856),(.035,.033,.019),rot=(-24,0,0),n=18,m=9)


def _orbit(p,s):
    # The long axis of the eyelids is nearly horizontal in world space.
    # The rolled outer lids flow down to a recessed dark rim and glossy lens.
    rows=[]
    for r,depth in [(1.52,-.003),(1.21,.002),(1.02,.005),
                    (.91,.004),(.85,.005),(.61,.0068),(.3,.0075),(.025,.0079)]:
        row=[]
        for k in range(20):
            a = s*k*tau/20
            x = r*cos(a)
            y = r*sin(a)*(.73+.27*abs(sin(a)))
            t = .066-.012*x+.006*y
            az = 1.017+.129*x+.078*y
            lid = max(0.,-y)*.003 if r>=1 else 0.
            row.append(_point(t,s*az,depth+lid))
        rows.append(row)
    p.rings(rows[:3],SKIN,True,False)
    p.rings(rows[2:5],STONE,True,False)
    tube(p,VOID,[rows[3][(k*s)%20] for k in range(10,21)],.0016)
    p.rings(rows[4:],GEM,True,False)
    p.face(list(range(len(p.verts)-20,len(p.verts))),GEM)


def _nostril(p,s):
    # Flared alar folds enclose the tear-shaped breathing aperture.
    rows=[]
    for r,d in [(1.34,-.001),(1.12,.004),(1.,.006),
                (.89,.005),(.74,.002),(.31,.001),(.018,.001)]:
        row=[]
        for k in range(18):
            a = s*k*tau/18
            v = sin(a)*r
            u = cos(a)*r*(.78-.22*v)
            t = .289+.020*v
            az = .835+.307*u-.12*v
            row.append(_point(t,s*az,d))
        rows.append(row)
    p.rings(rows[:4],STONE,True,False)
    p.rings(rows[3:],VOID,True,False)
    p.face(list(range(len(p.verts)-18,len(p.verts))),VOID)


def _ear(p,s):
    # Each ear is a cupped leaf. Its leading edges curl toward each other.
    n = 20
    idx = len(p.verts)
    for i,(h,rx,ry,depth) in enumerate([
            (0.,.014,.013,0),(.018,.016,.013,.003),
            (.031,.018,.012,.011),(.05,.019,.012,.016),
            (.068,.017,.010,.014),(.084,.011,.008,.01),
            (.095,.006,.005,.004),(.101,.001,.001,0)]):
        for j in range(n):
            a = -pi+tau*j/n
            x = -sin(a)*rx
            y = cos(a)*ry-depth*max(0.,cos(a))**2
            # Slightly different listening directions, fixed to the poll.
            yaw = -.23 if s>0 else .48
            p.verts.append(V((s*(.042+.185*h)+cos(yaw)*x-sin(yaw)*y,
                              .412+.28*h+sin(yaw)*x+cos(yaw)*y,
                              1.121+h-.003*s)))
            if i and j:
                k = idx+i*n+j
                inner = 2<=i<=6 and 8<=j<=13
                p.face([k-1-n,k-n,k,k-1],STONE if inner else SKIN,True)
        if i:
            k=idx+i*n
            p.face([k-1,k-n,k,k+n-1],SKIN,True)
    p.face(list(range(len(p.verts)-n,len(p.verts))),SKIN)


def _bridle(p):
    for start,width in [(-.001,.014),(.219,.014)]:
        rings=[[_point(t,tau*k/36,r) for k in range(36)] for t,r in [
                (start,.0002),(start+.001,.004),
                (start+width-.001,.004),(start+width,.0002)]]
        p.rings(rings,HIDE,True,False)
        tube(p,TRIM,rings[-2],.00095,5,True)
    for s in (-1,1):
        # Rein rings are set just outside the lips in a sagittal plane.
        center = V((s*.064,.602,.914))
        ring = [center+V((0,.014*cos(a*tau/20),.014*sin(a*tau/20)))
                for a in range(20)]
        tube(p,SILVER,ring,.0023,7,True)
        p.rod(IRON,center,center-V((s*.022,0,0)),.004,n=9)
        stud(p,center,.005,TRIM)
        # Crown piece, cheek leathers and the buckle's tongue and keeper.
        def leather(t,x=0,d=.0038):
            a = 1.814-.50*t
            return _point(t,s*a,d)+x*_OUT
        def belt(samples,half,depth,mat):
            rows = []
            for t in samples:
                row=[leather(t,x,d) for x,d in
                     [(-half,depth), (half,depth), (half,depth-.004), (-half,depth-.004)]]
                rows.append(row if s<0 else row[::-1])
            p.rings(rows,mat,False)
        belt([-.008,.016,.047,.071,.096,.117,.139,.168,.199,.224,.247],.007,.005,HIDE)
        belt([.129,.133],.011,.008,TRIM)
        belt([.151,.155],.011,.008,TRIM)
        for x in (-.009,.009):
            tube(p,TRIM,[leather(t,x,.008) for t in (.131,.14,.153)],.0019)
        for t in [.022,.056,.108,.183,.196,.21,.228]:
            stud(p,leather(t,0,.005),.0022)
        tube(p,HIDE,[leather(.237),leather(.245),ring[6],ring[4]],.0046)


def _chanfron(p):
    # Scalloped orbital openings keep the horse's lateral vision unobstructed.
    cuts = [(-.012,.54),(.004,.99),(.02,1.15),(.032,1.06),
            (.042,.84),(.055,.698),(.071,.648),(.088,.704),(.103,.88),
            (.116,1.),(.135,1.035),(.151,1.015),(.17,.96),(.184,.805),
            (.202,.667),(.218,.58),(.235,.464),(.246,.266),(.25,.034)]
    n = 22
    def plate(t,width,x):
        keel = .008*max(0.,1.-abs(x)*4.)**1.4
        return _point(t,x*width,.008+keel)
    outer = [[plate(t,w,2*k/n-1) for k in range(n+1)] for t,w in cuts]
    rows = []
    for row,(t,w) in zip(outer,cuts):
        rows.append(row+[_point(t,w*(1-2*k/n),.003) for k in range(n+1)])
    p.rings(rows,PLATE,True,True)
    for s in (-1,1):
        tube(p,SILVER,[row[0 if s<0 else -1] for row in outer],.0022)
        tube(p,TRIM,[plate(t,w,.887*s) for t,w in cuts[1:-2]],.00115)
        for k in (2,5,8,10,12,14,16):
            t,w=cuts[k]
            stud(p,plate(t,w,.765*s),.0025)
    tube(p,SILVER,[row[n//2] for row in outer],.0017)
    tube(p,SILVER,outer[0],.0022)
    # Bronze rosette on a steel mounting plate above the brow ridge.
    center=plate(.047,1.,0)
    p.rod(IRON,center-.007*_OUT,center+.002*_OUT,.018,.017,12,False)
    p.rod(TRIM,center+.002*_OUT,center+.005*_OUT,.015,.01,10,False)
    p.rod(SILVER,center+.005*_OUT,center+.008*_OUT,.009,.004,8,False)


def _forelock(p):
    for j in range(9):
        x=(j-4)*.005
        end=.032+.013*sin(j*1.37)
        rows=[]
        for k in range(10):
            f=k/9
            t=-.046*(1-f)+end*f
            a=x*10+f*.39+.034*cos(5*f+j)
            center=_point(t,a,-.005+.014*sin(f*pi)+.015*f)
            r=.006*(1-f**3)+.00025
            rows.append([center+r*(_X*cos(q*tau/6)-_OUT*sin(q*tau/6)) for q in range(6)])
        p.rings(rows,VOID)


def head(p,joint):
    _coat(p)
    for side in [-1,1]:
        pivot = (side*.042,.412,1.121-.003*side)
        ear = joint(('ear',side),'EarL' if side<0 else 'EarR',pivot,'poll')
        _ear(ear,side)
        _orbit(p,side)
        _nostril(p,side)
    _bridle(p)
    _chanfron(p)
    _forelock(p)
