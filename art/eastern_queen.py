"""Eastern queen in a gilt cuirass and split riding coat with a veiled diadem."""
from math import sin, cos, pi
from forge import TAU, V, WOOD, FELT, PLATE, TRIM, CLOTH, HIDE, PLUME as MAIL, SILVER, VOID, GOLD
from soldier import shell, edge, tube, stud, angle
from eastern_royals import livery, star, necklace, UP
import queen
import queen_hair
import queen_sword


def veil(p):
    # Follow the hair rig to trail over the left shoulder clear of the saber.
    # The top edge sits beneath the diadem on the first row of head bones.
    def at(u,t):
        z=968-391*t+(57*u*u+3*sin(u*12))*t**4
        x,w,y,bow=queen_hair._section(min(937,z))
        fit=max(0,min(1,(z-808)/104))
        width=w+(62-w)*fit
        a=u*(1+.56*fit)
        x+=width*sin(a)/sin(1+.56*fit)
        y=min(y,-57)+bow*u*u+(47*u*u-10)*fit
        y+=5*cos(4*pi*u+1.6*t)+2.7*cos(7*pi*u-2.9*t)
        return V((x,y,z))*.001
    n=48
    rows=[]
    for i in range(41):
        points=[at(k*2/n-1,i/40) for k in range(n+1)]
        rows.append(points[::-1]+[pt+V((0,.004,0)) for pt in points])
    p.rings(rows,CLOTH)
    for s in (-1,1):
        for u,w in [(1,.0025),(.91,.0013)]:
            tube(p,GOLD,[at(s*u,k/40) for k in range(41)],w)
    for t in (.90,.965,1):
        tube(p,GOLD,[at(k*2/n-1,t) for k in range(n+1)],.0019)
    for i in range(-4,5):
        u=i*.2
        stud(p,at(u,.932),.003,FELT)
        a=at(u,1)
        tube(p,TRIM,[a,a-UP*.017],.0012,5)
        p.ball(GOLD,a-UP*.017,(.0026,.0025,.0046),n=8,m=5)
    star(p,at(0,.42)-V((0,.004,0)),.041,(0,-1,0))


def diadem(p,joint):
    queen_hair._scalp(p)
    livery(p,{WOOD:VOID})
    veil(joint('tresses','LooseHair',(0,0,0)))
    # A high pierced fan of pointed arches, alternating cloisonné and pearls.
    def rim(a,v,k):
        v.z-=.01*cos(a)**12
        return v
    band=shell(p,TRIM,[(.967,.055,.057),(.972,.061,.062),(.984,.062,.063),
                 (.991,.06,.061),(.995,.056,.057)],rim,64,False)
    for i in (0,1,3,4):
        edge(p,band[i],.0018,GOLD)
    for i in range(8):
        a=TAU*i/8
        n=V((sin(a),cos(a),0))
        x=n.cross(UP)
        c=.061*n+UP*(.986-.01*cos(a)**12)
        h=.093 if i==0 else .075 if i==4 else .061 if i%2==0 else .047
        def tip(u,t,d=0):
            return c+u*x+UP*h*t+n*(.014*t*t+d-8*u*u)
        for s in (-1,1):
            curve=[tip(s*w,t) for w,t in [(.023,0),(.016,.17),(.013,.3),
                   (.015,.45),(.018,.58),(.017,.68),(.012,.78),(.005,.88),(0,1)]]
            tube(p,GOLD,curve,.0036,7)
            tube(p,TRIM,[tip(s*u,t) for u,t in [(.015,.45),(.021,.36),
                         (.024,.27),(.022,.2),(.018,.22)]],.0017,6)
            stud(p,curve[5],.0034,FELT)
        tube(p,GOLD,[tip(0,k/10) for k in range(11)],.0026)
        star(p,tip(0,.57,.003),.015 if i%2==0 else .011,n)
        stud(p,tip(0,1),.004,FELT)
        queen.jewel(p,c+n*.003-UP*.007,.011,n)
        b=a+pi/8
        stud(p,(.062*sin(b),.064*cos(b),.978),.0044,FELT)
    for s in (-1,1):
        # Temple chains attach at the brow and sweep back behind the ears.
        necklace(p,[(0,.06,.96),(.022*s,.054,.953),(.042*s,.041,.955),
                    (.053*s,.029,.96),(.059*s,.009,.974)],15,.0023)
        for off in (0,.013):
            necklace(p,[(.059*s,.023,.972),(.057*s,.023,.934),
                        (.057*s,.022,.9-off),(.06*s,.015,.88-off),
                        (.061*s,.001,.891-off),(.063*s,-.008,.922),
                        (.064*s,-.011,.96)],23,.0027)
    star(p,(0,.06,.955),.011)
    p.ball(FELT,(0,.058,.944),(.0024,.0026,.005),n=8,m=5)


def coat(p,s):
    # A longer split tunic follows the thigh, opening before the kneecap.
    def at(u,t):
        a=.22+.91*pi*u+.13*t
        f=t*(.009*sin(35*u+1.4*t)+.006*cos(19*u-.58*t))
        x=s*sin(a)*(.126+.049*t+f)
        y=cos(a)*(.104+.031*t+f)-s*.046*t
        z=.539-(.236-.068*cos(a)+.023*sin(a))*t+.007*t*sin(27*u)
        return V((x,y,z))
    rows=[]
    for k in range(21):
        front=[at(i/44,k/20) for i in range(45)][::s]
        rows.append(front+[V((v.x*.958,v.y*.955,v.z)) for v in front[::-1]])
    p.rings(rows,CLOTH)
    for u in (0,.027,.97,1):
        tube(p,GOLD,[at(u,i/20) for i in range(21)],.0022)
    for t,mat,w in [(.84,TRIM,.003),(.87,GOLD,.002),(.97,GOLD,.002),(1,TRIM,.0038)]:
        tube(p,mat,[at(i/44,t) for i in range(45)],w)
    for i in range(11):
        pt=at(.045+i/11,.919)
        n=V((pt.x,pt.y+s*.043,0)).normalized()
        star(p,pt+n*.002,.013,n)


def saber(blade,case):
    # The curve starts past the last suspension strap. Along the initial
    # axial draw the tip rises through the open +X edge of the scabbard.
    queen_sword._blade(blade)
    levels=[.016,.067,.172,.284,.351,.384,.417,.441,.451,.485,.514,
            .542,.578,.611,.645,.665,.678]
    queen_sword._sleeve(case,HIDE,[(z,0) for z in levels])
    for z,w in [(.033,.017),(.12,.014),(.309,.014)]:
        queen_sword._mount(case,z,w)
    for z in (.542,.645):
        queen_sword._sleeve(case,TRIM,[(z-.009,.0006),(z-.006,.002),
                           (z+.006,.002),(z+.009,.0006)])
        star(case,(0,.012,z),.011)
    for s in (-1,1):
        tube(case,GOLD,[(s*(queen_sword._width(z)-.004),.0093,z)
                       for z in levels],.0015)
    for z in (.079,.212,.418,.595):
        star(case,(0,.01,z),.013)
    case.ball(GOLD,(0,0,.678),(.012,.012,.013))
    for part in (case,blade):
        for v in part.verts:
            v.x+=.09*(max(0,v.z-.351)/.314)**2
    queen_sword._grip(blade)
    # Swept quillons terminating in ivory buds.
    for s in (-1,1):
        path=[V((s*x,0,s*z)) for x,z in [(0,0),(.039,0),(.073,.007),
              (.091,.019),(.099,.034),(.097,.041),(.09,.044)]]
        tube(blade,TRIM,path,.008,10)
        for d in (-1,1):
            tube(blade,GOLD,[v+V((0,d*.008,0)) for v in path],.00185)
        stud(blade,path[-1],.0084,FELT)
        star(blade,(0,.011*s,0),.027,(0,s,0))


def decorate(j):
    # Gilded roundels over dark leather and linked mail. The sash wraps
    # from shoulder to hip, leaving a clear path for the moving arms.
    p=j['chest']
    livery(p,{PLATE:HIDE,SILVER:TRIM})
    p.rod(TRIM,(0,.091,.704),(0,.127,.704),.065,.061,n=36)
    p.rod(GOLD,(0,.127,.704),(0,.132,.704),.061,.054,n=36)
    for i in range(16):
        a=TAU*i/16
        stud(p,(.053*sin(a),.132,.704+.053*cos(a)),.0036,FELT)
    star(p,(0,.132,.704),.047)
    def sash(t,u):
        x=-.087+.175*t+.024*u
        z=.793-.196*t+.017*u
        y=.08+.046*sin(pi*t)+.009*(1-t)**4-.51*x*x+.002*sin(10*u+2*t)
        return V((x,y,z))
    rows=[]
    for i in range(25):
        points=[sash(i/24,u/6) for u in range(6,-7,-1)]
        rows.append(points+[pt-V((0,.008,0)) for pt in points[::-1]])
    p.rings(rows,CLOTH)
    for side in (-1,1):
        tube(p,GOLD,[sash(i/24,side) for i in range(25)],.0017)
    star(p,(-.078,.091,.785),.022)
    livery(j['hips'],{PLATE:CLOTH})
    for s in (-1,1):
        arm=j['upper',s]
        livery(arm,{PLATE:MAIL})
        livery(j['fore',s],{PLATE:TRIM,SILVER:GOLD})
        livery(j['thigh',s],{PLATE:MAIL,SILVER:GOLD})
        livery(j['shin',s],{PLATE:HIDE,SILVER:GOLD})
        livery(j['foot',s],{PLATE:HIDE})
        # Rounded engraved shoulder plates echo the hand shield.
        def fit(a,v,k):
            v.z-=.026*max(0,s*sin(a))**2*(1-k/6)
            return v
        rows=shell(arm,TRIM,[(.758,.055,.066,s*.109,0),(.769,.058,.069,s*.109,0),
             (.79,.058,.067,s*.107,0),(.808,.054,.061,s*.102,0),
             (.825,.044,.048,s*.096,0),(.837,.024,.032,s*.09,0),
             (.84,.008,.009,s*.09,0)],fit,40)
        for k in (0,1,4):
            edge(arm,rows[k],.0022,GOLD)
        for k in range(0,40,4):
            tube(arm,GOLD,[row[k] for row in rows[1:]],.0014)
            a=angle(k,40)
            queen.jewel(arm,rows[2][k],.006,(sin(a),cos(a),.23))
        star(arm,(s*.156,.001,.794),.025,(s,0,.58))


def build():
    queen.build(headdress=diadem,coat=coat,weapon=saber,decorate=decorate)
