"""High king with a boar finial and triple spiral embroidered on the train."""
from math import sin, cos, pi
from forge import V, TAU, GOLD, TRIM, CLOTH, HIDE, PLUME, WOOD, VOID, PLATE, SILVER
from soldier import tube, shell, stud, edge
from queen_hair import _scalp, _lock
from king_robes import train_point, outer
from celts_ornament import GREEN, AMBER, COPPER, triskele, plaid
from celts_royals import FRONT, UP, clear, copper, braid, torc, circlet
import king


def crown(p):
    _scalp(p)
    # Locks swept back from the temples. The heavy side plaits clear the beard.
    for i in range(-9,10):
        a=i*pi/16
        path=[]
        for k in range(12):
            t=k/11
            w=.057+.021*sin(t*2)
            x=w*sin(a)+.004*sin(10*t+i)
            y=-w*cos(a)-.016*t+.007*cos(8*t+i*.68)
            z=.956-t*(.153+.021*cos(3*a)+.006*sin(4*i))
            path.append((1000*x,1000*y,1000*z,10-8*t**6))
        _lock(p,path,i,.92,8,2)
    for s in (-1,1):
        braid(p,lambda t:V((s*(.047+.023*t),.017+.024*t*t,.938-.116*t)),.008,3)
    copper(p,True)
    circlet(p,.062,True)


def beard(j):
    portrait=j["head"]
    brush=j["beard"]
    for s in (-1,1):
        for i in range(3):
            # The long moustache curls up beyond both corners of the mouth.
            knots=[(4,59,893,2),(17,66,891,4.2),(29,68,881,5.5),
                   (42,59,879,4.5),(55,51,883,3),(62,46,892,.24)]
            _lock(portrait,[(s*x,y+2*i,z-2*i,w) for x,y,z,w in knots],i,.85)
        def line(t):
            return V((s*(.023-.012*t),.064+.068*t+.014*sin(pi*t),.863-.105*t))
        braid(brush,line,.009,3)
    copper(portrait,True)
    copper(brush,True)


def shoulders(p):
    # A short, shaggy shoulder wrap held shut with a large enamel pin.
    def fall(a,v,k):
        v.z+=.04*sin(a)**2-.013*cos(2*a)
        return v
    rows=shell(p,PLUME,[(.7,.157,.121),(.731,.175,.128),(.765,.154,.12),
               (.787,.117,.095),(.799,.089,.069)],fall,n=64,cap=False)
    edge(p,rows[0],.005,TRIM)
    for i in range(64):
        q=rows[0][i]
        p.rod(GOLD,q,q-UP*(.009+.006*(i%2)),.004,.001,n=6)
    for s in (-1,1):
        for i in range(32):
            a=i*pi/32
            q=V((s*.169*sin(a),.126*cos(a),.757+.043*sin(a)**2))
            p.ball(PLATE,q,(.019,.02,.029+.006*sin(4*i)),(-20*cos(a),s*16*sin(a),0),n=10,m=6)
            p.rod(PLATE,q,q+V((s*.013*sin(a),.014*cos(a),-.045-.008*sin(6*i))),.014,.001,n=7)
    torc(p,.088,.128,.10)
    triskele(p,(-.109,.111,.759),.044,(-.45,1,.18))
    # A rolled strap passes beneath the free end of the cloak.
    tube(p,HIDE,[(-.112,.094,.753),(-.042,.118,.684),(.016,.114,.65),
                 (.091,.087,.602),(.119,.03,.585)],.012)
    triskele(p,(.01,.122,.655),.023)


def standard(p):
    def at(x,y,z):
        return p.pivot+V((x,y,z))
    p.rod(HIDE,at(0,0,-.123),at(0,0,.30),.014,.011,n=18)
    for z in (-.115,-.058,.054,.128,.235,.254,.277):
        p.rod(GOLD,at(0,0,z-.006),at(0,0,z+.006),.017,n=20)
        p.rod(GREEN,at(0,0,z-.002),at(0,0,z+.002),.0178,n=20)
    for i in range(3):
        tube(p,GOLD,[at(.012*sin(a),.012*cos(a),.131+.098*k/48)
            for k,a in enumerate(TAU*(i/3+j*2/48) for j in range(49))],.002)
    p.ball(TRIM,at(0,0,-.132),(.022,.023,.023))
    p.ball(GREEN,at(0,0,-.145),(.013,.014,.018))
    # Cast boar above a double plinth. The belly is the scepter's impact point.
    p.box(TRIM,at(-.006,0,.286),(.137,.039,.013),.004)
    p.box(GOLD,at(-.006,0,.294),(.146,.043,.009),.003)
    p.ball(COPPER,at(-.011,0,.346),(.073,.036,.041),n=24,m=12)
    p.ball(GOLD,at(.032,0,.353),(.042,.039,.046),n=18)
    p.ball(GOLD,at(.073,0,.344),(.044,.024,.023),(0,22,0),n=18)
    p.rod(TRIM,at(.103,0,.33),at(.115,0,.335),.018,.021,n=16)
    for s in (-1,1):
        for x in (-.051,.04):
            p.rod(GOLD,at(x,s*.014,.337),at(x+.008,s*.014,.298),.012,.007)
        stud(p,at(.074,s*.022,.356),.0047,VOID)
        p.rod(GOLD,at(.051,s*.01,.362),at(.036,s*.027,.398),.012,.001)
        tube(p,SILVER,[at(.092,s*.012,.33),at(.096,s*.023,.342),
                       at(.089,s*.026,.356)],.0047)
        triskele(p,at(-.019,s*.036,.347),.026,(0,s,0))
    for i in range(13):
        t=i/12
        x=.047-.113*t
        p.rod(TRIM,at(x,0,.379-.024*t),at(x-.018,0,.406+.017*sin(pi*t)-.033*t),.01,.001,7)
    tube(p,GOLD,[at(x,0,z) for x,z in [(-.074,.355),(-.091,.376),(-.102,.369),
         (-.1,.357),(-.089,.358),(-.091,.367)]],.0046)


def train(p):
    plaid(p,lambda u,t:train_point((2*u-1)*.895,.021+.889*t,.0036),4,8,True)
    def at(x,z):
        return train_point(x,.476-.224*z,.012)
    for r,m,w in [(.735,TRIM,.009),(.698,GOLD,.005),(.632,GOLD,.004)]:
        tube(p,m,[at(r*cos(a),r*sin(a)) for a in (i*TAU/100 for i in range(100))],w,8,True)
    # Three spirals grow from a single center on the folded wool.
    for i in range(3):
        a=TAU*i/3
        path=[]
        for k in range(90):
            t=k/89
            b=a+TAU*t*1.29
            r=.316-.274*t
            path.append(at(.316*sin(a)-r*sin(b),.316*cos(a)-r*cos(b)))
        tube(p,TRIM,path,.009,8)
        tube(p,GOLD,[q-FRONT*.005 for q in path],.006,8)
        stud(p,path[-1],.014,AMBER)


def decorate(j):
    beard(j)
    # A panel of the clan cloth hanging from the girdle.
    def apron(u,t):
        a=(u-.5)*(.64+.27*t)
        return outer(a,.56-.348*t)+V((sin(a),cos(a),0))*.007
    p=j["gown"]
    plaid(p,apron,2,4)
    for u in (0,1):
        tube(p,GOLD,[apron(u,i/36) for i in range(37)],.003)
    for i in range(21):
        q=apron(i/20,1)
        p.rod(TRIM,q,q-UP*(.02+.008*(i%2)),.003,.0018,n=5)
    triskele(j["hips"],(0,.136,.573),.03)
    for s in (-1,1):
        # Replace the pleated cuffs with fitted wool and chased bronze.
        fore=clear(j["fore",s])
        a,b=fore.pivot,j["hand",s].pivot
        fore.ball(CLOTH,a,(.038,.04,.04))
        fore.rod(CLOTH,a,b,.039,.022,n=24)
        for i,m in enumerate((GOLD,GREEN,COPPER,GREEN,GOLD)):
            fore.rod(m,a.lerp(b,.27+.121*i),a.lerp(b,.391+.121*i),.041-.0026*i,.039-.0026*i,n=24)
        triskele(fore,a.lerp(b,.58)+V((s*.033,0,0)),.024,(s,0,0))


def build():
    king.build(collar=shoulders,crown=crown,scepter=standard,emblem=train,decorate=decorate)
