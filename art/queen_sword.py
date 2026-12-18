"""The queen's two-handed sword, and a slotted scabbard for a shoulder draw.

Both meshes are built in sword space. The origin is the cross, +Z points
down the blade, +X is the open edge of the scabbard, +Y faces the viewer
when the sword is on the queen's back.
"""
from math import sin, cos, tau

from forge import V, PLATE, SILVER, IRON, TRIM, GOLD, GEM, HIDE, VOID
from soldier import tube


def _jewel(p,x,y,z,r,side):
    """An octagonal table-cut stone in a stepped setting."""
    def setting(mat,profile):
        rows=[]
        for d,scale in profile:
            rows.append([(x+r*scale*cos(tau*i/8),y+r*d*side,z-r*side*scale*sin(tau*i/8))
                         for i in range(8)])
        p.rings(rows,mat,False)
    setting(TRIM,[(-.39,1),(.10,1),(.27,.85)])
    setting(GOLD,[(.25,.90),(.34,.83)])
    setting(GEM,[(.31,.74),(.45,.74),(.74,.45)])


def _blade(p):
    # Two high lands run along the fuller. Towards the point they narrow
    # into the raised spine of a progressively stiffer diamond section.
    profile=[
        (.001,.024,.0043,.36),(.044,.024,.0043,.36),
        (.054,.0229,.0042,.36),(.212,.0206,.0037,.36),
        (.351,.0184,.0033,.33),(.417,.017,.003,.23),
        (.441,.0164,.0029,.09),(.451,.0161,.0028,.02),
        (.542,.0127,.00235,.01),(.611,.0092,.00195,.01),
        (.645,.0057,.00133,.01),(.665,.00016,.00012,.01)]
    def uv(v):
        return .5+v.x*16,.035+v.z*1.38
    rows=[]
    for z,w,h,f in profile:
        a=.053+f*.77
        outline=[(1,0),(.84,.296),(a,1),(.72*a,1-f),(-.72*a,1-f),(-a,1),(-.84,.296)]
        rows.append([(s*u*w,s*v*h,z) for s in (1,-1) for u,v in outline])
    n=len(rows[0])
    base=len(p.verts)
    p.verts.extend(V(pt) for row in rows for pt in row)
    p.face(list(range(base+n-1,base-1,-1)),IRON,False,uv)
    for j in range(1,len(rows)):
        for k in range(n):
            a,b=base+k,base+(k+1)%n
            # A darkened recess contrasts with the polished cutting bevels.
            dark=j<8 and k%7==3
            p.face([a,b,b+n,a+n],IRON if dark else SILVER,False,uv)
        base+=n
    p.face(list(range(base,base+n)),SILVER,False,uv)

    # Gold wire inlaid in the bottom of the fuller. The motifs follow the
    # distal taper, even where the groove runs out near the point.
    def depth(z):
        for a,b in zip(profile,profile[1:]):
            if z<=b[0]:
                t=(z-a[0])/(b[0]-a[0])
                return .00021+(1-t)*a[2]*(1-a[3])+t*b[2]*(1-b[3])
    def line(points,side):
        base=len(p.verts)
        for i,(z,x,w) in enumerate(points):
            p.verts.extend(V((x+s*w,side*depth(z),z)) for s in (-1,1))
            if i:
                a=base+2*(i-1)
                face=[a,a+2,a+3,a+1]
                p.face(face if side==1 else face[::-1],GOLD,False,uv)
    for side in (-1,1):
        for sign in (-1,1):
            points=[]
            for i in range(4):
                z=.043+i*.051
                points.extend([(z,0,.00056),(z+.022,sign*.00329,.00067),
                               (z+.040,sign*.0011,.00052)])
                line([(z+.015,0,.0001),(z+.022,0,.00134),(z+.03,0,.0001)],side)
            line(points+[(.247,0,.00055)],side)
        line([(.247,0,.00088),(.267,0,.0021),(.283,0,.00091),
              (.351,0,.00074),(.413,0,.00019)],side)


def _guard(p):
    # Forge the quillons in one sweep. A rib follows each curved arm, and
    # three leaf-shaped lobes emerge from a binding near its terminal.
    arm=[(.014,.000,.011,.011),(.024,-.0008,.009,.0093),
         (.038,-.0022,.0079,.0074),(.063,-.0009,.0063,.0055),
         (.082,.0035,.0056,.0052),(.096,.009,.0063,.0064),
         (.102,.0115,.006,.0057)]
    profile=[(-x,z,w,h) for x,z,w,h in arm[::-1]]+[(0,0,.012,.013)]+arm
    cross=[(1,0),(.74,.74),(.41,1),(-.41,1),(-.74,.74),(-1,0),
           (-.74,-.74),(-.41,-1),(.41,-1),(.74,-.74)]
    p.rings([[(x,w*u,z+h*v) for u,v in cross] for x,z,w,h in profile],TRIM,False)
    for s in (-1,1):
        for side in (-1,1):
            tube(p,GOLD,[(s*x,side*w,z) for x,z,w,h in arm],.00135,5)
            tube(p,GOLD,[(s*x,0,z+side*h) for x,z,w,h in arm],.00107,5)
        # The lily petals have a central fold, a sharp tip and a swept base.
        for lobe in (-1,0,1):
            start=V((s*.097,0,.009))
            end=V((s*(.127-.011*abs(lobe)),0,.026+.013*lobe))
            mid=V((s*.114,0,.010+.019*lobe))
            rows=[]
            for t,w in [(0,.47),(.28,.89),(.61,1),(.85,.51),(1,.041)]:
                v=start*(1-t)**2+mid*(2*t*(1-t))+end*t*t
                axis=((mid-start)*(1-t)+(end-mid)*t).normalized()
                u=V((0,1,0))
                across=axis.cross(u)
                r=w*(.007-.0028*abs(lobe))
                rows.append([v+r*(u*cos(tau*i/6)+.93*across*sin(tau*i/6))
                             for i in range(6)])
            p.rings(rows,TRIM if lobe==0 else GOLD,False)
        p.rod(GOLD,(s*.094,0,.008),(s*.1,0,.011),.007,.008,12)
        for side in (-1,1):
            _jewel(p,s*.109,side*.0057,.014,.0046,side)
    # The écusson at the centre conceals the peened shoulders of the tang.
    p.loft(TRIM,[(-.021,.009,.009),(-.01,.021,.012),
                 (.006,.027,.012),(.011,.025,.01),(.015,.019,.008)],n=10,smooth=False)
    for s in (-1,1):
        p.rod(IRON,(0,s*.01,0),(0,s*.0129,0),.016,.014,12,False)
        tube(p,GOLD,[(.014*cos(tau*i/12),s*.0127,.014*sin(tau*i/12))
                     for i in range(12)],.0016,6,True)
        _jewel(p,0,s*.0128,0,.0109,s)


def _grip(p):
    # A waisted oval grip, bound in two sections. Each turn of the leather
    # overlaps the previous one along a shallow diagonal.
    p.loft(HIDE,[(-.192,.011,.01),(-.101,.0106,.0095),(-.016,.011,.01)],n=14)
    for z,count in [(-.182,11),(-.096,11)]:
        for j in range(count):
            rows=[]
            for h,r in [(0,.0103),(.0013,.0119),(.0072,.011)]:
                rows.append([(r*cos(tau*k/12),r*.91*sin(tau*k/12),
                              z+.0067*j+h+.0018*cos(tau*k/12)) for k in range(12)])
            p.rings(rows,HIDE,True,False)
    for z in (-.185,-.1015,-.019):
        p.loft(TRIM,[(z-.006,.0105,.0105),(z-.004,.013,.012),
                     (z+.004,.013,.012),(z+.006,.011,.01)],n=12)
        p.loft(GOLD,[(z-.002,.0134,.0125),(z+.002,.0134,.0125)],n=12)
    # A wheel pommel with a lobed gilded face and a stone on either side.
    z=-.203
    p.rod(IRON,(0,-.006,z),(0,.006,z),.0209,n=20)
    p.loft(TRIM,[(-.224,.005,.004),(-.221,.007,.006),(-.217,.007,.006)],n=10)
    for s in (-1,1):
        p.rod(TRIM,(0,s*.0058,z),(0,s*.009,z),.021,.017,20)
        p.rod(GOLD,(0,s*.0088,z),(0,s*.01,z),.017,.0155,20)
        p.rod(IRON,(0,s*.0099,z),(0,s*.0105,z),.014,.014,20)
        for k in range(10):
            a=tau*k/10
            p.rod(GOLD,(.008*cos(a),s*.0108,z+.008*sin(a)),
                  (.014*cos(a),s*.0108,z+.014*sin(a)),.0024,.0006,6)
        _jewel(p,0,s*.011,z,.0096,s)


def _width(z):
    # Distal taper of the wooden core underneath the leather.
    return .029-.016*z-.031*max(0,z-.43)


def _sleeve(p,mat,levels):
    """Wrap metal or leather around the blade, leaving the right edge open."""
    rows=[]
    for z,extra in levels:
        w=_width(z)
        d=.009+extra
        # Seat each metal wrap in the hide, without duplicating the inner
        # surface of the core or closing the blade's lateral exit.
        g=.0054 if mat==HIDE else .00725
        inner=-w+(.003 if mat==HIDE else .0009)
        outline=[(w+extra,g),(w+extra,d-.0014),(w-.002,d),(-w+.002,d),
                 (-w-extra,d-.002),(-w-extra,-d+.002),(-w+.002,-d),(w-.002,-d),
                 (w+extra,-d+.0014),(w+extra,-g),(inner,-g),(inner,g)]
        rows.append([(x,y,z) for x,y in outline])
    def uv(v):
        return .50+v.x*11+v.y*7,.041+1.32*v.z
    p.rings(rows,mat,False,True,uv)


def _chape(p):
    # The bottom fifth is closed at the edge to positively retain the tip.
    # The true hollow runs right to the metal block at the end.
    levels=[.535,.557,.591,.633,.651,.668]
    right=[]
    for z in levels:
        x=_width(z)
        right.append([(x-.002,-.006,z),(x+.0004,-.006,z),
                      (x+.0004,.006,z),(x-.002,.006,z)])
    p.rings(right,HIDE,False)
    for z in (.55,.614):
        w=_width(z)
        p.box(TRIM,(w+.0005,0,z),(.003,.016,.009),.001)
        _sleeve(p,TRIM,[(z-.005,.0004),(z-.003,.0017),
                        (z+.003,.0017),(z+.005,.0004)])
    _sleeve(p,TRIM,[(.619,.0001),(.625,.0014),(.649,.0017),(.668,.0016)])
    p.box(TRIM,(_width(.641)+.0007,0,.641),(.003,.013,.046),.001,(0,-2.7,0))
    p.loft(GOLD,[(.667,.013,.011),(.671,.013,.011),
                 (.679,.006,.007),(.681,.0033,.0036)],n=10,smooth=False)
    for s in (-1,1):
        tube(p,GOLD,[(s*.012,.010,.619),(s*.008,.011,.635),
                     (s*.004,.011,.646),(0,.011,.665)],.00115,5)


def _mount(p,z,width):
    # Paired gilt rolls at the edge of a blued locket. Both follow the
    # C-section of the core so the blade clears the mouth and the two bands.
    _sleeve(p,IRON,[(z-width,.0003),(z-width+.002,.0021),
                    (z+width-.002,.0021),(z+width,.0003)])
    for d in (-1,1):
        h=z+d*(width-.0028)
        _sleeve(p,GOLD,[(h-.002,.001),(h-.001,.0031),(h+.001,.0031),(h+.002,.001)])
        x=d*(_width(z)-.005)
        p.rod(TRIM,(x,.011,z),(x,.013,z),.0027,.0021,8)
    _jewel(p,0,.0112,z,.0079,1)
    if z>.1:
        # A leather suspension strap passes underneath the transverse bridge.
        p.box(TRIM,(0,-.019,z),(.039,.0035,.009),.001)
        for s in (-1,1):
            p.box(TRIM,(.018*s,-.014,z),(.004,.009,.01),.001)


def _scabbard(p):
    _sleeve(p,HIDE,[(z,0) for z in [.016,.067,.172,.284,.43,.543,.608,.668]])
    _chape(p)
    # A pair of raised welts conceals the seam of the hide along each face.
    for s in (-1,1):
        for d in (-1,1):
            tube(p,HIDE,[(s*(_width(z)-.0041),.009*d,z)
                         for z in [.023,.43,.614]],.00113,6)
        tube(p,TRIM,[(s*(_width(z)-.0056),.0093,z)
                     for z in [.023,.43,.614]],.00062,5)
    for z,w in [(.033,.017),(.12,.014),(.309,.014)]:
        _mount(p,z,w)
    # Gilt tracery in the leather panels. Paired leaves spring from the
    # extremities of each lozenge and converge on its raised central vein.
    for z,h in [(.078,.028),(.214,.08),(.417,.092),(.578,.019)]:
        w=(_width(z)-.006)*.75
        for s in (-1,1):
            tube(p,TRIM,[(0,.0094,z-h),(.52*w*s,.0094,z-h*.43),
                         (w*s,.0094,z),(.52*w*s,.0094,z+h*.43),
                         (0,.0094,z+h)],.00095,5)
            for d in (-1,1):
                v=V((0,.0091,z+d*h*.18))
                u=v+V((s*w*.44,0,-d*h*.22))
                p.rod(GOLD,v,u,.00045,.00174,5)
                p.rod(GOLD,u,u+V((s*w*.29,0,d*h*.048)),.00174,.00038,5)
        p.rod(TRIM,(0,.0096,z-.003),(0,.0096,z-.61*h),.0017,.0003,6)
        p.rod(TRIM,(0,.0096,z+.003),(0,.0096,z+.61*h),.0017,.0003,6)
        _jewel(p,0,.0095,z,min(.0048,w*.45),1)


def build(sword,scabbard):
    _blade(sword)
    _guard(sword)
    _grip(sword)
    _scabbard(scabbard)
