"""Forged weapons and painted round shields in the infantry grip space."""
from math import cos, sin, radians, sqrt, tau
from forge import V, GOLD, TRIM, SILVER, PLATE, IRON, VOID, CLOTH, HIDE, WOOD
from soldier import stud, tube
import bishop_arms


def _grip(roll):
    # Both right hands are closed around the same tilted grip before posing.
    tilt=radians(19)
    axis=V((0,sin(tilt),cos(tilt)))
    x=V((cos(roll),sin(roll)*cos(tilt),-sin(roll)*sin(tilt)))
    y=axis.cross(x)
    def at(h,u=0,v=0):
        return V((.162,.181,.584))+h*axis+u*x+v*y
    return at


def _wrap(p,at,start,end,turns):
    p.rod(HIDE,at(start),at(end),.0105)
    for i in range(turns):
        z=start+(end-start)*i/turns
        p.rod(HIDE,at(z),at(z+.83*(end-start)/turns),.0103,.0116,10)
    for z in (start,end):
        p.rod(TRIM,at(z-.004),at(z+.004),.0125)
        p.rod(GOLD,at(z-.0015),at(z+.0015),.013)


def axe(p):
    """An undercut beard, iron socket, steel edge and two chased knot bands."""
    at=_grip(radians(19))
    p.rod(WOOD,at(-.109),at(.471),.011,.013)
    _wrap(p,at,-.091,.098,17)
    p.rod(IRON,at(-.117),at(-.096),.017,.014)
    p.rod(GOLD,at(-.114),at(-.11),.0175)
    p.rod(HIDE,at(.302),at(.409),.0135)
    for i in range(5):
        p.rod(TRIM,at(.308+i*.018),at(.312+i*.018),.014)
    # Octagonal poll. The eye sits behind the cutting edge, allowing the
    # upper corner to lead the downward stroke on frame 17.
    p.rod(IRON,at(.393),at(.467),.023,.022,10,False)
    p.rod(TRIM,at(.463),at(.47),.021)
    p.rod(WOOD,at(.47),at(.475),.014)
    # Section order is around the forward direction. The bottom of the
    # blade flows out into a hook, leaving an opening under the heel.
    def row(y,bottom,top,w):
        return [at(bottom+(top-bottom)*z,w*x,y) for x,z in
                [(-.72,1),(.72,1),(1,.89),(1,.12),(.75,0),
                 (-.75,0),(-1,.12),(-1,.89)]]
    blade=[row(*profile) for profile in [
        (-.038,.405,.452,.014),(-.03,.401,.457,.018),(0,.397,.461,.02),
        (.025,.409,.461,.016),(.045,.41,.464,.012),
        (.06,.4,.467,.011),(.073,.372,.471,.01),(.082,.337,.474,.0095),
        (.089,.325,.478,.009),(.095,.331,.482,.008)]]
    def curved(f,w):
        def point(t,side):
            h=.331+.151*t+f*(.025*t-.004)
            y=.094+f*(.03+.024*sin(t*2.78))
            return at(h,side*w,y)
        return [point(i/18,side) for side in (-1,1)
                for i in (range(19) if side<0 else range(18,-1,-1))]
    p.rings(blade,IRON,False)
    p.rings([curved(0,.008),curved(.72,.005)],IRON)
    p.rings([curved(.72,.005),curved(1,.0004)],SILVER,True,False)
    for side in (-1,1):
        p.rod(TRIM,at(.434,side*.019),at(.434,side*.024),.012,.01,10)
        stud(p,at(.434,side*.024),.006,GOLD)
        tube(p,GOLD,[at(.34+.15*t,side*.0056,.113+.014*sin(2.78*t))
                     for t in (i/14 for i in range(15))],.0018)
        for phase in (-1,1):
            tube(p,TRIM,[at(.433+.019*phase*sin(t*tau*1.5),
                         side*(.018-.009*t),.016+.079*t)
                         for t in (i/30 for i in range(31))],.0018,5)


def shield(p):
    """A three-part spiral over planks, bound with iron and braided wire."""
    hand=V((-.162,.181,.584))
    a=radians(20)
    right=V((cos(a),sin(a),0))
    front=V((-sin(a),cos(a),0))
    top=V((0,0,1))
    def at(x,z,h=0):
        return hand+x*right+z*top+(.067-.42*(x*x+z*z)+h)*front
    def polar(r,t,h=0):
        return at(r*cos(t),-r*sin(t),h)
    def ring(r,h=0):
        return [polar(r,k*tau/72,h) for k in range(72)]
    def boards(v):
        d=v-hand
        return .5+d.z*2.36,.5+d.dot(right)*2.36
    p.rings([ring(r,h) for r,h in [(.042,-.014),(.105,-.014),(.193,-.014),
             (.193,0),(.151,0),(.111,0),(.073,0),(.039,0)]],WOOD,True,True,boards)
    # Three painted blades sweep around the boss. Both edges of each
    # blade follow the curve of the wood and carry a line of gold wire.
    for i in range(3):
        sides=[[],[]]
        for k in range(15):
            t=k/14
            r=.046+.131*t
            a=tau*i/3+.89*t+.08*sin(t*tau/4)
            start=len(p.verts)
            for j in range(19):
                v=polar(r,a+1.34*j/18,.0013)
                p.verts.append(v)
                if j in (0,18):
                    sides[j//18].append(v)
                if k and j:
                    b=start+j
                    p.face([b-20,b-1,b,b-19],CLOTH,True,boards)
        for line in sides:
            tube(p,TRIM,line,.0023,5)
    for k in range(-3,4):
        x=k*.049
        h=sqrt(.19**2-x*x)
        for depth in (-.014,.0006):
            tube(p,HIDE,[at(x,i*h/12,depth) for i in range(-12,13)],.0012,5)
    # Iron binding wraps around both surfaces. Two interleaved wires
    # alternate above and below at each crossing.
    p.rings([ring(r,d) for r,d in [(.178,-.0146),(.19,-.016),(.195,-.012),
             (.196,-.002),(.193,.004),(.168,.004),(.165,.001)]],IRON,True,False)
    for r in (.168,.191):
        tube(p,TRIM,ring(r,.0043),.0022,6,True)
    for s in (-1,1):
        tube(p,GOLD,[polar(.18+s*.007*sin(12*t),t,.006+.0018*s*cos(12*t))
                     for t in (i*tau/168 for i in range(168))],.0019,5,True)
    for k in range(24):
        stud(p,polar(.18,(k+.5)*tau/24,.005),.0038,TRIM)
    p.rings([ring(r,d) for r,d in [(.066,.001),(.064,.006),(.05,.007),
             (.048,.012),(.042,.027),(.029,.04),(.017,.045),(.004,.046)]],PLATE)
    for r,d in [(.064,.006),(.048,.012),(.019,.045)]:
        tube(p,TRIM,ring(r,d),.0023,6,True)
    for k in range(12):
        stud(p,polar(.057,tau*k/12,.007),.0038,GOLD)
    stud(p,at(0,0,.045),.009,GOLD)
    p.rod(HIDE,hand-top*.062,hand+top*.062,.009)
    for s in (-1,1):
        p.rod(IRON,hand+s*.055*top,at(0,s*.079,-.013),.009,.013)
        p.rod(IRON,at(0,s*.079,-.02),at(0,s*.079,-.013),.019)
        stud(p,at(0,s*.079,-.021),.006,TRIM)


def sword(p):
    """Broad straight double edge, wide fuller, inlaid guard and lobed cap."""
    at=_grip(radians(-27))
    _wrap(p,at,-.062,.043,14)
    profile=[(.049,.021),(.11,.02),(.32,.017),(.431,.015),
             (.481,.012),(.503,.008),(.516,.004),(.52,.0002)]
    rows=[]
    for z,w in profile:
        d=min(.0033,w*.21)
        rows.append([at(z,x*w,d*y) for x,y in
             [(1,0),(.51,1),(.36,.63),(-.36,.63),(-.51,1),(-1,0),
              (-.51,-1),(-.36,-.63),(.36,-.63),(.51,-1)]])
    p.rings(rows,SILVER,False)
    for s in (-1,1):
        # Narrow dark channels and brass lozenges run out before the tip.
        tube(p,IRON,[at(z,0,s*.0014) for z in (.052,.17,.29,.41)],.0018,6)
        for i in range(4):
            h=.076+i*.024
            tube(p,GOLD,[at(h+z,x,s*.003) for x,z in
                 [(0,-.011),(.005,0),(0,.011),(-.005,0)]],.0011,5,True)
    for z,width in [(.052,.058),(-.069,.036)]:
        outline=[(.6,1),(-.6,1),(-1,.55),(-1,-.55),(-.6,-1),(.6,-1),(1,-.55),(1,.55)]
        rows=[]
        for a in (-1,-.94,-.76,0,.76,.94,1):
            r=.01+.003*(abs(a)>.9)
            rows.append([at(z+.005*a*a+r*y,a*width,x*.012) for x,y in outline])
        p.rings(rows,TRIM,False)
        for s in (-1,1):
            for i in range(-3,4):
                u=i*.27
                stud(p,at(z+.005*u*u,u*width,s*.012),.0038,VOID if i%2 else GOLD)
    for i in range(-2,3):
        p.ball(TRIM,at(-.084+.004*abs(i),i*.013),(.009,.011,.019-.003*abs(i)),
               (-19,-11*i,-27),n=12,m=7)
    for s in (-1,1):
        stud(p,at(-.084,0,s*.01),.005,CLOTH)


def staff(p):
    """Carved raven finial with raised pinions and separate gilded feathers."""
    bishop_arms._haft(p)
    bishop_arms._socket(p)
    c=p.pivot+V((0,0,.704))
    def at(x,z,y=0):
        return c+V((x,y,z))
    p.ball(TRIM,at(0,-.08),(.042,.031,.022))
    p.ball(GOLD,at(0,-.021),(.04,.034,.068),n=20,m=14)
    p.ball(GOLD,at(-.009,.045),(.035,.033,.043),n=20,m=14)
    # Hooked bill in profile. Both faces show a raised dark eye.
    rows=[]
    for x,z,r in [(-.025,.05,.02),(-.052,.053,.013),(-.071,.049,.008),
                  (-.08,.039,.005),(-.081,.032,.001)]:
        rows.append([at(x,z+r*cos(t),r*sin(t)) for t in (i*tau/10 for i in range(10))])
    p.rings(rows,TRIM)
    for s in (-1,1):
        stud(p,at(-.023,.058,.028*s),.008,VOID)
        stud(p,at(-.025,.061,.033*s),.003,SILVER)
        for i in range(5):
            z=-.06+.013*i
            tube(p,TRIM,[at(x,z+.008*abs(x)/.02,s*(.034-.006*(x/.02)**2))
                        for x in (-.022,0,.022)],.0023)
        # Fold the wing at the wrist. Long primaries fan out from the
        # heavy shoulder and taper to separate curved gold points.
        def feather(i,short):
            reach=.62 if short else 1
            rows=[]
            for k in range(10):
                t=k/9
                x=.021+.044*t+reach*(.096-.01*i)*t
                z=-.04+.009*i+t*reach*(.162-.03*i)+.028*sin(t*tau*.5)
                w=.019*(1-.97*t**2)
                rows.append([at(s*(x-u*w*.62),z+u*w,.017*short+v*w*.65)
                             for u,v in [(1,0),(.56,1),(-.56,1),(-1,0),
                                         (-.56,-1),(.56,-1)][::-s]])
            p.rings(rows,GOLD if short else TRIM,False)
            tube(p,VOID if short else GOLD,[row[1] for row in rows],.0017,5)
        for layer in (0,1):
            for i in range(6):
                feather(i,layer)
