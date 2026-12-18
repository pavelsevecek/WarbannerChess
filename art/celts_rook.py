"""A wheeled hillfort with an oak palisade, reed roof and bronze boar ram."""
from math import sin, cos, degrees, pi, tau
from forge import V, WOOD, HORSE, SKIN, HIDE, JADE, TRIM, GOLD, SILVER, VOID, CLOTH, PLUME
from soldier import tube
from soldier_surfaces import armor_material
from rook import SiegePart, SIDES, bolt
from celts_ornament import GREEN, triskele
import rook_carriage
import rook_motion
import rook_ram


UP=V((0,0,1))


def _boar(p):
    # Deep jowls and a long, dished bridge leading up to a broad striking face.
    def cast(mat,profile):
        rings=[]
        for y,w,lo,hi in profile:
            ring=[]
            for k in range(28):
                a=tau*k/28
                ring.append((w*cos(a)*(1+.08*sin(a)),y,(lo+hi-(hi-lo)*sin(a))*.5))
            rings.append(ring)
        p.rings(rings,mat)
    cast(TRIM,[(.383,.067,.346,.478),(.409,.084,.332,.497),
               (.449,.093,.327,.512),(.476,.091,.327,.502),(.504,.078,.336,.478),
               (.531,.062,.349,.448),(.557,.051,.351,.433),(.585,.046,.356,.43),
               (.604,.045,.375,.439)])
    for y,r,m in [(.388,.078,GOLD),(.397,.082,GREEN),(.407,.086,GOLD)]:
        p.rod(m,(0,y,.413),(0,y+.011,.413),r,r+.004,n=28)
    # Cast bristles form a sawtooth ridge behind the brow.
    for i in range(8):
        y=.414+.013*i
        h=.507-.003*i-.00065*i*i
        p.rod(GOLD,(0,y,h-.017),(0,y-.028,h+.041-.003*i),.016,.003,n=7)
    cast(GOLD,[(.591,.045,.372,.441),(.61,.056,.368,.45),(.62,.05,.373,.446)])
    for s in SIDES:
        p.ball(VOID,(s*.022,.62,.414),(.01,.001,.018),(0,s*18,0),12,7)
        # A folded, pointed ear above the heavy brow.
        ear=[(s*.05,.437,.459),(s*.09,.432,.469),(s*.114,.408,.533),
             (s*.067,.441,.504),(s*.05,.437,.459)]
        p.rings([[V(q)+V((0,dy,0)) for q in ear[:-1]][::-s]
                 for dy in (-.014,0)],TRIM,False)
        tube(p,GOLD,ear,.004,6)
        eye=V((s*.06,.512,.434))
        n=V((s*.78,.615,.117))
        for m,r,h in [(VOID,.017,.003),(GOLD,.013,.006),(GREEN,.01,.009),(VOID,.006,.011)]:
            p.rod(m,eye+n*(h-.004),eye+n*h,r,n=16)
        bolt(p,eye+n*.012+UP*.004,n,.002,SILVER)
        for m,r,line in [
            (GOLD,.008,[(.092,.453,.434),(.074,.483,.463),(.054,.517,.451),(.038,.55,.433)]),
            (VOID,.004,[(.089,.476,.385),(.071,.509,.376),(.048,.55,.379),(.039,.595,.385)]),
            (GOLD,.004,[(.09,.474,.378),(.069,.509,.368),(.044,.55,.37),(.037,.595,.378)])]:
            tube(p,m,[(s*x,y,z) for x,y,z in line],r,8)
        # An outward curling pair of tusks tipped with polished ivory.
        profile=[(.048,.544,.369,.021),(.066,.554,.371,.02),
                 (.085,.56,.382,.016),(.096,.564,.403,.011),
                 (.099,.562,.426,.006),(.095,.554,.449,.0006)]
        for i,((x,y,z,r),(u,v,w,t)) in enumerate(zip(profile,profile[1:])):
            p.rod(GOLD if i==0 else SILVER,(s*x,y,z),(s*u,v,w),r,t,n=12)
            p.ball(SILVER,(s*u,v,w),(t,t,t),n=10,m=6)


def _ram(joint):
    for d,end in [(-1,"Rear"),(1,"Front")]:
        y=d*rook_ram.SPAN
        sling=joint(("sling",d),"Sling_"+end,(0,y,rook_ram.PIVOT),"chassis")
        rook_ram._suspension(sling,y)
    beam=joint("ram","Battering_ram",(0,rook_ram.SPAN,rook_ram.HEIGHT),("sling",1))
    rook_ram._log(beam)
    rook_ram._ironwork(beam)
    _boar(joint("boar","Boar_head",(0,.4,.41),"ram"))


def _shield(p,s):
    # Oval hide shield with a central spiral boss, suspended on each flank.
    n=V((s,0,0))
    c=V((s*.29,0,.49))
    def ring(t,d=0):
        return [c+V((0,s*.132*t*cos(a),.179*t*sin(a)))+n*(d+.03*(1-t*t))
                for a in (tau*i/44 for i in range(44))]
    p.rings([ring(1,-.019),ring(1),ring(.78),ring(.52),ring(.06)],CLOTH)
    for t,r,m in [(1,.009,GOLD),(.93,.005,GREEN),(.88,.003,TRIM)]:
        tube(p,m,ring(t),r,7,True)
    for i in range(0,44,2):
        bolt(p,ring(.93,.004)[i],n,.005,GOLD)
    for d in SIDES:
        # Twin S-scrolls fill the ends of the shield.
        path=[]
        for i in range(35):
            t=i/34
            a=t*tau*1.29-.46
            r=.049-.043*t
            y,z=d*r*cos(a),d*(.102+r*sin(a))
            path.append(c+V((0,y,z))+n*(.034-.03*((y/.132)**2+(z/.179)**2)))
        tube(p,TRIM,path,.007,7)
        tube(p,GOLD,[q+.004*n for q in path],.003,6)
    triskele(p,c+n*.033,.067,n)


def _palisade(p,s):
    x=.198*s
    for d in SIDES:
        p.box(WOOD,(x,d*.269,.477),(.078,.078,.49),.005)
        # Painted doorposts flank the gap swept by the beam.
        p.box(CLOTH,(x,d*.311,.481),(.074,.012,.384),.002)
        for z in (.27,.678):
            p.box(TRIM,(x,d*.269,z),(.086,.096,.041),.004)
            bolt(p,(x,d*.318,z),(0,d,0),.012,GOLD)
        for k in (-1,0,1):
            a=V((x,d*.318,.481+.109*k))
            tube(p,GOLD,[a+V((u,0,v)) for u,v in
                 [(0,.05),(.029,0),(0,-.05),(-.029,0)]],.004,7,True)
            bolt(p,a,(0,d,0),.014,GREEN)
    # Hewn logs with alternating heartwood and sapwood. Their sharpened tops
    # rise along the sides of the circular watch platform.
    for i in range(-5,6):
        y=.055*i
        h=.804+.034*cos(i*pi/2)+.028*(i%2)
        mat=(WOOD,HORSE,WOOD,SKIN)[i%4]
        p.loft(mat,[(z,r,r,s*.239,y) for z,r in [
            (.231,.027),(.319,.029),(.71,.028),(h-.068,.028),(h,.002)]],
            n=8,smooth=False,phase=pi/8)
    for z in (.318,.653):
        p.box(WOOD,(s*.264,0,z),(.028,.623,.037),.003)
        for i in (-5,-4,4,5):
            y=i*.055
            bolt(p,(s*.278,y,z),(s,0,0),.006,TRIM)
            for d in SIDES:
                tube(p,JADE,[(s*.235,y+d*.026,z-.042),(s*.282,y+d*.015,z-.02),
                     (s*.282,y-d*.015,z+.02),(s*.235,y-d*.026,z+.042)],.004)
    _shield(p,s)


def _tower(p):
    for s in SIDES:
        p.box(WOOD,(0,s*rook_ram.SPAN,.714),(.468,.058,.056),.005)
    p.loft(WOOD,[(.724,.296,.296),(.748,.303,.303),(.755,.299,.299)],32)
    # Whitewashed or blue-painted daub panels between oak uprights.
    for i in range(12):
        a=tau*i/12
        n=V((cos(a),sin(a),0))
        side=UP.cross(n)
        angle=(0,0,degrees(a))
        def block(m,x,y,z,d,w,h):
            p.box(m,n*x+side*y+UP*z,(d,w,h),.002,angle)
        block(CLOTH,.24,0,.856,.025,.139,.225)
        block(WOOD,.248,.066,.856,.03,.024,.223)
        if i%3:
            block(VOID,.254,0,.866,.009,.034,.105)
            for s in SIDES:
                block(HORSE,.26,s*.022,.866,.015,.009,.106)
                block(TRIM,.261,0,.866+s*.057,.016,.064,.013)
        else:
            triskele(p,n*.257+UP*.868,.049,n)
    for z,r,m in [(.747,.288,GOLD),(.761,.281,GREEN),(.778,.272,TRIM),
                  (.945,.276,WOOD),(.958,.28,GOLD)]:
        p.rod(m,(0,0,z-.008),(0,0,z+.008),r,n=48)


def _roof(p):
    # Overlapping courses of bundled reeds. Uneven ends at each eave and
    # raised strands carry the radial grain around the entire cone.
    for k,(z,r,top,tip,count) in enumerate([
            (.952,.372,1.102,.256,128),(1.056,.309,1.217,.167,104),
            (1.165,.228,1.303,.095,80),(1.261,.148,1.404,.022,52)]):
        def at(a,t,extra=0):
            w=r+(tip-r)*t-.012*sin(pi*t)+extra
            w+=.004*sin(17*a+k)+.002*cos(28*a)
            h=z+(top-z)*t+(.005*cos(19*a)+.003*sin(31*a))*(1-t)
            return V((w*cos(a),w*sin(a),h))
        def ring(t,d=0):
            return [at(tau*i/count,t,d) for i in range(count)]
        p.rings([ring(-.056,-.037),ring(0),ring(.35),ring(1)],JADE)
        for i in range(count):
            a=tau*i/count
            low=at(a,-p.rng.uniform(0,.07),.002)
            mid=at(a+.008,.35,.003)
            high=at(a+.014,.92,.002)
            m=(HORSE,JADE,WOOD,JADE,JADE)[i%5]
            w=p.rng.uniform(.002,.005)
            p.rod(m,low,mid,w,w*.8,n=5)
            p.rod(m,mid,high,w*.8,.001,n=5)
        tube(p,HIDE,ring(.26,.005),.006,6,True)
        tube(p,JADE,ring(.29,.008),.003,6,True)
    # A team-colored wool binding and gold braid cap the upper course.
    p.loft(CLOTH,[(1.294,.13,.13),(1.368,.064,.064)],48)
    for z,r,m in [(1.294,.13,TRIM),(1.304,.121,GOLD),(1.355,.075,GREEN),(1.368,.064,GOLD)]:
        tube(p,m,[(r*cos(a),r*sin(a),z) for a in (tau*i/48 for i in range(48))],.005,7,True)


def _pennon(p):
    p.rod(WOOD,(0,0,1.344),(0,0,1.55),.015,.01)
    for h,r in [(1.387,.042),(1.413,.018),(1.53,.015)]:
        p.rod(GOLD,(0,0,h),(0,0,h+.012),r,r*.83)
    p.ball(GOLD,(0,0,1.556),(.02,.02,.024))
    p.rod(GOLD,(0,0,1.562),(0,0,1.606),.014,.0004,8,False)
    # Forked, wind-blown field, sewn to the crown of the roundhouse.
    def at(u,v):
        t=u*(1-.29*(1-abs(v))*max(0,2*u-1))
        return V((.009+.307*t,-.16*t+.023*sin(tau*t*1.31),
                  1.478+.058*v+.012*sin(9*t+v)-.037*t))
    for sign in SIDES:
        shift=V((0,.001*sign,0))
        base=len(p.verts)
        for i in range(29):
            for j in range(17):
                p.verts.append(at(i/28,j/8-1)+shift)
                if i and j:
                    m=CLOTH
                    if j in (1,16) or i in (2,28):
                        m=GOLD
                    elif j in (3,14) or i==4:
                        m=GREEN
                    elif j in (2,15):
                        m=PLUME
                    ix=len(p.verts)-1
                    p.face([ix-18,ix-17,ix,ix-1][::sign],m,True)
        triskele(p,at(.30,0)+3*shift,.032,(sign,sign,0))


def build():
    armor_material("siege","Hillfort • woven reeds, oak and cast bronze")
    root=SiegePart("Root")
    j={}
    def joint(key,name,pivot,parent):
        part=j[key]=SiegePart(name,pivot,root if parent is None else j[parent])
        return part
    rook_carriage.build(joint)
    _ram(joint)
    for s,label in [(-1,"Left"),(1,"Right")]:
        _palisade(joint(("truss",s),"Palisade_"+label,(s*.198,0,.235),"chassis"),s)
    _tower(joint("joists","Roundhouse",(0,0,.715),"chassis"))
    _roof(joint("crown","Thatch",(0,0,.947),"chassis"))
    _pennon(joint("mast","Pennon",(0,0,1.386),"crown"))
    root.finish()
    for part in j.values():
        part.finish()
        if part.mesh and part.mesh.validate():
            raise ValueError("Invalid geometry on "+part.obj.name)
    rook_motion.animate(j)
