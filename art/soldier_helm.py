"""One-piece crested sallet, overlapping visor and separate lower face defense."""

from math import cos, pi, sin

from forge import HIDE, IRON, JADE, PLATE, SILVER, TAU, TRIM, V, VOID


def _bowl(p):
    # The brow stays high across the face, then drops sharply around the ears.
    # The back sweeps out over the nape, well clear of the neck when looking up.
    # Each row specifies brow height, half-width, fore/aft radii, ear drop,
    # additional drop at the tail, and height of the forged median ridge.
    profile = [
        (.9455, .0590, .0790, .1210, .046, .010, .000),
        (.9462, .0610, .0810, .1230, .046, .010, .000),
        (.9480, .0610, .0815, .1225, .046, .010, .000),
        (.9500, .0598, .0785, .1170, .046, .010, .000),
        (.9520, .0582, .0770, .1020, .041, .008, .001),
        (.9560, .0579, .0755, .0870, .036, .006, .002),
        (.9610, .0575, .0720, .0800, .029, .004, .003),
        (.9710, .0550, .0650, .0740, .023, .003, .004),
        (.9810, .0505, .0550, .0680, .017, .002, .005),
        (.9900, .0440, .0450, .0600, .011, .001, .006),
        (.9980, .0350, .0340, .0500, .008, .000, .006),
        (1.004, .0250, .0240, .0370, .005, .000, .006),
        (1.009, .0130, .0130, .0210, .002, .000, .006),
        (1.012, .0020, .0020, .0030, .000, .000, .006),
    ]

    def point(a, row):
        z, width, front, back, drop, tail, ridge = row
        c = cos(a)
        x = -width*sin(a)
        y = .013 + front*c - (back-front)*max(0., -c)**3
        side = min(1., max(0., (.62-c)/.79))
        z -= drop*side*side*(3.-2.*side) + tail*max(0., -c)**2
        # A narrow, pinched comb, with a shallow hollow on either side.
        z += ridge*max(0., 1.-abs(x)/.011)**2
        return x, y, z

    angles = [i*TAU/56 for i in range(56)]
    rows = [[point(a,row) for a in angles] for row in profile]
    p.rings(rows[:4], SILVER, caps=False)
    p.rings(rows[3:], PLATE, caps=False)
    p.rings([[(x*.95,y*.95,z+.0025) for x,y,z in rows[0]],rows[0]],IRON,caps=False)
    p.ball(PLATE,(0,.012,1.016),(.0028,.0038,.002),n=8,m=4)

    # Two articulated lames protect the back of the neck. Their narrow ends
    # disappear under the pivots, wider lower ends follow the flared tail.
    for k in range(2):
        def lame(t, flare):
            pts = []
            for i in range(33):
                a = 1.43 + (TAU - 2.86)*i/32
                x, y, z = point(a,profile[1])
                c = max(0.,-cos(a))
                f = 1.-.04*k + flare
                pts.append((x*f,.013+(y-.013)*(.959+flare+.031*k),
                            z+.008-(k+t)*(.009+.004*c)))
            return pts
        rows = [lame(1,-.004),lame(.94,.004),lame(.8,.002),lame(.54,-.02),lame(0,-.045)]
        # Close the inner return at each temple.
        for row in rows:
            row.extend([(x*.948,y*.95,z+.0004) for x,y,z in reversed(row[:])])
        p.rings(rows[:3], SILVER, caps=False)
        p.rings(rows[2:], PLATE, caps=False)

    # Shallow, peened liner rivets follow the swept-back forging.
    for a in (0.,.52,-.52,1.92,-1.92,2.31,-2.31,2.67,-2.67,pi):
        x,y,z = point(a,profile[5])
        p.ball(TRIM,(x,y,z),(.002,.002,.002),n=7,m=4)


def _visor(p):
    # The face plate rises into a pair of cheek arms. The pierced breaths are
    # real apertures with dark inner returns, cut into a curved, ridged visor.
    def surface(a, row, inset=0.):
        z, width, reach, point = row
        c = cos(a)
        cheek = (abs(a)/1.57)**3
        x = -(width-inset)*sin(a)
        y = .013+(reach-inset)*c+point*max(0.,1.-abs(a)/.91)**2
        top = (z-.891)/.047
        z += (1.-top)*.035*cheek + top*.014*min(1.,(abs(a)/1.24)**5)
        return V((x,y,z))

    # Lower edge, rolled lip, lower/upper edges of the pierced register,
    # and an upper ledge standing clear of the brow to form the sight slit.
    profile = [
        (.8910,.0525,.0600,.010),
        (.8920,.0545,.0630,.010),
        (.8940,.0550,.0640,.011),
        (.8980,.0560,.0650,.013),
        (.9040,.0580,.0670,.016),
        (.9195,.0615,.0745,.021),
        (.9250,.0620,.0760,.022),
        (.9300,.0620,.0765,.020),
        (.9355,.0620,.0775,.015),
        (.9370,.0620,.0780,.014),
        (.9380,.0615,.0760,.013),
        (.9375,.0600,.0730,.010),
    ]
    half = [.065,.135,.186,.264,.315,.393,.444,.522,.573,.651,.702,
            .806,.915,1.03,1.15,1.27,1.4,1.52,1.625]
    angles = [-a for a in reversed(half)] + [0.] + half
    cols = len(angles)
    idx = len(p.verts)
    p.verts.extend(surface(a,row) for row in profile for a in angles)
    for j in range(len(profile)-1):
        for i in range(cols-1):
            n = idx + j*cols+i
            corners = [n,n+1,n+1+cols,n+cols]
            slot = min(abs(angles[i]),abs(angles[i+1])) in half[1:10:2]
            if slot and j == 4:
                start = len(p.verts)
                p.verts.extend(surface(angles[u],profile[v],.005) for u,v in
                               [(i,j),(i+1,j),(i+1,j+1),(i,j+1)])
                for k in range(4):
                    q = (k+1)%4
                    p.face([corners[k],corners[q],start+q,start+k],IRON)
                p.face([start,start+1,start+2,start+3],VOID)
            else:
                p.face(corners, SILVER if j in (0,1,8,9) else PLATE, True)

    for side in (-1,1):
        for row in (2,7):
            p.ball(TRIM,surface(side*.906, profile[row]),(.0019,)*3,n=7,m=4)
        # Recessed washer behind each pivot, with an upset brass center pin.
        def pivot(x, end, radius, mat):
            p.rod(mat,(side*x,.014,.937),(side*end,.014,.937),radius,n=16)
        pivot(.055,.0628,.0108,IRON)
        pivot(.0628,.0646,.0091,SILVER)
        pivot(.0646,.0655,.0067,IRON)
        p.ball(TRIM,(side*.0655,.014,.937),(.002,.0044,.0044),n=9,m=5)
    # Retaining catch on the wearer's right.
    p.rod(IRON,(-.058,.039,.924),(-.066,.039,.924),.0035,n=10)
    p.rod(TRIM,(-.066,.039,.924),(-.066,.052,.919),.002,.0015,n=8)


def helmet(p):
    """Add all helmet parts in the soldier's rest space, facing +Y."""
    # Under the slit the padded coif is deliberately several millimeters back.
    p.loft(VOID,[(.874,.045,.053,0,.019),(.899,.053,.058,0,.018),
                 (.918,.051,.060,0,.017),(.946,.051,.066,0,.014),
                 (.958,.044,.055,0,.014),(.985,.031,.039,0,.012)],n=32)
    p.loft(JADE,[(.849,.053,.055,0,.013),(.862,.051,.054,0,.013),
                 (.881,.050,.051,0,.014),(.908,.053,.052,0,.013)],n=32)
    # The bevor wraps the chin and overlaps both the gorget and visor.
    p.loft(HIDE,[(.856,.052,.052,0,.013),(.861,.052,.055,0,.014)],n=32)
    p.loft(PLATE,[(.861,.052,.055,0,.014),(.864,.053,.057,0,.015),
                  (.877,.054,.059,0,.018),(.889,.055,.062,0,.020)],n=32)
    p.loft(SILVER,[(.889,.055,.062,0,.020),(.892,.055,.062,0,.020)],n=32)
    _bowl(p)
    _visor(p)
