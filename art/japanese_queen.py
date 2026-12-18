"""Armored court lady with a gilt comb, blossom pins and a long curved sword."""
from math import sin, cos, pi
from forge import (V, TAU, WOOD, HORSE, PLATE, TRIM, GOLD, GEM, FELT, CLOTH, VOID,
                   HIDE, IRON, SILVER)
from soldier import tube, stud
from eastern_royals import livery
from japanese_royals import mon, sode, UP
from queen_hair import _scalp, _lock, _section
import queen_sword
import queen


def blossom(p,c,r):
    for k in range(5):
        a=k*TAU/5
        b=c+V((sin(a),0,cos(a)))*r*.58
        p.ball(GOLD,b,(r*.31,.004,r*.46),(0,72*k,0),9,5)
    stud(p,c+V((0,.004,0)),r*.32,FELT)


def streamers(p):
    # Two silk tails share the hair rig, flowing toward the free shoulder
    # where the moving blade will clear the lower edge of the sash.
    for i in range(2):
        def at(t,u):
            z=940-t*(355-67*i)+u*10*t
            x,w,y,bow=_section(min(937,z))
            x+=(-19+42*i)*sin(t*pi*.75)+u*(14+6*t)
            y+=3*cos(4*t+u*2)-8-11*i
            return V((x,y,z))*.001
        rows=[]
        for j in range(29):
            path=[at(j/28,k/5-1) for k in range(11)]
            rows.append(path[::-1]+[v+V((0,.005,0)) for v in path])
        p.rings(rows,CLOTH)
        for s in (-1,1):
            tube(p,GOLD,[at(j/28,s) for j in range(29)],.0018)
        for t in (.89,.975):
            tube(p,TRIM,[at(t,k/5-1) for k in range(11)],.002)


def updo(p,joint):
    _scalp(p)
    livery(p,{WOOD:VOID})
    # Large swept side rolls, gathered high into a looped knot.
    p.ball(VOID,(0,-.043,.991),(.077,.061,.073),n=36,m=18)
    for s in (-1,1):
        p.ball(VOID,(s*.047,-.009,.965),(.033,.055,.035),n=24,m=14)
        for i in range(10):
            t=i/9
            path=[(s*17,40,966+18*t,4),(s*(49+10*t),25,952+t*38,11),
                  (s*(72-9*t),-15,945+t*47,9),(s*51,-54,941+t*50,10),
                  (s*23,-64,956+t*38,3)]
            _lock(p,path,i,.82,8,3,IRON if i==4 else VOID)
    for i in range(-8,9):
        t=i/9
        a=abs(t)
        path=[(37*t,-48,914,6),(62*t,-91+24*a,942,11),
              (73*t,-99+28*a,992,13),(66*t,-85+24*a,1037-26*a,12),
              (59*t,-43,1060-36*t*t,12),(42*t,-6,1039-15*a,12),
              (42*t,3,1001,8)]
        _lock(p,path,i,.91,8,3,VOID)
    # Arched comb at the hairline, with individually set teeth and pearls.
    def arch(u):
        return V((u*.063,.036-.026*u*u,1.034-.033*u*u))
    for i in range(-10,11):
        pt=arch(i/10)
        p.rod(TRIM,pt-UP*.043,pt,.0015,.0026,7)
        stud(p,pt+V((0,.002,.006)),.003,FELT)
    for k in range(3):
        tube(p,GOLD if k!=1 else TRIM,[arch(i/16)-UP*.006*k for i in range(-16,17)],.004)
    mon(p,(0,.043,1.027),.023)
    for s in (-1,1):
        for i in range(3):
            tip=V((s*(.126-.013*i),-.023,.978+.029*i))
            p.rod(TRIM,(s*.01,-.012,.952),tip,.0038,.0022)
            blossom(p,tip,.015 if i!=1 else .02)
        # Dangling pins catch the light on either side of the face.
        for i in range(3):
            c=V((s*(.078+.009*i),.024,.972-.005*i))
            p.rod(GOLD,(s*.056,-.017,.971),c,.0018)
            tip=c-UP*(.074-.012*i)
            tube(p,TRIM,[c,tip],.001)
            for k in range(4):
                stud(p,c.lerp(tip,k/4),.003,FELT)
            p.ball(GOLD,tip,(.004,.003,.009),n=8,m=6)
        blossom(p,V((.078*s,.027,.975)),.022)
    tube(p,GOLD,[(.069*sin(TAU*i/36),-.061+.052*cos(TAU*i/36),.969)
                 for i in range(36)],.005,8,True)
    mon(p,(0,-.119,.973),.022,(0,-1,0))
    streamers(joint('tresses','LooseHair',(0,0,0)))


def coat(p,s):
    # The overlapping split skirt opens over the knees as she steps.
    def pleat(u,t):
        a=.048+u*3.08+.13*t
        fold=(.006+.008*t)*sin(46*u+t*.7)+.004*sin(66*u-2*t)
        return V((s*sin(a)*(.112+.086*t+fold),cos(a)*(.084+.062*t+fold)-s*.045*t,
                .561-t*(.343-.081*cos(a)+.019*sin(a))+.014*t*cos(16*u)))
    for lo,hi,mat in [(0,.75,CLOTH),(.75,.78,TRIM),(.78,.925,VOID),
                       (.925,.94,GOLD),(.94,.976,CLOTH),(.976,1,TRIM)]:
        rows=[]
        for t in (lo,(lo+hi)*.5,hi):
            face=[pleat(i/64,t) for i in range(65)][::s]
            rows.append(face+[V((v.x*.96,v.y*.96,v.z)) for v in face[::-1]])
        p.rings(rows,mat,True,False)
    for u in (0,.036,.974,1):
        tube(p,GOLD,[pleat(u,i/23) for i in range(24)],.0023)
    # Repeating arcs of gold thread over lacquer-black silk.
    for k in range(10):
        for r in (1,.67,.34):
            arc=[pleat(.05+.1*k+.05*r*cos(i*pi/12),.914-.12*r*sin(i*pi/12))
                 for i in range(13)]
            tube(p,GOLD,arc,.0017,5)


def katana(blade,case):
    # A narrow, single-edged sword with a bevel raised below the spine.
    # The tip curves through the draw slot as the arm lifts the blade.
    rows=[]
    for z,w in [(.002,.017),(.14,.016),(.31,.015),(.39,.014),(.45,.0135),
                (.5,.013),(.55,.0125),(.59,.0115),(.622,.011),(.641,.01),
                (.65,.008),(.658,.005),(.665,.0002)]:
        rows.append([(w*u,.0038*v,z) for u,v in
                     [(1,0),(.24,.86),(-.44,1),(-1,.63),(-1,-.63),(-.44,-1),(.24,-.86)]])
    blade.rings(rows,SILVER,False)
    levels=[.017,.067,.17,.31,.35,.4,.46,.51,.55,.59,.63,.65,.67]
    queen_sword._sleeve(case,HIDE,[(z,0) for z in levels])
    livery(case,{HIDE:VOID})
    for z,w in [(.034,.016),(.12,.015),(.309,.016)]:
        queen_sword._mount(case,z,w)
    for z in (.218,.418,.54,.647):
        queen_sword._sleeve(case,GOLD,[(z-.003,.001),(z+.003,.001)])
    for z in (.078,.176,.26,.36,.476,.593):
        mon(case,(0,.01,z),.011)
    case.ball(TRIM,(0,0,.672),(.011,.01,.01))
    for part in (blade,case):
        for v in part.verts:
            v.x+=.09*(max(0,v.z-.351)/.314)**2
    # Round pierced guard and a crossed silk wrap over pale rayskin.
    blade.loft(VOID,[(-.007,.037,.034),(-.004,.042,.038),(.003,.042,.038),
                     (.005,.037,.034)],n=32)
    tube(blade,GOLD,[(.042*sin(TAU*i/32),.038*cos(TAU*i/32),0) for i in range(32)],.0027,6,True)
    for i in range(8):
        a=i*TAU/8
        stud(blade,(.031*sin(a),.028*cos(a),-.007),.004,GOLD)
    blade.loft(FELT,[(-.2,.011,.009),(-.007,.011,.009)])
    for s in (-1,1):
        tube(blade,VOID,[(.011*cos(i*TAU/14),s*.009*sin(i*TAU/14),-.196+.183*i/98)
                         for i in range(99)],.0032,6)
    for z in (-.199,-.013,.009):
        blade.loft(GOLD,[(z-.006,.014,.013),(z+.006,.014,.013)])


def decorate(j):
    livery(j['head'],{HORSE:VOID})
    p=j['chest']
    livery(p,{PLATE:VOID,SILVER:TRIM})
    # Two folded silk lapels cross the dark cuirass.
    for s in (1,-1):
        def point(u,t):
            return V((s*(.074-.134*t+.021*u),
                    .076+.062*sin(t*pi*.79)-.004*u*u-s*.005+.009*sin(t*2*pi),
                    .812-.201*t-.015*u))
        rows=[]
        for i in range(22):
            front=[point(k/4-1,i/21) for k in range(9)][::s]
            rows.append(front+[v-V((0,.008,0)) for v in front[::-1]])
        p.rings(rows,CLOTH)
        for u in (-1,1):
            tube(p,GOLD,[point(u,k/21) for k in range(22)],.002)
    mon(p,(0,.14,.694),.031)
    livery(j['hips'],{PLATE:CLOTH,HIDE:VOID})
    for s in (-1,1):
        arm=j['upper',s]
        livery(arm,{PLATE:CLOTH})
        sode(arm,s)
        for part in ('fore','hand','shin','foot'):
            livery(j[part,s],{PLATE:VOID,SILVER:TRIM})
        livery(j['thigh',s],{PLATE:IRON})


def build():
    queen.build(headdress=updo,coat=coat,weapon=katana,decorate=decorate)
