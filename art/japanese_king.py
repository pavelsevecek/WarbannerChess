"""Shogun in a ribbed kabuto with gilded kuwagata and a lacquered gunbai."""
from math import sin, cos, pi
from forge import TAU, V, WOOD, HORSE, PLATE, VOID, IRON, GOLD, TRIM, FELT, CLOTH, PLUME
from soldier import shell, edge, tube, stud
from eastern_royals import livery
from japanese_royals import UP, mon, lames, sode
from king_robes import outer, train_point
import king


def kabuto(p):
    dome=shell(p,VOID,[(.946,.069,.074),(.956,.076,.079),(.972,.076,.079),
               (.993,.069,.073),(1.016,.053,.057),(1.028,.038,.039),
               (1.036,.021,.022)],n=64)
    for k in range(0,64,4):
        tube(p,TRIM,[row[k] for row in dome],.00235,6)
        for i in (2,3,4):
            stud(p,dome[i][k],.0027,GOLD)
    for i in (1,6):
        edge(p,dome[i],.0035,GOLD)
    for i in range(3):
        z=1.033+i*.006
        r=.021-.005*i
        p.rod(TRIM if i==1 else GOLD,(0,0,z),(0,0,z+.006),r,r*.89,n=16)
    # The flared neck curtain leaves the front of the face open.
    def nape(u,t,d):
        a=u*(2.12+.19*t)
        r=.131-.063*t+.008*t*t+d
        return V((-sin(a)*r,-cos(a)*r,.86+.095*t+.025*u*u*(1-t)))
    lames(p,nape,5,48,16)
    # Visor curves down over the brow and folds up at both temples.
    rows=[]
    for i in range(29):
        a=(i/14-1)*1.18
        rows.append([V((r*sin(a),r*cos(a),z+.008*sin(a)**2)) for r,z in
                     [(.057,.951),(.094,.949),(.096,.954),(.074,.963),(.057,.966)]])
    p.rings(rows,VOID)
    tube(p,GOLD,[row[2] for row in rows],.0026)
    for s in (-1,1):
        p.box(IRON,(s*.078,.049,.949),(.054,.015,.061),.006,(8,-s*27,-s*27))
        mon(p,(s*.082,.057,.95),.021,(s*.45,1,.1))
        # Ridged gilt blades curve outwards then hook up over the bowl.
        rows=[]
        for x,y,z,w,tilt in [(.006,.08,.968,.016,.12),(.049,.083,.982,.019,.46),
                  (.084,.075,1.007,.019,1.01),(.107,.058,1.047,.018,1.29),
                  (.121,.033,1.087,.016,1.58),(.127,.009,1.124,.01,1.71),
                  (.125,-.006,1.16,.0008,1.98)]:
            c=V((s*x,y,z))
            side=V((-s*sin(tilt),0,cos(tilt)))
            rows.append([c+w*(u*side+V((0,d,0))) for u,d in
                         [(-1,0),(-.8,.28),(0,.58),(.92,.15),(1,0),(.82,-.33),(-.73,-.27)][::s]])
        p.rings(rows,GOLD,False)
        tube(p,TRIM,[r[0] for r in rows],.0018)
        tube(p,CLOTH,[(s*.061,.035,.947),(s*.053,.052,.889),
                      (s*.039,.061,.853),(0,.058,.84)],.004)
    mon(p,(0,.092,.987),.036)


def cuirass(p):
    def fit(u,t,d):
        a=u*1.1
        return V(((.149+.015*t+d)*sin(a),(.124+.005*t+d)*cos(a),
                  .602+.182*t-.012*t*cos(a)))
    lames(p,fit,7,24,12)
    mon(p,fit(0,.57,.007),.054)
    def back(a,v,k):
        v.y-=.046*max(0,-cos(a))**.7*max(0,1-k*.4)
        return v
    rows=shell(p,VOID,[(.723,.144,.104),(.776,.145,.104),(.799,.13,.093),
             (.825,.088,.078),(.84,.07,.066)],back,n=48)
    edge(p,rows[0],.003,TRIM)
    for i in (1,3,4):
        edge(p,rows[i],.0028,GOLD)
    for s in (-1,1):
        path=[(s*.079,.103,.742),(s*.087,.101,.78),(s*.099,.066,.803),
              (s*.112,0,.813),(s*.11,-.054,.798),(s*.096,-.088,.745)]
        tube(p,TRIM,path,.012)
        mon(p,(s*.079,.118,.752),.019,(s*.36,1,0))


def decorate(j):
    for key in ('head','beard'):
        livery(j[key],{WOOD:VOID,HORSE:IRON})
    # A neatly tapered beard stops short of the commander's chest plate.
    for v in j['beard'].verts:
        if v.z<.853:
            v.x*=1-4*(.853-v.z)
            v.z=.853+(v.z-.853)*.65
            v.y=.065+(v.y-.065)*.64
    livery(j['train'],{PLATE:VOID})
    for s in (-1,1):
        arm=j['upper',s]
        arm.ball(PLUME,(s*.122,0,.768),(.055,.063,.058),n=22,m=14)
        sode(arm,s,True)
        livery(j['fore',s],{PLATE:TRIM,CLOTH:VOID,PLUME:IRON})
        livery(j['foot',s],{TRIM:VOID})
    # Each armored skirt panel is skinned to the moving robe beneath.
    for i in range(-2,3):
        def skirt(u,t,d):
            a=.68*i+.31*u
            h=.349+.202*t+.013*abs(i)
            return outer(a,h)+V((sin(a),cos(a),0))*(.026+.018*(1-t)+d)
        lames(j['gown'],skirt,5,10,5,PLUME)


def embroidery(p):
    # Lay the mon along the folds of the moving cloak, including all the
    # golden stitches inside the discs, to keep it supple during the fall.
    def circle(x,z,r,w,mat):
        path=[]
        for i in range(88):
            a=TAU*i/88
            path.append(train_point((x+r*sin(a))/.181,.446-(z+r*cos(a))/.76,.006))
        tube(p,mat,path,w,6,True)
    for r,w,mat in [(.134,.003,TRIM),(.123,.006,GOLD),(.114,.002,TRIM)]:
        circle(0,0,r,w,mat)
    for k in range(3):
        a=k*TAU/3
        x,z=.058*sin(a),.058*cos(a)
        circle(x,z,.043,.0026,TRIM)
        for i in range(5):
            circle(x,z,.038-i*.008,.005,GOLD)


def gunbai(p):
    base=p.pivot
    def at(z):
        return base+z*UP
    p.rod(VOID,at(-.107),at(.224),.0105,.007)
    for z in (-.103,-.046,.055,.148,.173,.192):
        p.rod(TRIM,at(z-.006),at(z+.006),.013,.012)
        p.rod(GOLD,at(z-.002),at(z+.002),.0134)
    # A waisted double lobe bordered on both faces by a rolled brass rim.
    rows=[]
    for z,w in [(.161,.009),(.17,.042),(.182,.064),(.205,.08),(.222,.083),
               (.246,.079),(.274,.063),(.283,.062),(.303,.071),(.324,.073),
               (.347,.066),(.365,.053),(.379,.029),(.385,.004)]:
        rows.append([at(z)+V((w*cos(TAU*i/24),.009*sin(TAU*i/24),0))
                     for i in range(24)])
    p.rings(rows,VOID)
    for k in (0,12):
        tube(p,GOLD,[row[k] for row in rows],.0037)
    for s in (-1,1):
        n=V((0,s,0))
        tube(p,TRIM,[at(z)+n*.008 for z in (.166,.34)],.004)
        mon(p,at(.221)+n*.01,.048,n)
        mon(p,at(.328)+n*.01,.037,n)
        for k in (2,10):
            tube(p,GOLD,[row[k if s==1 else 24-k]+n*.001 for row in rows],.0016)
    p.ball(GOLD,at(-.106),(.014,.014,.014))


def build():
    king.build(collar=cuirass,crown=kabuto,scepter=gunbai,emblem=embroidery,decorate=decorate)
