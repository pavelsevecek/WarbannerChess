"""Warrior queen in bronze and checked wool with leaf blade and oak diadem."""
from math import cos, sin, pi
from forge import V, TAU, GOLD, TRIM, HIDE, SILVER, CLOTH, PLUME, PLATE, IRON
from soldier import tube, shell, edge, stud
from queen_hair import _scalp, _flow, _section
from celts_ornament import GREEN, AMBER, COPPER, triskele, plaid
from celts_royals import FRONT, UP, clear, braid, copper, torc, circlet
from eastern_royals import livery
import queen
import queen_motion as motion
import queen_sword


def diadem(p,joint):
    _scalp(p)
    hair=joint("tresses","LooseHair",(0,0,0))
    _flow(hair)
    for s in (-1,1):
        # A matched pair of bound braids over the long, wind-swept locks.
        def center(t):
            z=926-304*t
            x,w,y,bow=_section(z)
            u=s*(.72-.27*t+.084*sin(t*TAU))
            return .001*V((x+w*u,y+bow*u*u-15,z))
        braid(hair,center,.0092,6,-FRONT)
        braid(p,lambda t:V((s*(.047+.019*t),.011+.037*t*t,.951-.126*t)),.0066,3)
        p.rod(GOLD,(s*.05,.028,.89),(s*.051,.036,.866),.003)
        p.ball(GREEN,(s*.051,.036,.868),(.006,.006,.012))
    copper(hair)
    copper(p)
    circlet(p,.057)
    # Pierced leaves sweep back from an upright central bud.
    for i in range(-2,3):
        a=i*.587
        radial=V((sin(a),cos(a),0))
        side=V((cos(a),-sin(a),0))
        def pt(t,u=0):
            w=.016*sin(pi*t)**.86
            return (radial*(.061+.007*sin(pi*t)-.02*t*t)+side*(.014*i*t+u*w)
                    +UP*(.985+(.094-.021*abs(i))*t))
        for s in (-1,1):
            tube(p,GOLD,[pt(k/20,s) for k in range(21)],.0035,7)
        tube(p,TRIM,[pt(k/14) for k in range(15)],.0025)
        p.ball(GREEN,pt(.432),(.008,.008,.018),n=16)
        stud(p,pt(1),.0048,AMBER)


def skirt(p,s):
    # Independent panels follow the legs through the queen's long lunging step.
    clear(p)
    def at(u,t,d=0):
        a=.062+3.024*u
        r=.006*t*cos(34*u+1.4*t)+d
        return V((s*(.119+.042*t+r)*sin(a),(.099+.041*t+r)*cos(a)-s*.04*t,
                  .56-(.277+.027*sin(a)-.053*cos(a))*t+.005*t*sin(27*u)))
    plaid(p,at,5,3,s<0)
    # A turned lining and bronze edging along the fold and hem.
    rows=[]
    for i in range(11):
        row=[at(k/40,i/10,-.006) for k in range(41)]
        rows.append(row[::-s])
    p.rings(rows,CLOTH,True,False)
    for u in [0,1]:
        tube(p,TRIM,[at(u,k/18) for k in range(19)],.004)
    for t,m in [(.893,TRIM),(.95,GOLD),(1,HIDE)]:
        tube(p,m,[at(k/60,t,.001) for k in range(61)],.0032)
    for i in range(22):
        q=at((i+.5)/22,1)
        p.rod(CLOTH if i%2 else GREEN,q,q-UP*.014,.0023,.004,n=6)


def leaf_blade(blade,case):
    # The edge narrows above the guard, then swells out before the point.
    # Keep the existing open-backed scabbard and two-hand grip clear.
    profile=[(.001,.024),(.042,.025),(.109,.021),(.186,.016),
             (.272,.0145),(.371,.018),(.449,.0195),(.5,.016),
             (.555,.013),(.593,.009),(.631,.006),(.665,.0002)]
    rows=[]
    for z,w in profile:
        d=min(.0046,w*.43)
        rows.append([(u*w,v*d,z) for u,v in
                     [(1,0),(.73,.46),(.2,.73),(0,1),(-.2,.73),(-.73,.46),
                      (-1,0),(-.73,-.46),(-.2,-.73),(0,-1),(.2,-.73),(.73,-.46)]])
    blade.rings(rows,SILVER,False)
    for s in (-1,1):
        tube(blade,TRIM,[(0,s*min(.0045,w*.4),z) for z,w in profile[:-2]],.0013)
        for d in (-1,1):
            tube(blade,GOLD,[(d*w*.27,s*min(.0034,w*.35),z) for z,w in profile[:-3]],.0007)
    blade.rod(HIDE,(0,0,-.195),(0,0,.011),.011,n=18)
    for i in range(15):
        z=-.181+i*.011
        blade.rod(TRIM,(0,0,z),(0,0,z+.0025),.012,n=14)
    # An anthropomorphic hilt, with arched limbs and a knob for the head.
    for s in (-1,1):
        def curve(x,z):
            return V((s*x,0,z))
        guard=[curve(x,z) for x,z in [(0,0),(.019,-.003),(.045,.009),(.066,.031),(.087,.033)]]
        arm=[curve(x,z) for x,z in [(0,-.187),(.022,-.188),(.039,-.201),(.044,-.223)]]
        for path in (guard,arm):
            tube(blade,GOLD,path,.009,12)
            blade.ball(TRIM,path[-1],(.013,.012,.014))
            stud(blade,path[-1]+FRONT*.009,.007,GREEN)
        triskele(blade,(0,.009*s,0),.019,(0,s,0))
    blade.ball(GOLD,(0,0,-.209),(.018,.016,.022))
    blade.rod(TRIM,(0,0,-.21),(0,0,-.181),.009,n=12)
    for s in (-1,1):
        stud(blade,(0,s*.015,-.211),.008,GREEN)
    queen_sword._scabbard(case)
    for z in (.125,.309):
        triskele(case,(0,.014,z),.018)


def decorate(j):
    p=clear(j["chest"])
    def front(a,v,k):
        v.y+=.012*max(0,cos(a))**2
        return v
    shell(p,CLOTH,[(.552,.093,.071),(.622,.081,.063),(.704,.1,.086),
          (.751,.107,.079),(.784,.095,.062),(.808,.074,.052),(.833,.045,.038)],front,n=48)
    # Chased bands of bronze across the rib cage and a shoulder plaid.
    for i in range(4):
        z=.592+.029*i
        r=.087+i*.006
        rows=shell(p,PLATE,[(z,r,r-.016),(z+.007,r+.004,r-.011),
                   (z+.033,r+.005,r-.011)],front,40,False)
        edge(p,rows[0],.0025,COPPER)
        for k in (14,17,20,23,26):
            stud(p,rows[1][k],.0032,GOLD)
    def sash(u,t):
        x=.098-.18*t+.06*(u-.5)
        return V((x,.104-.039*(x/.1)**2+.013*sin(pi*t)+.002*sin(6*pi*u),
                  .791-.193*t-.038*(u-.5)))
    plaid(p,sash,1,4)
    for u in (0,1):
        tube(p,GOLD,[sash(u,k/24) for k in range(25)],.0028)
    torc(p,.071,.091,.072)
    triskele(p,(.082,.086,.779),.032,(.39,1,.24))
    for z in (.12,.309):
        q=motion.GUARD+motion.SHEATH@V((0,-.016,z))
        p.rod(HIDE,q,(q.x,-.044,q.z),.014)
    p=clear(j["hips"])
    shell(p,CLOTH,[(.451,.103,.08),(.524,.109,.087),(.605,.084,.064)])
    belt=shell(p,HIDE,[(.544,.123,.102),(.556,.119,.099),
               (.585,.108,.095),(.593,.107,.094)],n=48)
    for row in belt:
        edge(p,row,.0023,TRIM)
    for i in range(24):
        a=i*TAU/24
        stud(p,(.115*sin(a),.097*cos(a),.57),.006,GOLD)
    triskele(p,(0,.103,.568),.026)
    for s in (-1,1):
        upper=clear(j["upper",s])
        fore=clear(j["fore",s])
        shoulder,elbow,wrist=upper.pivot,fore.pivot,j["hand",s].pivot
        upper.rod(PLUME,elbow,shoulder,.032,.039,n=24)
        hood=shell(upper,CLOTH,[(.703,.051,.051,s*.107,0),(.751,.05,.055,s*.107,0),
            (.793,.046,.052,s*.106,0),(.811,.035,.037,s*.099,0),(.825,.009,.011,s*.09,0)])
        for k,m in [(0,GOLD),(1,COPPER)]:
            edge(upper,hood[k],.003,m)
        triskele(upper,(s*.155,0,.767),.026,(s,0,0))
        fore.ball(PLUME,elbow,(.032,.033,.034))
        fore.rod(HIDE,wrist,elbow,.018,.031,n=24)
        for i,m in enumerate((GOLD,GREEN,COPPER,COPPER,GREEN,GOLD)):
            a=wrist.lerp(elbow,.079+.133*i)
            b=wrist.lerp(elbow,.21+.133*i)
            fore.rod(m,a,b,.023+.0022*i,.025+.0022*i,n=20)
        livery(j["hand",s],{PLATE:TRIM,IRON:HIDE})
        livery(j["shin",s],{PLATE:HIDE,SILVER:TRIM})
        livery(j["foot",s],{PLATE:HIDE,SILVER:TRIM})


def build():
    queen.build(headdress=diadem,coat=skirt,weapon=leaf_blade,decorate=decorate)
