"""The four fountain courts and connecting water channels of the palace."""
from math import cos, sin, tau
from courtyard import Masonry, GOLD
import garden_plants
import palace

IVORY="efdeb9"
TURQUOISE="139888"
LAPIS="24437d"
POOL=5.62
LEVEL=.071


def surface(water,points):
    start=len(water.verts)
    for x,y in points:
        water.point(x,y,LEVEL,x,y,(1,1,1))
    water.faces.append(tuple(range(start,len(water.verts))))


def basin(rim,water):
    # Mitre each channel at the diagonal where the next quarter turn meets it.
    surface(water,[(-1.88,5.1),(1.88,5.1),(2.12,5.34),(2.12,5.9),
                   (1.88,6.14),(-1.88,6.14),(-2.12,5.9),(-2.12,5.34)])
    surface(water,[(-.2,6.14),(.2,6.14),(.2,8.2),(-.2,8.2)])
    for s in (-1,1):
        surface(water,[(2.12*s,5.47),(5.47*s,5.47),(5.77*s,5.77),(2.12*s,5.77)][::s])

    # Each strip runs counterclockwise, with the edge facing the water first.
    def border(a,b,c,d):
        ring=[d,c,b,a]
        for z,h,color in ((0,.084,LAPIS),(.084,.019,TURQUOISE),(.103,.032,IVORY)):
            rim.solid([[(x,y,t) for x,y in ring] for t in (z,z+h)],color)
    border((-1.88,5.1),(1.88,5.1),(1.93,4.99),(-1.93,4.99))
    # Cap the channel at the pavilion threshold. The little tiled bridge
    # stays in place when the near gallery is hidden by the play camera.
    rim.box(0,8.05,.0,1.22,.4,.148,IVORY)
    rim.box(0,8.05,.148,1.08,.29,.01,LAPIS)
    for i in range(-3,4):
        x=.15*i
        rim.solid([[(x-.064,8.05,z),(x,7.95,z),(x+.064,8.05,z),(x,8.15,z)]
                   for z in (.158,.165)],TURQUOISE if i%2 else GOLD)
    for s in (-1,1):
        def side(a,b,c,d):
            border(*[(x*s,y) for x,y in (a,b,c,d)[::s]])
        side((1.88,5.1),(2.12,5.34),(2.23,5.29),(1.93,4.99))
        side((2.12,5.34),(2.12,5.47),(2.23,5.36),(2.23,5.29))
        side((2.12,5.47),(5.47,5.47),(5.36,5.36),(2.23,5.36))
        side((5.77,5.77),(2.12,5.77),(2.23,5.88),(5.88,5.88))
        side((2.12,5.77),(2.12,5.9),(2.23,5.95),(2.23,5.88))
        side((2.12,5.9),(1.88,6.14),(1.93,6.25),(2.23,5.95))
        side((1.88,6.14),(.2,6.14),(.31,6.25),(1.93,6.25))
        side((.2,6.14),(.2,8.2),(.31,8.2),(.31,6.25))
        # Low limestone curbs around the rose beds.
        for x,y,w,d in ((3.61,5.09,2.47,.455),(3.99,6.62,3.64,1.29)):
            rim.box(s*x,y,0,w,d,.057,IVORY)
            rim.box(s*x,y,.057,w-.066,d-.068,.005,"574338")
    rim.box(6.8,6.8,0,1.54,1.54,.057,IVORY)


def fountain(stone,water):
    # A fluted foot, shallow scalloped dish and brass nozzle.
    def course(z,h,r1,r2,color,flute=0):
        rows=[]
        for height,r in ((z,r1),(z+h,r2)):
            row=[]
            for i in range(32):
                a=tau*i/32
                d=r*(1-flute*(i%2))
                row.append((d*cos(a),POOL+d*sin(a),height))
            rows.append(row)
        stone.solid(rows,color)
    course(0,.134,.24,.24,LAPIS)
    course(.134,.032,.25,.235,IVORY)
    course(.166,.076,.18,.095,GOLD)
    course(.242,.13,.095,.125,TURQUOISE,.18)
    course(.372,.032,.139,.139,GOLD)
    course(.404,.104,.13,.296,IVORY,.1)
    course(.508,.024,.296,.296,LAPIS,.1)
    course(.532,.019,.306,.306,GOLD,.1)
    course(.551,.063,.076,.044,TURQUOISE)
    course(.614,.028,.052,.052,GOLD)

    # A jet follows a parabola under gravity. Its blue vertex flag and travel
    # time let the pool shader move glints from the nozzle to the splash.
    for i in range(8):
        a=tau*i/8+tau/16
        u,v=cos(a),sin(a)
        for j in range(17):
            start=len(water.verts)
            t=j/16
            reach=.032+.45*t
            height=.628+.99*t-1.57*t*t
            slope=(.99-3.14*t)/.45
            for k in range(6):
                b=tau*k/6
                r=.014*(1.-.43*t)
                rise=r*sin(b)/(1+slope*slope)**.5
                d=reach-rise*slope
                water.point(u*d-v*r*cos(b),POOL+v*d+u*r*cos(b),height+rise,t,k/6,(0,0,1))
                if j:
                    x,y=start+k,start+(k+1)%6
                    water.faces.append((x-6,y-6,y,x))


def build():
    palace.build()
    garden_plants.build()
    rim,stone,water=Masonry(),Masonry(),Masonry()
    for _ in range(4):
        basin(rim,water)
        fountain(stone,water)
        rim.turn()
        stone.turn()
        water.turn()
    rim.finish("PoolEdges")
    stone.finish("Fountains")
    water.finish("GardenWater")
