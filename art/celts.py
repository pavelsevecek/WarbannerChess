"""Woven checks, open torcs and enamel fittings for the Celtic warband."""
from math import pi, sin, cos
from forge import V, TAU, GOLD, TRIM, CLOTH, HIDE, VOID, HORSE, PLUME
from soldier import MAIL, shell, edge, tube, stud, gauntlet
from celts_ornament import GREEN, COPPER, AMBER, triskele, plaid
from celts_head import head
from celts_arms import pawn_weapon, rider_weapon, shield, rider_shield, staff
import light_infantry


weapon_pose=None
staff_drop_roll=90


def _torc(p):
    # Three twisted gold rods sweep down to a pair of flared terminals.
    for i in range(3):
        path=[]
        for k in range(113):
            t=k/112
            a=.31+t*(TAU-.62)
            turn=TAU*(17*t+i/3)
            r=.079+.0038*cos(turn)
            path.append(V((r*sin(a),r*cos(a)+.008,.829-.024*cos(a)+.004*sin(turn))))
        tube(p,GOLD if i else TRIM,path,.0046)
    for s in (-1,1):
        a=V((s*.032,.081,.805))
        b=V((s*.015,.089,.802))
        p.rod(TRIM,a,b,.008,.014,n=18)
        p.ball(GOLD,b,(.01,.013,.013))
        stud(p,b+V((0,.012,0)),.005,GREEN)


def cuirass(p,robe=False):
    def crease(a,v,k):
        d=.003*cos(16*a+.51*k)
        return v+V((d*sin(a),d*cos(a),.004*sin(6*a)))
    shell(p,CLOTH,[(.55,.11,.095),(.59,.12,.098),(.65,.114,.089),
          (.72,.131,.104),(.766,.132,.1),(.798,.112,.081),
          (.818,.078,.06),(.844,.047,.043)],crease,56)
    # A folded sash, pinned on one shoulder and caught under the belt.
    def sash(u,t):
        w=u-.5
        x=.102-.177*t+w*.067
        return V((x,.105+.016*sin(pi*t)-.046*(x/.105)**2+.003*cos(u*TAU),
                  .799-.235*t-.041*w))
    plaid(p,sash,1,4)
    for s in (0,1):
        tube(p,TRIM,[sash(s,i/24) for i in range(25)],.0028)
    if robe:
        # Broad green mantle over the shoulders, with a ring of pointed leaves.
        def wrap(a,v,k):
            v.z-=.041*max(0,cos(a))**2*(1-k/4)
            return v
        cowl=shell(p,GREEN,[(.754,.152,.118),(.774,.151,.117),
                    (.811,.125,.096),(.828,.087,.075),(.837,.059,.054)],wrap,56)
        edge(p,cowl[0],.004,GOLD)
        edge(p,cowl[1],.002,TRIM)
        for i in range(0,56,2):
            a=cowl[0][i]
            b=a+V((.04*a.x,.042*a.y,-.04))
            p.rod(GOLD,a,a.lerp(b,.39),.004,.011,n=7)
            p.rod(TRIM,a.lerp(b,.39),b,.011,.001,n=7)
    _torc(p)
    triskele(p,(.086,.091,.776),.041,(.24,1,.24))


def belt(p,robe=False):
    width=.139 if robe else .129
    rows=shell(p,HIDE,[(.542,width,.115),(.554,width+.002,.115),
                    (.577,width,.113),(.59,width-.005,.109)],n=48)
    for row in (rows[0],rows[-1]):
        edge(p,row,.003,TRIM)
    for i in range(0,48,3):
        c=rows[1][i].lerp(rows[2][i],.5)
        stud(p,c,.008,COPPER)
        stud(p,c+V((.056*c.x,.056*c.y,0)),.0046,GOLD)
    triskele(p,(0,.12,.565),.031)
    if not robe:
        p.box(HIDE,(.136,-.025,.517),(.045,.089,.083),.009)
        p.box(HORSE,(.159,-.025,.534),(.018,.092,.042),.007)
        stud(p,(.17,-.025,.521),.008,AMBER)


def _tunic(p):
    def folds(a,v,k):
        d=.005*sin(16*a-.26*k)
        return v+V((d*sin(a),d*cos(a),.012*cos(3*a)))
    rows=shell(p,CLOTH,[(.391,.156,.128),(.405,.155,.13),(.429,.152,.127),
                 (.465,.147,.119),(.51,.133,.109),(.563,.116,.09)],folds,72)
    for i,m in enumerate((TRIM,GREEN,GOLD)):
        edge(p,rows[i],.004 if i==1 else .002,m)
    for k in range(0,72,3):
        tube(p,GREEN,[rows[1][k],rows[2][k+1],rows[1][k+2]],.0035)


def bind_pawn(j,clips):
    light_infantry.bind(j,clips,_tunic)


def dress(j):
    light_infantry.dress(j,"Celtic")


def pawn_arm(upper,fore,hand,s):
    light_infantry.arm(upper,fore,hand,s,True)
    a,b=upper.pivot,fore.pivot
    axis=(a-b).normalized()
    for i,mat in enumerate([TRIM,GREEN,GOLD]):
        pt=b.lerp(a,.48)+axis*(i*.008)
        upper.rod(mat,pt,pt+axis*.008,.045,n=24)
    stud(upper,b.lerp(a,.55)+V((s*.044,0,0)),.008,AMBER)
    # The checked shoulder plaid overlaps the tunic neckline.
    upper.ball(CLOTH,a,(.043,.05,.033),n=20,m=10)
    if s>0:
        for z,mat in [(0,GREEN),(.011,TRIM)]:
            tube(upper,mat,[a+V((s*.031,.042*sin(u),z+.02*cos(u)))
                 for u in (i*pi/20 for i in range(-10,11))],.006)


def arm(upper,fore,hand,s):
    # Longer mail sleeves on the mounted warrior, leather bracers and a cabochon.
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    def bend(u,v,k):
        return v+V((*b.lerp(a,(v.z-b.z)/(a.z-b.z)).xy,.005*cos(u)))
    shell(upper,MAIL,[(.596,.037,.04),(.65,.046,.048),(.734,.052,.054),
                      (.79,.048,.054)],bend,28)
    cap=shell(upper,CLOTH,[(.687,.055,.054),(.7,.055,.055),(.715,.054,.055),
                  (.77,.058,.061),(.798,.049,.052),(.817,.028,.031)],bend,28)
    for i,mat in enumerate([GOLD,GREEN,TRIM]):
        edge(upper,cap[i],.004,mat)
    fore.ball(MAIL,b,(.04,.039,.038))
    fore.rod(HIDE,b,c,.039,.024,n=20)
    for t,m in [(.1,TRIM),(.23,GREEN),(.31,GOLD),(.83,TRIM),(.92,GOLD)]:
        fore.rod(m,b.lerp(c,t),b.lerp(c,t+.06),.042-.015*t,n=20)
    triskele(fore,b.lerp(c,.53)+V((s*.033,0,0)),.028,(s,0,0))
    gauntlet(hand,s)
    return cap


def leg(thigh,shin,boot,s,tassets=False):
    a,b,c=thigh.pivot,shin.pivot,boot.pivot
    def bend(u,v,k):
        end=a if v.z>=b.z else c
        q=b.lerp(end,(v.z-b.z)/(end.z-b.z))
        return v+V((q.x,q.y,.004*sin(6*u)))
    # The breeches bunch at the knee above cross-bound leather shoes.
    pants=shell(thigh,PLUME,[(.266,.04,.044),(.288,.047,.05),(.306,.051,.058),
            (.336,.049,.052),(.377,.056,.061),(.45,.06,.067),(.533,.05,.058)],bend,32)
    for i,m in [(0,TRIM),(2,GREEN),(3,TRIM)]:
        edge(thigh,pants[i],.003,m)
    for i in range(0,32,4):
        tube(thigh,GREEN,[row[i] for row in pants[2:]],.0025)
    shin.ball(PLUME,b,(.044,.044,.045))
    shell(shin,HIDE,[(.043,.028,.031),(.1,.028,.031),(.201,.043,.046),
          (.233,.043,.045),(.255,.037,.04),(.28,.036,.037)],bend,28)
    for d in (-1,1):
        line=[]
        for i in range(65):
            t=i/64
            u=TAU*2.1*t*d
            r=.029+.014*sin(t*pi*.681)
            line.append(c.lerp(b,.16+.694*t)+V((r*sin(u),(r+.003)*cos(u),0)))
        tube(shin,HORSE,line,.005)
    x,y=c.xy
    shell(boot,VOID,[(0,.034,.079,x,y+.034),(.012,.036,.081,x,y+.034)])
    shell(boot,HIDE,[(.011,.036,.081,x,y+.034),(.032,.035,.08,x,y+.032),
                (.054,.031,.056,x,y+.019),(.074,.03,.037,x,y)])
    for i in (-1,0,1):
        tube(boot,HORSE,[(x+.034*sin(a),y+.053+i*.019,.018+(.039-.008*i)*cos(a))
                         for a in (k*pi/16 for k in range(-8,9))],.0036)


bishop_leg=leg


def mantle(p):
    # An asymmetric wool cloak with woven checks down the folds and a fringed hem.
    def point(u,t):
        a=2*u-1
        x=a*(.115+.052*t)-.013*t
        z=.809-(.382-.04*a*a+.034*a)*t
        y=-.108-.091*t-.023*sin(pi*t)+.04*a*a+.01*cos(11*a+1.53*t)
        return V((x,y,z))
    plaid(p,point,4,5,reverse=True)
    # The free edges swing out beyond the shoulders, exposing the inner weave.
    plaid(p,point,4,5)
    for u in (0,1):
        tube(p,TRIM,[point(u,k/32) for k in range(33)],.003)
    for t,m in [(.89,GREEN),(.92,TRIM),(.98,GREEN),(1,GOLD)]:
        tube(p,m,[point(i/42,t) for i in range(43)],.0036)
    for i in range(27):
        a=point((i+.5)/27,1)
        p.rod(CLOTH if i%3 else GREEN,a,a+V((.002,-.003,-.025)),.003,.005,n=7)


def barding(p,poll):
    for s in (-1,1):
        # Broad enamel harness, leaf pendants and matching roundels on the saddlecloth.
        def at(a,d=0):
            return V((s*(.214+d)*sin(a),.235+(.247+d)*cos(a),.644+.053*a))
        line=[at(i*.06) for i in range(29)]
        tube(p,GREEN,line,.022,12)
        for dz in (-.022,.022):
            tube(p,GOLD,[q+V((0,0,dz)) for q in line],.004,7)
        for i in range(6):
            a=.29+.23*i
            c=at(a,.024)
            stud(p,c,.009,AMBER)
            c.z-=.022
            p.rod(GOLD,c,c-V((0,0,.031)),.004,.014,n=7)
            p.rod(TRIM,c-V((0,0,.031)),c-V((0,0,.058)),.014,.0008,n=7)
        triskele(p,(s*.21,-.28,.687),.07,(s,0,0))
        triskele(poll,(s*.079,.418,1.072),.025,(s,.24,0))
    triskele(p,(0,.517,.65),.064)
    tube(poll,GREEN,[(.077*sin(a),.434+.072*cos(a),1.088+.025*cos(a))
                 for a in (i*pi/24 for i in range(-12,13))],.011)
    triskele(poll,(0,.512,1.114),.031,(0,.81,.58))
