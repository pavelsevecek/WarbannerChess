"""Egyptian warrior queen with a beaded wig, horned sun disk and khopesh."""
from math import sin, cos, pi
from forge import V, TAU, CLOTH, VOID, TRIM, GOLD, WOOD, HORSE, HIDE, SKIN, SILVER, PLATE, IRON
from soldier import tube, shell, edge, stud
from queen_hair import _scalp, _lock, _section
from eastern_royals import livery
from egyptians_inlay import LAPIS, TURQUOISE, CARNELIAN
from egyptians_royals import UP, FRONT, clear, kohl, collar, cobra, armband, scarab, tint
import queen
import queen_face
import queen_sword
import queen_motion as motion


def wig(p,joint):
    _scalp(p)
    livery(p,{WOOD:VOID})
    # A row of short blunt braids and gold sheaths in front of each ear.
    for s in (-1,1):
        for i in range(9):
            a=1.03+.157*i
            path=[]
            for k in range(22):
                t=k/21
                r=51+29*t+1.5*sin(49*t+i)
                path.append((s*(r*sin(a)+9*t),r*cos(a)+41*t*t,
                             965-(167-3*i)*t,6.1+t))
            _lock(p,path,i,.94,7,1,VOID if i%3 else HIDE)
            for j in (15+i%3,20):
                u,v=[V(q[:3])*.001 for q in path[j:j+2]]
                p.rod(TURQUOISE if j<20 and i%2 else GOLD,u,v,.0079,n=10)
            stud(p,V(path[-1][:3])*.001,.006,TRIM)
        tube(p,GOLD,[(s*.043,.029,.905),(s*.051,.046,.892),(s*.052,.05,.872)],.0024)
        p.ball(TURQUOISE,(s*.052,.05,.87),(.006,.005,.011))
    hair=joint('tresses','LooseHair',(0,0,0))
    for i in range(17):
        path=[]
        u=i/8-1
        for k in range(39):
            t=k/38
            z=924-t*(245+49*cos(u*1.6))
            x,w,y,bow=_section(z)
            path.append((x+w*u+1.8*sin(66*t+i),y+bow*u*u-6+2*cos(71*t+i),z,
                         7.5+.7*sin(85*t)-2*t))
        _lock(hair,path,i,.95,7,1,VOID if i%4 else HIDE)
        for j in (18+i%3,31+i%2,36):
            a,b=[V(q[:3])*.001 for q in path[j:j+2]]
            hair.rod(GOLD if j!=36 else TURQUOISE,a,b,.0076,n=9)
        stud(hair,V(path[-1][:3])*.001,.0065,GOLD)
    # A low gold diadem supports a pair of swept horns around the sun.
    for z1,z2,w,r,m in [(.946,.956,.063,.061,GOLD),(.956,.978,.061,.061,LAPIS),
                          (.978,.986,.061,.058,GOLD),(.984,1.007,.058,.051,CLOTH),
                          (1.004,1.016,.053,.058,GOLD)]:
        p.loft(m,[(z1,w,w+.003),(z2,r,r+.003)],n=48)
    for i in range(20):
        a=i*TAU/20
        n=V((sin(a),cos(a),0))
        stud(p,n*.063+UP*.967,.006,GOLD)
        stud(p,n*.066+UP*.967,.004,TURQUOISE)
    for s in (-1,1):
        path=[(s*x,0,z,r) for x,z,r in [(19,1009,14),(56,1029,14),
              (81,1069,12),(80,1110,9),(59,1148,6),(48,1174,3),(52,1191,.3)]]
        _lock(p,path,s,1,12,5,GOLD)
        _lock(p,[(x,y+r*.95,z,r*.29) for x,y,z,r in path],s,1,9,5,LAPIS)
    c=UP*1.088
    p.rod(GOLD,c-FRONT*.012,c+FRONT*.012,.072,n=64)
    p.ball(CARNELIAN,c,(.065,.022,.065),n=40,m=18)
    for s in (-1,1):
        for i in range(24):
            v=V((sin(TAU*i/24),0,cos(TAU*i/24)))
            p.rod(GOLD,c+v*.042+FRONT*s*.017,c+v*.065+FRONT*s*.012,.0006,.002,n=6)
        stud(p,c+FRONT*s*.022,.016,GOLD)
    cobra(p,(0,.066,.953),.91)


def skirt(p,s):
    clear(p)
    # Pleats flare as the cloth opens along the two side seams.
    def at(u,t):
        a=.025+3.09*u
        f=t*(.006*sin(59*u)+.004*cos(90*u))
        return V((s*sin(a)*(.118+.048*t+f),cos(a)*(.096+.049*t+f)-s*.042*t,
                  .566-t*(.282-.047*cos(a))+.005*t*cos(59*u)))
    for a,b,m in [(0,.84,CLOTH),(.84,.856,GOLD),(.856,.927,LAPIS),
                  (.927,.946,TURQUOISE),(.946,.985,CLOTH),(.985,1,GOLD)]:
        rows=[]
        for k in range(5):
            line=[at(i/82,a+(b-a)*k/4) for i in range(83)][::s]
            rows.append(line+[V((q.x*.965,q.y*.953,q.z)) for q in line[::-1]])
        p.rings(rows,m,True,False)
    for u in (0,.049,1):
        tube(p,GOLD,[at(u,k/24) for k in range(25)],.0024)
    for i in range(28):
        stud(p,at((i+.5)/28,.89),.004,GOLD)


def khopesh(blade,case):
    # The first third of the weapon is straight. Two open suspension
    # bands allow the flared cutting edge to lift clear during the draw.
    profile=[(0,0,.015),(.18,0,.014),(.242,0,.014),(.276,.008,.018),
             (.31,.029,.024),(.342,.061,.03),(.383,.096,.035),(.425,.124,.037),
             (.474,.144,.037),(.52,.149,.033),(.566,.142,.029),
             (.61,.125,.022),(.644,.107,.013),(.665,.09,.0002)]
    rows=[]
    for z,x,w in profile:
        rows.append([(x+u*w,d*.005,z) for u,d in
                     [(1,0),(.67,.54),(-.23,1),(-.75,.96),(-1,.54),
                      (-1,-.54),(-.75,-.96),(-.23,-1),(.67,-.54)]])
    blade.rings(rows,SILVER,False)
    for s in (-1,1):
        tube(blade,GOLD,[(x-.74*w,s*.0049,z) for z,x,w in profile[:-1]],.0023)
        tube(blade,LAPIS,[(x-.39*w,s*.005,z) for z,x,w in profile[3:-2]],.0017)
    blade.rod(HIDE,-UP*.194,UP*.008,.012,n=16)
    for k in range(17):
        a=-UP*(.012+k*.011)
        blade.rod(TRIM,a,a-UP*.002,.013)
    blade.loft(GOLD,[(-.217,.026,.018),(-.196,.034,.023),(-.182,.013,.013)],n=20)
    blade.loft(GOLD,[(-.016,.014,.013),(.002,.043,.019),(.019,.028,.014)],n=24)
    for s in (-1,1):
        stud(blade,(0,s*.018,-.203),.012,LAPIS)
        stud(blade,(0,s*.018,.004),.011,TURQUOISE)
    queen_sword._sleeve(case,CLOTH,[(.012,0),(.09,0),(.2,0),(.24,0)])
    for z in (.029,.117,.221):
        queen_sword._mount(case,z,.012)
    # A narrow open cradle sits behind the blade, exposing its silhouette.
    tube(case,TRIM,[(x-.01,-.012,z) for z,x,w in profile[1:-1]],.007)


def complexion(p):
    # Reserve the unpainted upper edge of the portrait for bare limbs.
    for i,(u,v) in enumerate(p.uvs):
        if int(u*4)+4*int(v*4)==SKIN:
            p.uvs[i]=(u,.976+.022*(v*4-3))


def decorate(j):
    head=j["head"]
    kohl(head,queen_face)
    livery(head,{HORSE:VOID})
    p=clear(j["chest"])
    def gather(a,v,k):
        v.y+=max(0,cos(a))**2*.01
        return v+V((sin(a),cos(a),0))*.002*sin(28*a+k*.3)
    shell(p,CLOTH,[(.538,.09,.071),(.598,.08,.066),(.662,.086,.068),
                   (.72,.104,.084),(.761,.106,.075),(.792,.091,.054),
                   (.819,.052,.041),(.833,.038,.035)],gather,n=64)
    for s in (-1,1):
        for i in range(3):
            x=s*(.035+i*.013)
            tube(p,GOLD,[(x,.074-.006*i,.584),(x,.075-.006*i,.66),
                    (x,.093-.006*i,.718),(x,.082-.006*i,.758)],.0019)
    collar(p,True)
    for z in (.12,.22):
        q=motion.GUARD+motion.SHEATH@V((0,-.016,z))
        p.rod(HIDE,q,(q.x,-.055,q.z),.012)
    p=clear(j["hips"])
    shell(p,CLOTH,[(.441,.104,.087),(.529,.115,.094),(.575,.091,.078)],n=36)
    for z,w,d,h,m in [(.545,.121,.102,.011,GOLD),(.556,.118,.101,.031,LAPIS),
                      (.585,.108,.095,.009,GOLD)]:
        p.loft(m,[(z,w,d),(z+h,w-.005,d-.004)],n=40)
    for i in range(28):
        a=TAU*i/28
        stud(p,(.116*sin(a),.099*cos(a),.57),.007,TURQUOISE if i%2 else GOLD)
    scarab(p,(0,.104,.568),.024)
    for s in (-1,1):
        upper=clear(j["upper",s])
        fore=clear(j["fore",s])
        x=.107*s
        for part,profile in [(upper,[(.599,.028),(.632,.03),(.69,.038),
                                    (.741,.039),(.781,.036),(.797,.027),(.806,.014)]),
                            (fore,[(.435,.018),(.47,.019),(.551,.029),(.582,.03),(.61,.027)])]:
            shell(part,SKIN,[(z,r,r,x,0) for z,r in profile])
        fore.ball(SKIN,fore.pivot,(.028,.028,.029))
        complexion(upper)
        complexion(fore)
        armband(upper,(x,0,.671),(x,0,.708),.04)
        armband(fore,(x,0,.47),(x,0,.513),.026)
        livery(j["hand",s],{PLATE:GOLD,IRON:TRIM})
        thigh=j["thigh",s]
        shin=clear(j["shin",s])
        shoe=clear(j["foot",s])
        a,b=shin.pivot,shoe.pivot
        # The open pleats reveal the knee when she kneels. Keep the upper
        # leg with the skirt instead of extending the shin above the joint.
        def section(pt,r):
            return (pt.z,r,1.12*r,pt.x,pt.y)
        shell(thigh,SKIN,[section(a.lerp(thigh.pivot,t),r) for t,r in
              [(0,.036),(.18,.04),(.52,.048),(.84,.052),(1,.046)]])
        complexion(thigh)
        shell(shin,SKIN,[section(b.lerp(a,t),r) for t,r in [(0,.024),(.24,.022),(.61,.035),
                        (.74,.037),(.94,.035),(1,.036)]])
        shin.ball(SKIN,a,(.038,.044,.041),n=24,m=12)
        complexion(shin)
        armband(shin,b.lerp(a,.12),b.lerp(a,.25),.027)
        x,y=b.xy
        shoe.loft(HIDE,[(0,.032,.079,x,y+.038),(.014,.034,.078,x,y+.038)])
        shoe.loft(SKIN,[(.013,.032,.068,x,y+.031),(.032,.029,.063,x,y+.03),
                  (.061,.024,.027,x,y)])
        for i in range(5):
            r=.0078-.0006*i
            shoe.ball(SKIN,(x+s*(.012*i-.024),y+.098-.002*i,.022),(r,.013,r))
        complexion(shoe)
        for d,r,h in [(.015,.03,.062),(.05,.033,.05),(.083,.026,.037)]:
            tube(shoe,GOLD,[(x+r*sin(k*pi/12),y+d,.013+(h-.013)*cos(k*pi/12))
                            for k in range(-6,7)],.0056)
    tint(j)


def build():
    queen.build(headdress=wig,coat=skirt,weapon=khopesh,decorate=decorate)
