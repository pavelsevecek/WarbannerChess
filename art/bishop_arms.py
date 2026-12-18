"""A gilt pastoral staff and a flanged field mace for the armored bishop."""
from math import cos, sin, radians, tau
from forge import V, GOLD, TRIM, IRON, SILVER, PLATE, WOOD, HIDE
from soldier import tube, stud


def _turn(p, origin, axis, mat, profile, n=14, smooth=True):
    """Turn successive radii about a local shaft, keeping the wood grain axial."""
    x = V((1,0,0))
    y = axis.cross(x)
    ring = [x*cos(i*tau/n)+y*sin(i*tau/n) for i in range(n)]
    rows = [[origin+h*axis+r*v for v in ring] for h,r in profile]
    uv = None
    if mat == WOOD:
        uv = lambda v: (.045+.97*v.z,.50+(v-origin).x*6+(v-origin).y*8)
    p.rings(rows, mat, smooth, planar=uv)


def _volute(p, base):
    """The crook sweeps out of the socket, circles inward and ends in a lily."""
    along = V((cos(.18),sin(.18),0))
    axis = V((0,0,1))
    front = axis.cross(along)

    def at(x,z):
        return base+x*along+z*axis

    # Centerline of the flattened scroll, drawn as tangent cubic arcs.
    path = []
    last = at(0,.967)
    for a,b,c in [
        ((0,1.004),(-.024,1.013),(-.024,1.060)),
        ((-.024,1.094),(.001,1.121),(.037,1.121)),
        ((.074,1.121),(.096,1.092),(.096,1.061)),
        ((.096,1.036),(.078,1.014),(.051,1.014)),
        ((.03,1.014),(.016,1.03),(.016,1.047)),
        ((.016,1.061),(.027,1.07),(.037,1.07))]:
        u,v,w = at(*a),at(*b),at(*c)
        for i in range(8):
            t = i/8
            path.append(last*(1-t)**3+u*(3*t*(1-t)**2)+v*(3*t*t*(1-t))+w*t**3)
        last = w
    path.append(last)
    rows = []
    last_index = len(path)-1
    for i,a in enumerate(path):
        direction = (path[min(i+1,last_index)]-path[max(i-1,0)]).normalized()
        edge = direction.cross(front)
        width = .010-.006*i/last_index
        rows.append([a+width*(.74*front*cos(tau*k/12)+edge*sin(tau*k/12))
                     for k in range(12)])
    p.rings(rows, TRIM)
    for k in (0,6):
        tube(p,GOLD,[row[k] for row in rows],.00155)
    for k in (3,9):
        tube(p,GOLD,[row[k] for row in rows],.0012)
    # Small sculpted leaves along the outside of the curve.
    for i in (6,9,12,15,18,21,24,27,30):
        start = rows[i][3]
        tangent = (path[i+1]-path[i-1]).normalized()
        out = tangent.cross(front)
        relief = .003 if i>11 else .006
        tip = start+relief*out+tangent*.006
        p.rod(GOLD,start-out*.002,tip,.004,.001,7)
        stud(p,tip,.0018,GOLD)
    # The three petals are pointed and carry a raised central rib.
    start = path[-1]
    for side in (-1,0,1):
        end = at(.077-.012*abs(side),1.07+side*.022)
        direction = (end-start).normalized()
        width = direction.cross(front)*(.008-.003*abs(side))
        leaf = []
        for t,w in [(0,.38),(.27,.65),(.63,1),(.85,.49),(1,.033)]:
            center = start.lerp(end,t)+axis*side*.004*sin(t*tau*.5)
            leaf.append([center+w*(width*cos(tau*i/4)-front*.005*sin(tau*i/4))
                         for i in range(4)])
        p.rings(leaf,GOLD,False)
    p.rod(TRIM,start+along*.003,start+along*.008,.008,.007,10)
    # A second, smaller curl braces the neck of the crook.
    tube(p,GOLD,[at(*q) for q in [(0,.968),(.002,.988),(.008,1.006),
         (.019,1.016),(.032,1.018),(.043,1.015)]],.003)


def crozier(p):
    base = V((-.162,.181,0))
    axis = V((0,0,1))

    def collar(mat,*profile,n=14):
        _turn(p,base,axis,mat,profile,n)

    collar(WOOD,(.038,.0074),(.26,.008),(.56,.0093),(.883,.009))
    collar(IRON,(.018,.004),(.028,.008),(.064,.009),(.069,.008))
    collar(TRIM,(.056,.009),(.058,.01),(.063,.01),(.065,.009))
    collar(HIDE,(.525,.01),(.64,.01))
    for h in (.092,.385,.522,.635,.811):
        collar(TRIM,(h,.01),(h+.003,.011),(h+.009,.011),(h+.012,.01))
        collar(GOLD,(h+.005,.0114),(h+.007,.0114))

    # Faceted reliquary socket with open lancet windows and a fluted foot.
    collar(TRIM,(.845,.01),(.855,.011),(.882,.015),(.888,.021),(.892,.021))
    collar(IRON,(.89,.017),(.901,.01),(.954,.01),(.96,.016),n=8)
    for h in (.886,.895,.95,.958):
        collar(GOLD,(h,.018),(h+.002,.022),(h+.005,.022),(h+.007,.018))
    for k in range(8):
        a = k*tau/8
        def at(h,r,f=0):
            b = a+f*tau/8
            return base+V((r*cos(b),r*sin(b),h))
        p.rod(GOLD,at(.852,.01),at(.887,.019),.001,.0025,5)
        p.rod(TRIM,at(.899,.018),at(.95,.018),.0026,n=7)
        for side in (-1,1):
            tube(p,GOLD,[at(.922,.018),at(.933,.019,.09*side),
                         at(.94,.02,.32*side),at(.944,.02,.5*side)],.0016,5)
        stud(p,at(.943,.02,.5),.0027)
    collar(TRIM,(.961,.02),(.968,.015),(.974,.01),(.98,.01))
    collar(GOLD,(.974,.012),(.978,.012))
    _volute(p,base)


def mace(p):
    """Seven pierced, bevelled iron flanges forged around a hollow steel haft."""
    grip = V((.162,.181,.584))
    tilt = radians(19)
    axis = V((0,sin(tilt),cos(tilt)))

    def collar(mat,*profile,n=14,smooth=True):
        _turn(p,grip,axis,mat,profile,n,smooth)

    collar(IRON,(-.097,.005),(-.094,.011),(-.083,.017),(-.07,.013),
           (-.063,.011),(-.058,.009),n=12,smooth=False)
    collar(TRIM,(-.086,.016),(-.083,.0178),(-.081,.0178),(-.08,.016))
    collar(HIDE,(-.06,.009),(.064,.009))
    for i in range(18):
        h = -.059+.0067*i
        collar(HIDE,(h,.0093),(h+.0058,.0101),n=10)
    for h in (-.064,.053):
        collar(TRIM,(h,.011),(h+.004,.012),(h+.009,.011))
    collar(SILVER,(.06,.011),(.064,.021),(.069,.021),(.072,.013))
    collar(IRON,(.071,.013),(.087,.0105),(.246,.009),(.295,.013),
           (.306,.014),(.398,.012),(.408,.013),n=14,smooth=False)
    for h in (.081,.256,.287,.399):
        collar(TRIM,(h,.011),(h+.004,.014),(h+.008,.014),(h+.011,.011))
    collar(SILVER,(.407,.011),(.41,.014),(.414,.012),(.42,.003))

    # Trace each flange in the radial plane. Turning the perimeter back on
    # itself around the opening creates a real pierced web and cutting bevel.
    outline = [(.009,.3),(.009,.339),(.009,.37),(.009,.396),
               (.019,.396),(.025,.389),(.032,.388),(.043,.376),
               (.047,.364),(.041,.352),(.037,.346),(.033,.341),
               (.029,.328),(.024,.324),(.02,.311),(.016,.3)]
    for k in range(7):
        a = tau*k/7
        radial = V((cos(a),sin(a)*cos(tilt),-sin(a)*sin(tilt)))
        side = axis.cross(radial)
        center = grip+.025*radial+.362*axis
        outer = [grip+r*radial+z*axis for r,z in outline]
        hole = []
        for vertex in outer:
            offset = vertex-center
            u,v = offset.dot(radial)/.005,offset.dot(axis)/.009
            hole.append(center+offset/(u*u+v*v)**.5)
        rows = [[a.lerp(b,w)+d*side for a,b in zip(outer,hole)] for w,d in [
            (1,-.0029),(.21,-.0032),(0,-.0008),(0,.0008),(.21,.0032),
            (1,.0029),(1,-.0029)]]
        p.rings(rows[:2],PLATE,False,False)
        p.rings(rows[1:5],SILVER,False,False)
        p.rings(rows[4:],PLATE,False,False)
