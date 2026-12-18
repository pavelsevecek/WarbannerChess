"""The shieldmaiden's double-bitted axe. The haft points up Z and the edges face ±X."""
from math import sin, cos, tau
from forge import V, IRON, SILVER, TRIM, GOLD, HIDE, HORSE
from soldier import tube, stud
from vikings_royals import brooch


def _haft(p):
    # Continuous grip so either hand can slide during the swing.
    p.rod(HORSE,(0,0,-.266),(0,0,.185),.012,n=16)
    p.rod(HORSE,(0,0,.185),(0,0,.55),.015,.018,16)
    p.rod(HIDE,(0,0,-.216),(0,0,.174),.0135,n=16)
    for i in range(28):
        z=-.216+i*.0139
        p.rod(HIDE,(0,0,z),(0,0,z+.0128),.0137,.0144,14)
    # Brass wire binds the leather to the wood above and below the hands.
    for z in (-.232,.188,.369,.409):
        p.rod(IRON,(0,0,z-.014),(0,0,z+.014),.018,n=16)
        for dz in (-.012,.008):
            p.rod(GOLD,(0,0,z+dz),(0,0,z+dz+.004),.0189,n=16)
        p.rod(TRIM,(0,0,z-.003),(0,0,z+.003),.0188,n=16)
    p.loft(IRON,[(-.285,.009,.009),(-.278,.019,.019),
                 (-.27,.021,.021),(-.243,.015,.015)],10,smooth=False)
    p.rod(GOLD,(0,0,-.274),(0,0,-.269),.022,n=10,smooth=False)
    for s in (-1,1):
        tube(p,TRIM,[(.016*cos(tau*i/20),s*.016*sin(tau*i/20),.202+.153*i/80)
                     for i in range(81)],.0018)


def _socket(p):
    # One flared socket joins both bits, with a matching boss on each face.
    p.loft(IRON,[(.416,.018,.019),(.439,.034,.031),(.457,.046,.033),
                 (.514,.046,.033),(.533,.034,.031),(.542,.022,.024)],12,smooth=False)
    p.rod(TRIM,(0,0,.537),(0,0,.546),.026,n=12,smooth=False)
    p.rod(GOLD,(0,0,.546),(0,0,.549),.025,n=12,smooth=False)
    for s in (-1,1):
        brooch(p,(0,s*.033,.488),.041,(0,s,0))
        for z in (.438,.535):
            stud(p,(0,s*.03,z),.005,GOLD)


def _blade(p,direction):
    # Height and inner contour. The deep undercut lets the long beard
    # curl back towards the haft, below the narrow neck of the blade.
    back=[(.29,.1095),(.313,.098),(.342,.093),(.377,.094),
          (.397,.09),(.413,.081),(.425,.067),(.434,.048),
          (.44,.023),(.445,0),(.529,0),(.534,.031),(.541,.054),
          (.553,.079),(.568,.099),(.587,.119),(.615,.139),(.65,.1595)]

    def profile(z):
        t=(z-.29)/.36
        edge=.11+.05*t+.28*t*(1-t)
        for (h,a),(k,b) in zip(back,back[1:]):
            if z<=k:
                inner=a+(b-a)*(z-h)/(k-h)
                break
        width=edge-inner
        return inner,inner+min(.006,.12*width),edge-min(.032,.55*width),edge

    def depth(x):
        return .022-.062*x

    def uv(v):
        return .05+4*direction*v.x,.05+2.5*(v.z-.29)

    # Forged cheeks, a wide polished bevel and a finer secondary bevel.
    # The crescent runs from (.11,0,.29) at the heel to (.16,0,.65) at the toe.
    levels=sorted({z for z,x in back}|{i/1000 for i in range(295,650,5)})
    base=len(p.verts)
    for z in levels:
        a,b,c,d=profile(z)
        h=max(.16,min(1,(d-a)/.024))
        face=[(a,.62*h*depth(a)),(b,h*depth(b)),(c,h*depth(c)),
              (.78*d+.22*c,h*depth(c)*.32),(d,.0004)]
        for s in (-1,1):
            # Half a turn around the haft preserves the winding on the second bit.
            p.verts.extend(V((direction*x,direction*y*s,z)) for x,y in face[::-s])
    n=10
    p.face(list(range(base+n-1,base-1,-1)),SILVER,False,uv)
    for _ in levels[1:]:
        for k in range(n):
            a,b=base+k,base+(k+1)%n
            mat=SILVER if 2<=k<=6 else IRON
            p.face([a,b,b+n,a+n],mat,False,uv)
        base+=n
    p.face(list(range(base,base+n)),SILVER,False,uv)

    for s in (-1,1):
        def point(x,z,lift=0):
            return V((direction*x,s*(depth(x)+lift),z))
        # Twisted gold inlay following the edge, with cabochon terminals.
        for sign in (-1,1):
            wire=[]
            for i in range(97):
                t=i/96
                z=.337+.252*t
                x=profile(z)[2]-.009+.005*sign*sin(6*tau*t)
                wire.append(point(x,z,.0014+.0018*sign*cos(6*tau*t)))
            tube(p,GOLD,wire,.0023)
        for q in (wire[0],wire[-1]):
            stud(p,q,.0047,GOLD)
        # One continuous three-loop knot. Offset alternate crossings in relief.
        knot=[]
        for i in range(108):
            a=tau*i/108
            x=.105-.019*(cos(a)+2*cos(2*a))
            z=.484+.02*(sin(a)-2*sin(2*a))
            knot.append(point(x,z,.002+.0034*sin(3*a)))
        tube(p,GOLD,knot,.0036,8,True)
        brooch(p,point(.105,.484,.002),.015,(direction*.062,s,0))


def build(p):
    _haft(p)
    _socket(p)
    for direction in (-1,1):
        _blade(p,direction)
