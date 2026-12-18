"""An oak battering ram with iron trunnions and a cast ram's head."""
from math import cos, sin, tau
from forge import V, IRON, SILVER, PLATE, VOID, TRIM, GOLD, WOOD, STONE
from soldier import tube


HEIGHT = .410
SPAN = .193
PIVOT = .715
PIN = .091


def _suspension(p, y):
    # Double cheek clevis and removable upper pin. The lower pin is fixed to
    # the log, so the last chain link can turn freely around the trunnion.
    top = .669
    for side in (-1, 1):
        x = PIN*side
        for dx in (-.0105, .0105):
            p.box(IRON, (x+dx,y,.684), (.008,.026,.053), .003)
        p.rod(SILVER, (x-.018,y,top), (x+.018,y,top), .007, n=10)
        p.rod(TRIM, (x+side*.016,y,top), (x+side*.020,y,top), .009, .008, 8)

        # Alternate through the pin and across it. The pitch leaves one wire
        # diameter inside the next link at each bearing surface.
        count = 9
        wire = .0036
        pitch = (top-HEIGHT+.014)/count
        radius = .0108
        run = pitch/2+wire-radius
        for i in range(count):
            z = HEIGHT-.007+pitch*(i+.5)
            along = V((0,1,0)) if i%2 == 0 else V((1,0,0))
            path = []
            for end in (1,-1):
                for k in range(5):
                    a = tau*k/8
                    path.append(V((x,y,z+end*(run+radius*sin(a))))
                                +along*(end*radius*cos(a)))
            tube(p, IRON, path, wire, n=5, closed=True)


def _log(p):
    # A hewn trunk with a distinct growth-ring map on the sawn end.
    n = 16
    rows = []
    for y,r in [(-.290,.060),(-.282,.065),(-.2,.065),(-.04,.064),
                (.097,.064),(.19,.065),(.39,.065)]:
        ring = []
        for i in range(n):
            a = tau*(i+.5)/n
            size = r+.0012*sin(5*a+3*y)+.00085*cos(3*a-5*y)
            ring.append(V((size*cos(a),y,HEIGHT-size*sin(a))))
        rows.append(ring)
    base = len(p.verts)
    p.verts.extend(v for row in rows for v in row)
    p.face(list(reversed(range(base,base+n))), STONE, False,
           lambda v: (.5+v.x*7.2,.5+(v.z-HEIGHT)*7.2))
    for j in range(len(rows)-1):
        for i in range(n):
            a = base+j*n+i
            b = base+j*n+(i+1)%n
            # Unwrap the length of the log along the grain of the oak.
            v0, v1 = rows[j][i], rows[j][(i+1)%n]
            axis = (v1-v0).normalized()
            p.face([a,b,b+n,a+n], WOOD, False,
                   lambda v: (.025+.94*(i+(v-v0).dot(axis)/.025)/n, .44+v.y*1.34))


def _ironwork(p):
    def radial(a):
        return V((cos(a),0,-sin(a)))

    def collar(mat, profile):
        p.rings([[V((0,y,HEIGHT))+r*radial(tau*(k+.5)/16)
                  for k in range(16)] for y,r in profile], mat, False)

    for y,half,r in [(-.269,.012,.071),(-SPAN,.022,.075),
                     (-.008,.012,.070),(SPAN,.022,.075),(.352,.017,.074)]:
        collar(IRON, [(y-half,r-.009),(y-half+.003,r),
                      (y+half-.003,r),(y+half,r-.009)])
        if abs(y) == SPAN:
            for s in (-1,1):
                p.rod(IRON, (s*.069,y,HEIGHT), (s*.081,y,HEIGHT), .022,.017,10)
                p.rod(SILVER, (s*.078,y,HEIGHT), (s*.106,y,HEIGHT), .007,n=10)
                p.rod(TRIM, (s*.098,y,HEIGHT), (s*.105,y,HEIGHT), .014,.013,10)
                p.rod(IRON, (s*.104,y,HEIGHT), (s*.109,y,HEIGHT), .009,.008,6)
        for i in range(8):
            if abs(y) == SPAN and i%4 == 0:
                continue
            axis = radial(i*tau/8)
            center = V((0,y,HEIGHT))+(r-.002)*axis
            p.rod(TRIM if half>.014 else SILVER, center, center+.004*axis, .005,.003,6)

    # Long straps key the socket into the trunk below the retaining hoops.
    for i in range(4):
        angle = i*tau/4
        axis, width = radial(angle), radial(angle+tau/4)
        rows = []
        for y,w in [(.091,.003),(.110,.012),(.248,.012),(.362,.025)]:
            center = V((0,y,HEIGHT))
            rows.append([center+axis*a+width*b for a,b in
                         [(.060,-w),(.067,-w),(.067,w),(.060,w)]])
        p.rings(rows,IRON,False)
        for y in (.114,.279):
            pt = V((0,y,HEIGHT))+.066*axis
            p.rod(SILVER,pt,pt+.005*axis,.005,.003,6)
    collar(PLATE,[(.362,.065),(.374,.071),(.394,.072),(.420,.065)])
    collar(TRIM,[(.372,.069),(.375,.074),(.381,.074),(.383,.070)])
    collar(IRON,[(.389,.069),(.395,.075),(.407,.075),(.414,.065)])


def _horn(p, side):
    # A deeply fluted bronze casting sweeps out from the poll, curls behind
    # the ear, then returns forward under the cheek in a narrowing spiral.
    def center(t):
        a = .62+6.38*t
        rad = .070-.044*t**1.8
        x = .029+.067*(1-(1-t)**5)
        return V((side*x,.462+rad*cos(a),.411+rad*sin(a)))

    rows = []
    count = 16
    for k in range(3*count+1):
        t = k/(3*count)
        at = center(t)
        axis = (center(min(t+.001,1))-center(max(t-.001,0))).normalized()
        z = axis.cross(V((side,0,0))).normalized()
        x = z.cross(axis)
        radius = (.028*(1-t)**.86+.0018)*(.87 if k%3 == 0 else 1)
        row = []
        for j in range(10):
            a = tau*j/10
            r = radius*(1+.065*cos(3*a+t*2))
            row.append(at+r*(x*cos(a)+z*sin(a)))
        rows.append(row)
    p.rings(rows,TRIM)


def _casting(p):
    # Successive transverse sections follow the rounded forehead, deep jaw,
    # and downturned nose. The end is a solid, chamfered iron striking shoe.
    rows = []
    for y,w,top,bottom in [
        (.400,.066,.475,.345),(.435,.062,.471,.350),(.474,.063,.480,.350),
        (.501,.059,.478,.354),(.524,.051,.464,.361),(.540,.042,.453,.366),
        (.562,.033,.441,.371),(.583,.035,.431,.371),(.603,.040,.430,.371)]:
        row = []
        for k in range(20):
            a = tau*k/20
            x = w*cos(a)*(1-.19*max(0,sin(a)))
            z = (top+bottom)/2-(top-bottom)*.5*sin(a)
            if y > .510 and z > .415:
                z += .006*max(0,1-abs(x)/.018)
            row.append((x,y,z))
        rows.append(row)
    p.rings(rows,PLATE)

    # Narrow raised rib running over the poll and down the nasal bridge.
    ridge = []
    for y,z,w in [(.407,.475,.010),(.435,.471,.010),(.474,.480,.012),
                  (.501,.478,.021),(.524,.470,.010),(.540,.459,.007),
                  (.562,.447,.005),(.580,.437,.001)]:
        ridge.append([(x*w,y,z+h) for x,h in [
                      (0,-.010),(-1,-.003),(-.68,.0025),(0,.006),
                      (.68,.0025),(1,-.003)]])
    p.rings(ridge,TRIM,False)

    for s in (-1,1):
        _horn(p,s)
        # Recessed eye with a raised brow, chased cheek line and nostril.
        rot = (-15,0,31*s)
        p.ball(VOID,(s*.041,.533,.433),(.006,.015,.009),rot,10,5)
        p.ball(GOLD,(s*.044,.535,.433),(.005,.010,.005),rot,9,5)
        brow = []
        for y,x,z,w in [(.505,.056,.450,.017),(.523,.051,.448,.019),
                        (.542,.038,.441,.016),(.554,.027,.433,.009)]:
            row = [(s*(x+w*u),y,z+w*v) for u,v in [
                   (-1,-.45),(-1,.72),(-.60,.70),(.08,.10),(.04,-.21)]]
            brow.append(row[::s])
        p.rings(brow,PLATE)
        tube(p,SILVER,[(s*.051,.520,.417),(s*.045,.534,.410),
                       (s*.032,.561,.399),(s*.033,.581,.394)],.0027,6)
        p.ball(IRON,(s*.032,.581,.415),(.003,.009,.005),(-22,12*s,0),9,5)

    # Proud edges catch the light around a flat, battered contact face.
    shoe = []
    for y,w,h in [(.591,.036,.030),(.598,.043,.035),
                  (.612,.043,.035),(.620,.035,.028)]:
        shoe.append([(w*x,y,.401+h*z) for x,z in [
            (1,-.5),(.62,-1),(-.62,-1),(-1,-.5),
            (-1,.5),(-.62,1),(.62,1),(1,.5)]])
    p.rings(shoe[:3], IRON, False, False)
    p.rings(shoe[2:], SILVER, False, False)
    start = len(p.verts)-8
    p.face(list(range(start,start+8)),PLATE)


def suspended_log(joint):
    for d,label in [(-1,'Rear'),(1,'Front')]:
        sling = joint(('sling',d),'Sling_'+label,(0,d*SPAN,PIVOT),'chassis')
        _suspension(sling,d*SPAN)
    ram = joint('ram','Battering_ram',(0,SPAN,HEIGHT),('sling',1))
    _log(ram)
    _ironwork(ram)
    return ram


def build(joint):
    _casting(suspended_log(joint))
