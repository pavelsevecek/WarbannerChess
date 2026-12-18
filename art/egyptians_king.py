"""A pharaoh in a striped nemes carrying a banded shepherd's crook."""
from math import sin, cos, pi
from forge import V, TAU, STONE, CLOTH, TRIM, GOLD, PLATE, PLUME, VOID, WOOD
from soldier import shell, stud, tube, edge
from king_robes import train_point, outer
from eastern_royals import livery
from egyptians_royals import UP, FRONT, clear, kohl, collar, cobra, armband, tint
from egyptians_inlay import LAPIS, TURQUOISE
import king
import king_face


def nemes(p):
    # A fitted headcloth spreads into two pleated lappets on the breast.
    p.loft(CLOTH,[(.905,.052,.041,0,-.023),(.953,.064,.067,0,-.004),
                  (.979,.069,.069),(.999,.065,.057),(1.019,.041,.039),
                  (1.024,.009,.009)],n=44)
    for i in range(10):
        a=pi*(.016+.093*i)
        path=[(.069*sin(a)*sin(t*pi/40),.069*cos(a),
               .953+.073*sin(a)*cos(t*pi/40)) for t in range(-20,21)]
        tube(p,GOLD,path,.0038)
    # The inner edge frames the cheeks. The back of each fold wraps
    # behind the ear and sweeps inwards to a bound tail at the nape.
    profile=[(.756,.06,.108,.118,.102,-.072),(.808,.055,.117,.096,.077,-.088),
             (.846,.051,.119,.056,.032,-.099),(.887,.047,.111,.028,.004,-.101),
             (.929,.045,.098,.029,.013,-.096),(.958,.042,.109,.046,.019,-.087),
             (.988,.027,.094,.061,.026,-.073),(1.016,.004,.063,.046,.018,-.056),
             (1.026,0,.029,.02,.003,-.031)]
    def row(t,s):
        z=.756+.27*t
        i=next((i for i,q in enumerate(profile[1:]) if q[0]>=z),len(profile)-2)
        a,b=profile[i:i+2]
        f=(z-a[0])/(b[0]-a[0])
        x,w,y,d,back=(u+(v-u)*f for u,v in zip(a[1:],b[1:]))
        def pt(u,h):
            return V((s*(x+(w-x)*u),h,z+.006*sin(pi*u)-.017*u*(1-t)**3))
        front=[pt(u,y+(d-y)*u+.009*sin(pi*u)) for u in (k/10 for k in range(11))]
        tail=[pt(u,d+(back-d)*sin(.5*pi*(1-u))*(.063+.937*sin(.57*pi*t)))
              for u in (k/10 for k in range(10,-1,-1))]
        tail[0].y-=.003
        return (front+tail)[::-s]
    for s in (-1,1):
        for k in range(30):
            p.rings([row(k/30,s),row((k+1)/30,s)],GOLD if k%2 else LAPIS,True,k in (0,29))
        for i in (0,10):
            tube(p,TRIM,[row(k/30,s)[::s][i] for k in range(31)],.0029)
        for i in range(6):
            q=row(0,s)[::s][11+2*i]
            stud(p,q,.004,TURQUOISE if i%2 else GOLD)
    p.loft(LAPIS,[(.764,.023,.023,0,-.117),(.832,.032,.022,0,-.083),
                  (.917,.061,.046,0,-.036),(1.002,.064,.043,0,-.018)],n=28)
    for i in range(9):
        t=i/8
        a=V((0,-.117+.036*t,.766+.068*t))
        p.rod(GOLD,a,a+V((0,.002,.004)),.026+.008*t,n=20)
    for z,h,m in [(.946,.005,TRIM),(.951,.015,GOLD),(.966,.004,TRIM)]:
        p.loft(m,[(z,.068,.068),(z+h,.069,.069)],n=48)
    cobra(p,(0,.069,.953),1.24)


def face(j):
    head=clear(j["head"])
    king_face.portrait(head,lambda key,*args:clear(j[key]))
    livery(head,{WOOD:VOID})
    kohl(head,king_face)
    # Narrow plaited ceremonial beard with gilt ribs and a curled tip.
    p=clear(j["beard"])
    def center(t):
        return V((0,.046+.076*t+.012*t**7,.864-.084*t+.011*t**8))
    path=[center(k/24) for k in range(25)]
    tube(p,VOID,path,.0138,16)
    for s in (-1,1):
        for i in range(8):
            t=i/9
            tube(p,GOLD,[center(t+.05)+V((0,.011,.009)),
                         center(t)+V((s*.011,.007,.007)),center(t)+V((s*.014,0,0))],.0018)
    p.rod(GOLD,path[-3],path[-1],.016,.014,n=16)


def crook(p):
    def at(x,z):
        return p.pivot+V((x,0,z))
    p.rod(TRIM,at(0,-.117),at(0,.34),.013,n=20)
    for i in range(13):
        z=-.116+i*.035
        p.rod(GOLD if i%2==0 else LAPIS,at(0,z),at(0,z+.035),.015,n=20)
        p.rod(TRIM,at(0,z),at(0,z+.004),.016,n=20)
    # The solid shoulder is the point of impact on the scepter rig.
    def hook(a):
        return at(.067*(1-cos(a)),.339+.067*sin(a))
    for i in range(8):
        path=[hook(pi*(i+k/6)/8) for k in range(7)]
        tube(p,GOLD if i%2 else LAPIS,path,.0163,14)
    p.rod(GOLD,hook(pi),at(.134,.294),.016,.011,n=18)
    p.rod(TRIM,at(.134,.301),at(.134,.282),.014,.021,n=18)
    for x,z in [(0,-.115),(.134,.281),(0,.339)]:
        p.ball(GOLD,at(x,z),(.021,.02,.019),n=16)
        stud(p,at(x,z)+FRONT*.016,.009,TURQUOISE)


def ankh(p):
    # The crossbar and loop of the embroidered ankh follow the folded train.
    def at(x,z,d=.007):
        return train_point(x,.474-z,d)
    loop=[at(.298*sin(i*TAU/54),.064+.089*(1-cos(i*TAU/54))) for i in range(54)]
    bar=[at(i*.021,.064) for i in range(-24,25)]
    staff=[at(0,.064-i*.01) for i in range(27)]
    for path in (loop,bar,staff):
        tube(p,TRIM,path,.013,8,path is loop)
        tube(p,GOLD,[v-FRONT*.005 for v in path],.0098,8,path is loop)
    for s in (-1,1):
        for i in range(6):
            tube(p,GOLD,[at(s*(.121+.072*k),-.016+.027*k-.028*i) for k in range(10)],.004)
    p.ball(GOLD,at(0,.064,.017),(.029,.011,.029))
    p.ball(TURQUOISE,at(0,.064,.025),(.022,.008,.022))


def decorate(j):
    face(j)
    livery(j['train'],{PLATE:TRIM})
    p=j["gown"]
    # A tapered, heavily pleated royal apron suspended below the belt.
    def at(t,u,d=.008):
        a=u*(.25+.18*t)
        return outer(a,.565-.304*t)+V((sin(a),cos(a),0))*(d+.003*cos(29*u))
    for left,right,m in [(-1,-.86,LAPIS),(-.86,.86,GOLD),(.86,1,LAPIS)]:
        rows=[]
        for i in range(27):
            line=[at(i/26,left+(right-left)*k/32) for k in range(33)]
            rows.append(line+[v-FRONT*.01 for v in line[::-1]])
        p.rings(rows,m)
    for u in (-1,-.86,.86,1):
        tube(p,GOLD,[at(i/26,u,.011) for i in range(27)],.003)
    for m in range(9):
        tube(p,TURQUOISE if m%3==0 else TRIM,
             [at(.08+m*.101,k/14,.012) for k in range(-12,13)],.003)
    for s in (-1,1):
        upper=clear(j["upper",s])
        fore=clear(j["fore",s])
        for part,a,b,r,w in [(upper,upper.pivot,fore.pivot,.048,.036),
                           (fore,fore.pivot,j["hand",s].pivot,.036,.023)]:
            part.rod(STONE,a,b,r,w,n=24)
            if part is fore:
                part.ball(STONE,a,(r,r,r),n=22,m=12)
            armband(part,a.lerp(b,.49),a.lerp(b,.72),r*.91)
        fore.rod(GOLD,fore.pivot+FRONT*.135,fore.pivot+FRONT*.158,.029,.026,n=24)
        # Pleated sleeve with a fine gold edge.
        hem=shell(upper,PLUME,[(.711,.057,.059),(.727,.057,.059),
                        (.773,.057,.058),(.798,.055,.055),(.818,.038,.038),(.828,.012,.014)],
                  lambda a,v,k:v+V((s*(.133-k*.004),0,.007*cos(a))),n=32)
        edge(upper,hem[0],.003,GOLD)
        edge(upper,hem[1],.002,TURQUOISE)
    tint(j,king=True)


def build():
    king.build(collar=collar,crown=nemes,scepter=crook,emblem=ankh,decorate=decorate)
