"""Two-handed bishop's battle staff. Modelled relative to the grip center."""
from math import cos, sin, tau
from forge import V, GOLD, TRIM, IRON, SILVER, PLATE, WOOD, HIDE, PLUME
from soldier import tube


def _turn(p,mat,*levels,n=16,smooth=True):
    rows=[[p.pivot+V((r*cos(tau*i/n),r*sin(tau*i/n),z)) for i in range(n)]
          for z,r in levels]
    uv=None
    if mat==WOOD:
        def uv(v):
            u=v-p.pivot
            return .5+.72*u.z,.48+u.x*8+u.y*7
    p.rings(rows,mat,smooth,planar=uv)


def _band(p,z,r,h):
    _turn(p,TRIM,(z-h,r-.0025),(z-h*.63,r),(z+h*.63,r),(z+h,r-.0025))
    _turn(p,GOLD,(z-.0018,r+.00045),(z+.0018,r+.00045))


def _haft(p):
    # Tapered oak, an iron-shod butt and an octagonal counterweight.
    _turn(p,WOOD,(-.597,.0117),(-.212,.0108),(.200,.0111),(.558,.0133))
    _turn(p,IRON,(-.645,.009),(-.642,.011),(-.631,.011),(-.624,.015),
          (-.592,.016),(-.58,.013),(-.556,.0125),n=12,smooth=False)
    _turn(p,TRIM,(-.635,.011),(-.628,.015),(-.615,.021),(-.605,.021),
          (-.591,.016),n=10,smooth=False)
    _band(p,-.611,.022,.005)
    _band(p,-.574,.015,.006)
    for z in (-.435,-.304,.305,.439):
        _band(p,z,.0148,.006)
    # Low spiral seams on the hide. The grip is unobstructed under both hands.
    _turn(p,HIDE,(-.199,.0118),(.199,.0118))
    for i in range(40):
        z=-.194+i*.0097
        rows=[]
        for dz,r in [(0,.0117),(.0014,.012),(.0097,.0118)]:
            rows.append([p.pivot+V((r*cos(tau*k/12),r*sin(tau*k/12),
                                   z+dz+.0027*cos(tau*k/12))) for k in range(12)])
        p.rings(rows,HIDE,True,False)
    for s in (-1,1):
        _band(p,s*.199,.0155,.008)
        _band(p,s*.216,.0138,.004)

    # Long riveted langets carry blows from the head down into the oak.
    for s in (-1,1):
        rows=[]
        for z,w in [(.326,.001),(.351,.005),(.381,.0035),(.473,.005),(.506,.011)]:
            x=s*(.0111+.006*(z-.2))
            rows.append([p.pivot+V((x+s*u*.0015,w*v,z)) for u,v in
                         [(1,-.7),(1,.7),(-.7,1),(-.7,-1)]][::s])
        p.rings(rows,IRON,False)
        for z in (.353,.417,.468):
            a=p.pivot+V((s*.0133,0,z))
            p.rod(GOLD,a,a+V((s*.0027,0,0)),.0029,.0019,7)


def _socket(p):
    _turn(p,IRON,(.485,.014),(.498,.018),(.524,.019),(.544,.025),
          (.566,.025),(.588,.021),(.628,.016),n=12,smooth=False)
    for z,r,h in [(.495,.018,.006),(.518,.021,.006),(.548,.029,.008),
                  (.569,.03,.006),(.609,.024,.007)]:
        _band(p,z,r,h)
    _turn(p,PLUME,(.551,.026),(.566,.026),n=12,smooth=False)
    # Arched ribs on the gilt socket echo the trim of the mitre.
    for i in range(8):
        def at(z,r,t=0):
            a=tau*(i+t)/8
            return p.pivot+V((r*cos(a),r*sin(a),z))
        p.rod(GOLD,at(.518,.019),at(.545,.027),.0015,.0032,6)
        p.rod(TRIM,at(.558,.024),at(.558,.028),.004,.0024,7)
        p.rod(GOLD,at(.569,.028),at(.592,.027),.0021,n=7)
        for s in (-1,1):
            tube(p,TRIM,[at(.590,.027),at(.596,.026,s*.08),
                         at(.601,.025,s*.27),at(.606,.023,s*.50)],.0016,6)


def _wings(p):
    """Four forged webs, with a pointed negative space through each flange."""
    profile=[(.013,.592),(.014,.613),(.015,.635),(.015,.657),(.012,.683),
             (.026,.693),(.046,.689),(.053,.683),(.060,.666),(.052,.661),
             (.039,.636),(.033,.622),(.028,.608),(.023,.595)]
    for i in range(4):
        angle=tau*(i+.5)/4
        radial=V((cos(angle),sin(angle),0))
        side=V((-sin(angle),cos(angle),0))
        up=V((0,0,1))
        rim=[p.pivot+r*radial+z*up for r,z in profile]
        center=p.pivot+.029*radial+.653*up
        opening=[]
        for v in rim:
            q=v-center
            along=q.dot(up)
            width=(q.dot(radial)-.22*along)/.0095
            rise=along/.024
            opening.append(center+q/(abs(width)**1.45+abs(rise)**1.45)**(1/1.45))
        rows=[[a.lerp(b,f)+d*side for a,b in zip(rim,opening)]
              for f,d in [(1,-.003),(.22,-.005),(0,-.0012),
                          (0,.0012),(.22,.005),(1,.003),(1,-.003)]]
        p.rings(rows[:2],PLATE,False,False)
        p.rings(rows[1:5],SILVER,False,False)
        p.rings(rows[4:6],PLATE,False,False)
        p.rings(rows[5:],IRON,False,False)
        for s in (-1,1):
            tube(p,GOLD,[v+s*.003*side for v in opening],.00112,5,True)


def _cross(p):
    center=p.pivot+V((0,0,.705))
    face=V((0,1,0))
    for i in range(4):
        a=tau*i/4
        axis=V((cos(a),0,sin(a)))
        tangent=axis.cross(face)
        # Deep octagonal arms flare into the silver striking surfaces.
        def arm(mat,profile):
            rows=[]
            for r,w,d in profile:
                rows.append([center+r*axis+w*u*tangent+d*v*face for v,u in
                             [(1,-.68),(1,.68),(.67,1),(-.67,1),
                              (-1,.68),(-1,-.68),(-.67,-1),(.67,-1)]])
            p.rings(rows,mat,False)
        arm(TRIM,[(.004,.023,.017),(.029,.0158,.016),(.043,.014,.015),
                  (.061,.018,.014),(.076,.027,.012),(.082,.027,.010)])
        arm(GOLD,[(.073,.026,.012),(.076,.029,.0135),(.081,.029,.0124)])
        arm(SILVER,[(.080,.028,.012),(.085,.028,.009),(.090,.019,.0025)])
        for s in (-1,1):
            # Recessed crimson or blue enamel panels framed by gold wire.
            rows=[]
            profile=[(.021,.0078,.017),(.040,.0065,.016),
                     (.059,.009,.0147),(.073,.016,.0132)]
            for r,w,d in profile:
                c=center+r*axis+s*d*face
                rows.append([c+w*u*tangent+s*v*face for v,u in
                             [(.0005,-1),(.0005,1),(-.002,1),(-.002,-1)]][::s])
            p.rings(rows,PLUME,False)
            for side in (-1,1):
                tube(p,GOLD,[center+r*axis+side*w*tangent+s*d*face
                             for r,w,d in profile],.00148,6)
            pin=center+.064*axis+s*.014*face
            p.rod(GOLD,pin,pin+s*.002*face,.0045,.0026,8)
    # A large stepped reliquary boss on both faces, with a faceted cabochon.
    p.rod(IRON,center-.018*face,center+.018*face,.028,n=12,smooth=False)
    for s in (-1,1):
        def disk(mat,start,end,r1,r2,n=16):
            p.rod(mat,center+s*start*face,center+s*end*face,r1,r2,n,False)
        disk(GOLD,.017,.021,.029,.026)
        disk(TRIM,.021,.023,.026,.019)
        disk(GOLD,.022,.025,.020,.018)
        disk(PLUME,.0249,.029,.016,.015,10)
        disk(PLUME,.029,.032,.015,.009,10)
        for k in range(12):
            t=tau*k/12
            pos=center+s*.022*face+.023*V((cos(t),0,sin(t)))
            p.rod(SILVER,pos,pos+s*.002*face,.00205,.0013,6)
    # Narrow cap spike above the cross.
    _turn(p,TRIM,(.782,.010),(.791,.011),(.796,.007),n=8,smooth=False)
    _turn(p,SILVER,(.795,.007),(.799,.008),(.82,.0006),n=8,smooth=False)
    _turn(p,TRIM,(.603,.019),(.617,.022),(.632,.016),n=12,smooth=False)


def staff(p):
    _haft(p)
    _socket(p)
    _wings(p)
    _cross(p)
