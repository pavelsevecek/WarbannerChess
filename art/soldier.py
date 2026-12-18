"""Pawn-specific fifteenth-century harness. Z up, +Y forward, soles at zero.
Coordinates and pivots are in units of a square (approximately an adult's height).
"""
from forge import *
from soldier_surfaces import armor_material, MAIL

# Seams of the elliptical lofts run down the spine, not across the breast.
def angle(k,n):
    return pi - TAU*k/n


class SoldierPart(Part):
    def face(self,inds,mat,smooth=False,planar=None):
        if not planar:
            verts=[self.verts[i] for i in inds]
            a,b,c=verts[:3]
            normal=(b-a).cross(c-a)
            i,j=((1,2),(0,2),(0,1))[max(range(3),key=lambda k:abs(normal[k]))]
            scale=min(3.0,.93/max(.001,max(max(v[k] for v in verts)-min(v[k] for v in verts) for k in [i,j])))
            u,v=[(sum(q[k] for q in verts)/len(verts)*scale+.5)//1 for k in [i,j]]
            planar=lambda pt:(pt[i]*scale+.5-u,pt[j]*scale+.5-v)
        super().face(inds,mat,smooth,planar)


def stud(p,pt,r=.0025,mat=TRIM):
    p.ball(mat,pt,(r,r,r),n=7,m=4)


def tube(p,mat,path,r,n=6,closed=False):
    """Rolled edges, cords and straps following a curved surface."""
    pts=list(map(V,path))
    rows=[]
    axis=V((0,0,1))
    for k,pt in enumerate(pts):
        left=pts[k-1] if k or closed else pt
        right=pts[(k+1)%len(pts)] if k+1<len(pts) or closed else pt
        d=(right-left).normalized()
        if abs(d.dot(axis))>.96:
            axis=d.orthogonal()
        axis=(axis-axis.dot(d)*d).normalized()
        v=d.cross(axis)
        rows.append([pt+r*(axis*cos(TAU*i/n)+v*sin(TAU*i/n)) for i in range(n)])
    if closed:
        rows.append(rows[0])
    p.rings(rows,mat,True,not closed)


def shell(p,mat,profile,shape=None,n=24,cap=True):
    """Formed sheet with cross-sections given from the bottom up."""
    rings=[]
    for z,rx,ry,*xy in profile:
        cx,cy=xy or (0,0)
        row=[]
        for i in range(n):
            t=angle(i,n)
            v=V((cx+rx*sin(t),cy+ry*cos(t),z))
            if shape:
                v=V(shape(t,v,len(rings)))
            row.append(v)
        rings.append(row)
    p.rings(rings,mat,True,cap)
    return rings


def edge(p,ring,r=.00165,mat=SILVER):
    tube(p,mat,ring,r,closed=True)


def strip(p,mat,rows):
    # Open folded strips are solid at the edge. Avoid coplanar backfaces.
    p.rings(rows,mat,True,False)


def buckle(p,x,y,z,w,h):
    for s in [-1,1]:
        p.box(TRIM,(x+s*w/2,y,z),(.003,.005,h+.003),.001)
        p.box(TRIM,(x,y,z+s*h/2),(w,.005,.003),.001)
    p.rod(TRIM,(x-.003,y+.003,z),(x+w*.62,y+.003,z),.0015,n=7)


def cuirass(p,collar=True):
    # Raised medial ridge and flared armholes on a deep, tapered breastplate.
    shell(p,MAIL,[(.588,.083,.063),(.692,.103,.069),
                  (.773,.104,.066),(.808,.082,.054),(.824,.062,.046)])
    def swell(a,v,k):
        side=abs(sin(a))
        if cos(a)>0:
            v.y+=.012*max(0,1-side*3)**1.4
            v.y+=.004*(1-side)*sin(13*a)**2*(k<4)
        if k>=6:
            v.z-=.026*cos(a)**2
        if k<=1:
            v.z-=.01*max(cos(a),0)
        return v
    rows=shell(p,PLATE,[(.607,.088,.071),(.62,.088,.071),
             (.663,.099,.075),(.704,.113,.085),
             (.746,.116,.089),(.776,.106,.083),
             (.805,.089,.068),(.816,.08,.064)],swell,40)
    edge(p,rows[-1],.0031)
    for s in (-1,1):
        # Harness straps over shoulders with squared tabs and mushroom rivets.
        tube(p,HIDE,[(s*.082,-.049,.774),(s*.082,-.025,.812),
                     (s*.08,.022,.811),(s*.076,.056,.763)],.011)
        p.box(HIDE,(s*.077,.057,.775),(.023,.013,.044),.003,(14,0,-s*27))
        for z in [.762,.777]:
            stud(p,(s*.077,.065,z),.0035)
        tube(p,SILVER,[(s*.086,.061,.778),(s*.102,.05,.736),
                         (s*.104,.032,.7),(s*.1,.019,.67)],.0025)
    # The lower plackart overlaps the broad upper plate in a tapered point.
    def peak(a,v,k):
        if k>=2:
            v.z+=(.025 if k==2 else .066)*max(0,1-abs(sin(a)))**1.7
        if cos(a)>0:
            v.y+=.014*max(0,1-abs(sin(a))*3)**1.4
        return v
    rows=shell(p,PLATE,[(.593,.089,.07),(.617,.094,.076),
               (.654,.102,.081),(.676,.11,.089)],peak,40,False)
    edge(p,rows[-1],.0023)
    for k in range(12,30,4):
        stud(p,rows[-1][k]+V((0,.001,-.009)),.0026)
    for i in range(3):
        z=.594+.016*i
        rx=.102-i*.004
        f=shell(p,PLATE,[(z,rx,.085-i*.003),(z+.019,rx-.005,.08-i*.003)],n=32,cap=False)
        edge(p,f[0],.0016,IRON)
    # The bishop has a separate low gorget and wool collar under his chin.
    if not collar:
        return
    # Padded collar and aventail.
    shell(p,MAIL,[(.778,.092,.074),(.812,.083,.071),(.831,.061,.06,0,.005),
                  (.857,.049,.052,0,.01)],n=32)
    for h in range(3):
        z=.793+h*.01
        def crease(a,v,k):
            v.z+=.008*sin(2*a+h*.34)-.009*cos(a)+.002*sin(5*a)
            v.y+=.009*max(cos(a),0)
            return v
        shell(p,CLOTH if h!=1 else PLUME,[(z,.099-h*.007,.078-h*.005),
              (z+.009,.101-h*.007,.08-h*.005),(z+.02,.087-h*.007,.068-h*.005),
              (z+.014,.078-h*.007,.06-h*.005)],crease,32)


def belt_and_skirts(p):
    # Quilted split tunic under an exposed hem of riveted mail.
    def pleat(a,v,k):
        f=.0045*cos(a*12+.41*k)+.0025*sin(a*19+.34*k)
        v.x+=sin(a)*f
        v.y+=cos(a)*f
        v.z+=(.004*sin(a*6+.5)-.005*cos(a))*(k==0)
        if v.z<.486:
            v.y+=max(0,cos(a))*.013*(.486-v.z)/.074
        return v
    tunic=shell(p,CLOTH,[(.413,.139,.109),(.454,.133,.101),(.516,.12,.081),
                  (.595,.093,.074)],pleat,56)
    edge(p,tunic[0],.002,HIDE)
    shell(p,MAIL,[(.444,.14,.108),(.491,.126,.094),(.574,.112,.092),
                  (.598,.099,.079)],pleat,48)
    def slant(a,v,k):
        v.z+=.012*sin(a)
        return v
    for i in range(3):
        z=.534+.019*i
        w=.125-i*.005
        sleeve=shell(p,PLATE,[(z,w,.096-.003*i),(z+.011,w-.002,.095-.003*i),
                     (z+.029,w-.01,.087-.003*i)],n=32,cap=False)
        edge(p,sleeve[0],.0016)
        for idx in [9,12,20,23]:
            stud(p,sleeve[1][idx],.0024)
    belt=shell(p,HIDE,[(.559,.128,.098),(.568,.127,.097),
               (.589,.122,.095),(.593,.119,.094)],slant,40,False)
    for row in (belt[0],belt[-1]):
        edge(p,row,.0016,HORSE)
    buckle(p,.016,.101,.578,.046,.032)
    for i in [10,12,14,16,17,23,25,27]:
        stud(p,belt[1][i]+V((0,0,.005)),.00245)
    for s in [-1,1]:
        p.box(HORSE,(s*.073,.078,.577+s*.008),(.011,.012,.046),.002,(0,-7,-s*26))
    # Utility pouch on hip. Flap and suspension are separate from the strap.
    p.box(HIDE,(.124,-.014,.517),(.051,.084,.078),.011,(0,4,-5))
    p.box(HORSE,(.137,-.014,.541),(.04,.085,.043),.009,(0,5,-5))
    p.box(HIDE,(.155,-.014,.521),(.008,.016,.05),.003)
    stud(p,(.16,-.014,.512),.004)
    for i in [-1,1]:
        p.box(HIDE,(.126,i*.023-.01,.565),(.014,.014,.065),.003)
    # Empty leather scabbard hangs from the off-side sword belt.
    tip=V((-.158,-.324,.254))
    mouth=V((-.132,.017,.556))
    direction=(mouth-tip).normalized()
    p.rod(HIDE,tip,mouth,.01,.018,10)
    p.rod(IRON,tip-direction*.008,tip+direction*.039,.008,.013,10)
    p.rod(TRIM,mouth-direction*.02,mouth,.02,.02,10)
    for k in [.08,.19]:
        tube(p,HORSE,[(-.11,-.044,.576),mouth-direction*k],.006)
    p.rod(IRON,mouth-direction*.145,mouth-direction*.158,.018,.017,10)


def drape(p):
    # Short, offset, wind-folded infantry mantle with a weathered double hem.
    def pleats(u,t):
        wave=.012*sin(u*13+1.7*t)+.006*cos(u*22-2*t)
        return V((u*(.119+.014*t)+.051*t*t, -.075-.074*t-.038*sin(t*pi)+
                  .044*u*u+wave*(.6+.75*t), .806-.37*t+
                  .036*t*u+.021*t*u*u+.006*t*sin(u*17)+.012*cos(u*4)*(1-t)))
    samples=36
    levels=[0,.09,.22,.4,.6,.78,.92,.937,.963,.974,1.]
    for k,(t0,t1) in enumerate(zip(levels,levels[1:])):
        rows=[]
        for t in (t0,t1):
            rows.append([pleats(2*i/samples-1,t)+V((0,d,0)) for d,inds in
                        [(0,range(samples,-1,-1)),(.004,range(samples+1))] for i in inds])
        strip(p,FELT if k in [6,8] else CLOTH,rows)
    for side in [-1,1]:
        tube(p,HIDE,[pleats(side,t) for t in levels],.0018)
    # A sewn pale chevron follows the folds instead of a floating emblem.
    for side in [-1,1]:
        for i in range(12):
            a,b=side*i/22,side*(i+1)/22
            ix=len(p.verts)
            for u,v in [(a,0),(a,.043),(b,.043),(b,0)]:
                p.verts.append(pleats(u,.335+abs(u)*.32+v)-V((0,.0022,0)))
            face=[ix,ix+1,ix+2,ix+3]
            p.face(face if side>0 else face[::-1],FELT)


def leg(thigh,shin,boot,s,tassets=True):
    h,k,a=thigh.pivot,shin.pivot,boot.pivot
    def bend(t,v,i):
        # Follow the slightly flexed leg in the authored rest pose.
        center=k.lerp(h if v.z>k.z else a,
                    (v.z-k.z)/((h.z if v.z>k.z else a.z)-k.z))
        return (v.x+center.x,v.y+center.y,v.z)
    shell(thigh,MAIL,[(.278,.035,.038),(.353,.042,.045),
                      (.46,.052,.058),(.544,.05,.06)],bend)
    def thigh_shape(t,v,i):
        v.y+=.006*max(cos(t),0)**9
        if i==3:
            v.z+=.015*max(cos(t),0)
        return bend(t,v,i)
    rows=shell(thigh,PLATE,[(.30,.038,.043),(.332,.043,.051),(.375,.05,.058),
                           (.398,.054,.06)],thigh_shape)
    edge(thigh,rows[-1])
    for z,r in [(.332,.047),(.379,.056)]:
        r1=shell(thigh,HIDE,[(z,r,r+.013),(z+.012,r+.002,r+.014)],bend,n=24,cap=False)
        stud(thigh,r1[0][4 if s==1 else 12]+V((0,0,.005)),.003)
    if tassets:
        # A small articulated tasset on either side of the split in the skirt.
        for x in [s*.039,s*.087]:
            thigh.box(HIDE,(x,.094,.529),(.015,.019,.059),.003,(4,0,-s*16))
        for i in range(3):
            z=.422+.032*i
            w=.051+.002*i
            y=.102+.011*(2-i)
            a0=s*.061
            def lames(t,v,row_index):
                v.y-=s*(v.x-a0)*.37
                v.z+=s*(v.x-a0)*.13
                return v
            rows=shell(thigh,PLATE,[(z,w*.78,.013,a0,y),(z+.008,w,.015,a0,y),
                       (z+.035,w,.012,a0,y-.006),(z+.048,w*.94,.009,a0,y-.011)],lames,16)
            edge(thigh,rows[1],.00165,IRON)
            for idx in [6,10]:
                stud(thigh,rows[1][idx]+V((0,.001,.006)))
    # Poleyn with a swept lateral fan and sliding upper and lower lames.
    shell(shin,MAIL,[(.24,.033,.034),(.284,.04,.049),(.321,.037,.041)],bend)
    rows=shell(shin,PLATE,[(.251,.034,.044),(.267,.043,.057),
                (.29,.045,.064),(.303,.043,.06),(.323,.039,.047)],bend)
    edge(shin,rows[0])
    edge(shin,rows[-1])
    shin.ball(PLATE,k+V((s*.043,-.008,.001)),(.011,.057,.039),(-26,0,0),n=14,m=7)
    stud(shin,k+V((s*.054,0,0)),.0043)
    # Greaves conform to the calf. A sharp arris runs down the shin.
    def greave(t,v,i):
        v.y+=.009*max(0,cos(t))**19
        return bend(t,v,i)
    rows=shell(shin,PLATE,[(.051,.028,.036),(.08,.025,.029),(.117,.027,.032),
              (.172,.036,.044),(.202,.038,.045),(.236,.034,.039),(.264,.035,.041)],greave)
    for idx in (0,-1):
        edge(shin,rows[idx],.0018)
    for z,r in [(.082,.028),(.213,.04)]:
        band=shell(shin,HIDE,[(z,r,r+.012),(z+.011,r,r+.012)],bend,n=24,cap=False)
        stud(shin,band[0][5 if s==1 else 15]+V((s*.001,0,.006)),.003)
    x,y=a.xy
    shell(boot,HIDE,[(.001,.029,.077,x,y+.037),(.012,.03,.077,x,y+.037),
                    (.032,.031,.074,x,y+.033),(.047,.029,.054,x,y+.016),
                    (.066,.029,.037,x,y),(.081,.028,.032,x,y)])
    shell(boot,VOID,[(.0002,.03,.077,x,y+.037),(.01,.032,.078,x,y+.037)])
    # Overlapping foot plates with an arched instep and rounded, flattened toe.
    for i in range(6):
        t=i/5
        yy=y+.02+t*.081
        z=.066-.035*t
        w=.032-.011*t**4
        foot=shell(boot,PLATE,[(.015,w,.022,x,yy),(.52*z+.009,w+.001,.02,x,yy),
                    (z-.005,w*.83,.02,x,yy),(z,.007,.018,x,yy)],n=14)
        if i==5:
            edge(boot,foot[0],.0015,IRON)
        stud(boot,(x+s*w*.88,yy,.54*z+.012),.0019)


def arm(upper,fore,hand,s):
    shoulder,elbow,wrist=upper.pivot,fore.pivot,hand.pivot
    def upper_arm(t,v,i):
        center=elbow.lerp(shoulder,(v.z-elbow.z)/(shoulder.z-elbow.z))
        return (v.x+center.x,v.y+center.y,v.z)
    shell(upper,MAIL,[(.606,.033,.033),(.691,.044,.048),
              (.762,.04,.039),(.782,.028,.03)],upper_arm)
    shell(upper,PLATE,[(.643,.034,.037),(.69,.045,.05),(.728,.046,.053)],upper_arm)
    shell(upper,HIDE,[(.651,.037,.042),(.664,.041,.044)],upper_arm,cap=False)
    # Nested asymmetric spaulders. The long plate protects the back, the
    # inner front edge is cut away to clear the breastplate when striking.
    for i in range(4):
        z=.684+i*.028
        w=.048+i*.002
        def shape(t,v,k):
            v.z+=.009*cos(t)-.006*s*sin(t)
            if i==3:
                v.z+=.011*max(0,-s*sin(t))**3
            return upper_arm(t,v,k)
        rows=shell(upper,PLATE,[(z,w,.057),(z+.009,w+.002,.058),
                (z+.032,w-.006,.052),(z+.045,w-.016,.038)],shape,n=20)
        edge(upper,rows[0],.0019,IRON)
        for k in [5,8] if s==1 else [15,12]:
            stud(upper,rows[1][k],.0026)
    def shoulder_cap(t,v,i):
        v.z+=.008*cos(t)-.018*s*sin(t)*(1-i/5)
        v.x-=s*.009*i
        return v
    x=shoulder.x+s*.012
    cap=shell(upper,PLATE,[(.772,.056,.075,x,0),(.779,.058,.078,x,0),
            (.806,.055,.069,x,-.002),(.821,.041,.057,x,-.005),
            (.829,.03,.039,x,0),(.832,.011,.018,x,0)],shoulder_cap,n=28)
    edge(upper,cap[0],.002)
    for k in ([2,5,8,11,13] if s==1 else [15,17,20,23,26]):
        stud(upper,cap[1][k],.0028)
    # Couter with curved outer wing. Vambrace tapers toward the hand.
    fore.ball(MAIL,elbow,(.036,.039,.039))
    fore.ball(PLATE,elbow+V((s*.008,-.015,-.003)),(.041,.042,.043),n=16,m=8)
    fore.ball(PLATE,elbow+V((s*.038,.007,.007)),(.012,.049,.038),(16,0,0),n=12,m=7)
    stud(fore,elbow+V((s*.05,.005,.003)),.0037)
    def sleeve(mat,profile):
        axis=(wrist-elbow).normalized()
        side=V((1,0,0))
        up=side.cross(axis).normalized()
        rings=[]
        for t,r in profile:
            center=elbow.lerp(wrist,t)
            rings.append([center+r*(side*cos(a)+up*sin(a)*1.08) for a in
                          [angle(k,20) for k in range(20)]])
        fore.rings(rings,mat)
        return rings
    sleeve(IRON,[(.08,.032),(.84,.023),(1.11,.021)])
    sleeve(PLATE,[(.19,.036),(.33,.039),(.57,.034),(.79,.027),(.99,.023)])
    sleeve(HIDE,[(.34,.04),(.41,.039)])
    sleeve(SILVER,[(.70,.031),(.85,.033),(.98,.027),(1.12,.024)])
    gauntlet(hand,s)
    return cap


def gauntlet(hand,s):
    # A leather palm, knuckle plate, individual curled finger lames and thumb.
    x,y,z=s*.162,.181,.584
    hand.ball(HIDE,(x+s*.006,y-.006,z),(.023,.027,.031),n=14,m=8)
    hand.ball(PLATE,(x+s*.021,y-.011,z),(.012,.029,.033),n=14,m=8)
    for i in range(4):
        dz=.021-i*.014
        dy=dz*(.33 if s==1 else 0.)
        for k in range(3):
            a=(k+.18)*pi*.31
            hand.ball(PLATE if k<2 else IRON,(x+s*.019*cos(a),y+dy+.019*sin(a),z+dz),
                      (.009,.011,.0075),(0,0,s*k*49),n=7,m=5)
    hand.ball(HIDE,(x-s*.016,y-.005,z+.009),(.011,.018,.023),(14,0,0),n=10,m=6)
    hand.ball(PLATE,(x-s*.018,y+.008,z+.016),(.008,.014,.012),n=9,m=6)


def infantry(kit=None,archer=False):
    from soldier_helm import helmet
    from soldier_arms import sword, shield
    armor_material()
    root=SoldierPart("Root")
    root.obj.location.z=-.004
    j={}
    def joint(key,name,pivot,parent=None):
        j[key]=SoldierPart(name,pivot,root if parent is None else j[parent])
        return j[key]
    hips=joint("hips","Pelvis",(0,0,.52))
    chest=joint("chest","Cuirass",(0,0,.606),"hips")
    if kit:
        make_belt=getattr(kit,"archer_belt",kit.belt) if archer else kit.belt
        make_belt(hips)
        kit.cuirass(chest)
        kit.head(joint,"bishop" if archer else "pawn")
        sword,shield=kit.pawn_weapon,kit.shield
    else:
        belt_and_skirts(hips)
        cuirass(chest)
        head=joint("head","Sallet",(0,.013,.843),"chest")
        helmet(head)
        for v in head.verts:
            v.x*=1.07
            v.y=.018+(v.y-.013)*1.045
            v.z-=.019
    if not archer:
        (kit.mantle if kit else drape)(joint("cape","Mantle",(0,-.066,.805),"chest"))
    make_arm=getattr(kit,"pawn_arm",kit.arm) if kit else arm
    for s,label in [(-1,"Left"),(1,"Right")]:
        thigh=joint(("thigh",s),label+"Cuisses",(s*.055,0,.52),"hips")
        shin=joint(("shin",s),label+"Greave",(s*.066,.032-.045*s,.29),("thigh",s))
        boot=joint(("foot",s),label+"Sabaton",(s*.078,-.07*s,.047),("shin",s))
        (kit.leg if kit else leg)(thigh,shin,boot,s)
        upper=joint(("upper",s),label+"Pauldron",(s*.117,0,.795),"chest")
        fore=joint(("fore",s),label+"Vambrace",(s*.155,.012,.617),("upper",s))
        hand=joint(("hand",s),label+"Gauntlet",(s*.162,.15,.582),("fore",s))
        make_arm(upper,fore,hand,s)
        if archer:
            continue
        if s==1:
            sword(hand)
        elif shield:
            shield(hand)
    if archer:
        import longbow
        longbow.build(joint,kit)
    for part in j.values():
        part.finish()
    if kit:
        kit.dress(j)
    return j


def build(kit=None):
    from soldier_motion import animate
    j=infantry(kit)
    animate(j,kit.weapon_pose if kit else None,getattr(kit,"bind_pawn",None))


