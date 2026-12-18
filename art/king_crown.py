"""The king's silver locks, velvet cap and arched state crown.
The jeweller's dimensions below are thousandths of a board square.
"""
from math import pi, cos, sin, hypot
from forge import V, TAU, WOOD, HORSE, FELT, TRIM, GOLD, GEM, PLUME, CLOTH, SILVER
from queen_hair import _lock, _spline, _stone
from soldier import stud, tube

Z=V((0,0,1))
CENTER=V((0,3,0))


def _axes(a):
    return V((cos(a),-sin(a),0)), V((sin(a),cos(a),0))


def _rim(a,r,h):
    return .001*V(((56+r)*sin(a),3+(59+r)*cos(a),961+2*cos(a)+h))


def _circlet(p):
    def band(r,h):
        return [_rim(-k*TAU/64,r,h) for k in range(64)]
    # The velvet lining under the lowest rolled edge meets the hair.
    p.rings([band(r,h) for r,h in [(-7,6),(-6,-1.7),(-3,-2.4),(0,-2),(1,3)]],
            CLOTH,True,False)
    p.rings([band(r,h) for r,h in [(-5,0),(.5,0),(3.1,1.4),(3.5,3),
             (2.8,5),(2.9,16.6),(4.1,18),(4.8,21),(3.4,23),
             (-5,23),(-5,0)]],TRIM,False,False)
    for h,r,w in [(2,3,1.84),(5.7,3,1.),(16.5,3,1.),(20,4.6,1.94),(22,3.5,.87)]:
        tube(p,GOLD,band(r,h),.001*w,7,True)
    for i in range(8):
        a=i*pi/4
        # Alternate the wide octagonal cabochons with sprays of filigree.
        _stone(p,a,_rim(a,5.,11.8),8.8 if i%2==0 else 6.6,7.5)
        for s in (-1,1):
            tube(p,GOLD,[_rim(a+s*x,3.75,h) for x,h in
                         [(.33,6),(.28,5.6),(.2,8.6),(.19,13.4),
                          (.247,16.2),(.302,14),(.28,11),(.25,10.8)]],.00106,6)
            stud(p,_rim(a+.252*s,4.6,10.7),.00165,FELT)
        stud(p,_rim(a+pi/8,4.9,11),.00428,FELT)


def _velvet(p):
    # Eight raised gores, drawn together under the feet of the orb.
    rows=[]
    for z,w,d in [(974,52,55),(987,58,61),(994,59,61),(1005,57,59),
                  (1015,51,53),(1022,43,45),(1026,33,35),(1029,20,21),
                  (1029.8,8,8)]:
        row=[]
        for i in range(64):
            a=-TAU*i/64
            r=1-.038*cos(8*a)-.014*cos(16*a)
            row.append(.001*V((w*r*sin(a),3+d*r*cos(a),z)))
        rows.append(row)
    p.rings(rows,PLUME)
    for i in (8,24,40,56):
        tube(p,TRIM,[row[i] for row in rows[1:]],.00144,6)


def _arch(p,a):
    right,radial=_axes(a)
    # Spring out over the gathered cap, then curve inward to the crossing.
    # r,z,w are the meridian, height and half-width of the arch.
    path=_spline([(59,978,10),(63,992,8),(65,1004,6),
                  (59,1017,6),(45,1028,7),(23,1035,8),(3,1036,10)],3)
    edge=[[],[]]
    rows=[]
    for i,pt in enumerate(path):
        tangent=path[min(i+1,len(path)-1)]-path[max(i-1,0)]
        normal=(radial*tangent.y-Z*tangent.x).normalized()
        center=CENTER+radial*(pt.x+abs(cos(a))*2)+Z*pt.y
        def at(u,v):
            return .001*(center+right*pt.z*u+normal*v)
        rows.append([at(x,d) for x,d in [(1,-2),(1,1),(.84,2.6),
               (-.84,2.6),(-1,1),(-1,-2),(-.74,-3.2),(.74,-3.2)]])
        for side in (-1,1):
            edge[(side+1)//2].append(at(side*.88,2.45))
        if 6<=i<=16 and i%2==0:
            stud(p,at(0,3.6),.00313,FELT)
    p.rings(rows,TRIM)
    for points in edge:
        tube(p,GOLD,points,.00148,6)


def _lily(p,a):
    """A flared central petal and two curled side leaves embossed in relief."""
    right,out=_axes(a)
    base=_rim(a,6,20)
    def at(x,z,relief=0):
        radius=.31*z-.0018*z*z-.006*x*x
        return base+.001*(right*x+out*(radius+relief)+Z*z)
    def leaf(profile):
        rows=[]
        for z,x,w in profile:
            rows.append([at(x+w*u,z,v) for u,v in
                         [(1,-1.7),(1,.2),(.8,1.32),(0,3.1),
                          (-.8,1.32),(-1,.2),(-1,-1.7),(0,-2.6)]])
        p.rings(rows,GOLD,False)
    leaf([(-3,0,11),(1,0,12.4),(7,0,7),(12,0,4.7),(19,0,5.1),
          (28,0,9.3),(34,0,9),(40,0,5.5),(47,0,.45)])
    for s in (-1,1):
        leaf([(7,2*s,2.7),(12,5*s,3.1),(18,10*s,4.1),(21,14*s,5.35),
              (25,15.9*s,5),(30,15*s,3.8),(35,12*s,.36)])
        tube(p,TRIM,[at(x*s,z,3.) for x,z in [(4,10),(10,18),(15,22),(16,26),(14,31)]],
             .00087,5)
        tube(p,GOLD,[at(x*s,z,1.) for x,z in [(5,7),(10,5),(13,6),(15,10),(14,13)]],
             .00161,6)
    tube(p,TRIM,[at(x,11.5,3.3) for x in (-10,-5,0,5,10)],.00265,7)
    stud(p,at(0,11.5,6),.00245,FELT)
    _stone(p,a,at(0,30,2.35),3.7,5.31)
    stud(p,at(0,47),.00168,GOLD)


def _arch_mount(p,a):
    # Each bridge begins in an engraved shield over the raised rim.
    right,out=_axes(a)
    center=_rim(a,5.,19)
    rows=[]
    for z,w in [(0,14),(5,16),(8,15),(13,10),(18,9),(22,4),(24,1)]:
        middle=center+.001*(z*Z+out*(3+z*.26))
        rows.append([middle+.001*(w*x*right+d*out) for x,d in
                     [(1,-3),(1,.2),(.74,1.25),(0,2.5),
                      (-.74,1.25),(-1,.2),(-1,-3)]])
    p.rings(rows,GOLD,False)
    _stone(p,a,center+.001*(Z*11+out*8),5.9,6.8)


def _finial(p):
    # A small gilded monde with raised bands over the crossing of the arches.
    c=V((0,.003,1.051))
    p.loft(TRIM,[(1.033,.015,.015,0,.003),(1.038,.016,.016,0,.003),
                 (1.042,.009,.009,0,.003)],n=18)
    p.ball(GOLD,c,(.013,.013,.013),n=18,m=10)
    p.loft(TRIM,[(1.049,.014,.014,0,.003),(1.053,.014,.014,0,.003)],n=18)
    for a in (0,pi/2):
        right,out=_axes(a)
        tube(p,TRIM,[c+.0131*(out*cos(k*pi/14)+Z*sin(k*pi/14))
                     for k in range(15)],.00142,6)
    # Bevel the patée cross on both faces. The broad flared ends and deep
    # folds beside the center preserve the silhouette even from behind.
    center=V((0,.003,1.092))
    face=V((0,1,0))
    for i in range(4):
        axis=V((sin(i*pi/2),0,cos(i*pi/2)))
        side=face.cross(axis)
        length=(26,27,30,27)[i]
        def at(t,u,d):
            return center+.001*(axis*(t*length)+side*u+face*d)
        rows=[]
        for t,w in [(0,6.5),(.32,6.4),(.56,5.45),(.77,6.6),(.94,9.5),(1.,9.4)]:
            rows.append([at(t,x*w,d) for x,d in
                         [(1,-2.9),(1,2.9),(.70,4.5),(0,5.2),(-.70,4.5),(-1,2.9),
                          (-1,-2.9),(-.70,-4.5),(0,-5.2),(.70,-4.5)]])
        p.rings(rows,GOLD,False)
        for s in (-1,1):
            tube(p,TRIM,[at(.89,x,d*s) for x,d in [(-7,4.1),(0,5.2),(7,4.1)]],.00091,6)
    for a in (0,pi):
        _stone(p,a,center+.0048*_axes(a)[1],6.1,6.1)


def _crown(p):
    _velvet(p)
    _circlet(p)
    for i in range(4):
        a=i*pi/2
        _arch(p,a)
        _arch_mount(p,a)
        _lily(p,a+pi/4)
    _finial(p)


def _hair(p):
    # A high, receding silver hairline. Sweep the forelocks away from the
    # brow, leaving the old king's ears and creases at the temples visible.
    start=len(p.verts)
    for side in (-1,1):
        def strand(path,seed,flat=.72,n=8,mat=WOOD):
            _lock(p,[(side*x,y,z,w) for x,y,z,w in path],seed+side*11,flat,n,3,mat)
        for i in range(4):
            f=i/3
            strand([(2+9*f,49-2*f,961+9*f,2),
                    (17+4*f,49-6*f,965+4*f,7),
                    (32+5*f,39-9*f,966-6*f,7.5),
                    (43+2*f,25-12*f,959-7*f,9),
                    (47,8-11*f,951-6*f,10),
                    (46,-14-9*f,945-9*f,10),
                    (39,-34,937-15*f,10),(30,-39,911,6)],i)
        # The sideburns feather into the silver beard at the cheekbone.
        for i in range(5):
            f=i/4
            strand([(46,5+f*11,952,2.5),(46,12+f*8,941,4.5),
                    (45.6,15+f*7,930,4.4),(44.1,16+f*9,918,3),
                    (42.4,16+f*8,911-5*f,.3)],7+i,.66,6,HORSE if i==1 else WOOD)
        for i in range(5):
            f=i/4
            strand([(35+f*5,34,955+4*f,1.1),(44+f*3,25,947+6*f,3.3),
                    (49+f*3,10,939+7*f,4.5),(51+f*2,-9,937+5*f,5.7),
                    (45+f*3,-25,928+4*f,6),(48,-28,908,6),
                    (51,-25,889,4.3),(48,-29,877,.45)],14+i,.71,7)
        # Split curls in front of the fall, lifted off the nape.
        for i in range(3):
            strand([(45,-12,932-i,3.5),(46+i,-20-i*3,918,6.5),
                    (50+i,-17-i*3,894,7),(47+i,-15-i*4,881,6.7),
                    (51+i,-11-i*5,862,6),(60+i,-12-i*4,850+i,4.8),
                    (65+i,-17-i*4,846-i,.35)],24+i,.77,7)
        for i in range(3):
            strand([(46+i,10,942,1.),(49+i,-12,932-i*3,1.6),
                    (53,-16-i*2,912-i*4,1.7),(54,-10-i*3,895-i*6,1.),
                    (51,-10-i*4,885-i*6,.2)],29+i,.92,5)
    # Broad layers cover the occiput. A second row breaks into narrower
    # waves, with shorter, lifted ends that rest above the pauldron rims.
    for layer,count in enumerate((11,12)):
        for i in range(count):
            u=2*i/(count-1)-1
            a=1.33*u
            phase=2.4*i+layer*1.5
            bottom=813+13*u*u+7*sin(phase)
            path=[]
            for z,w,d,width in [(970,40,44,6),(952,46,50,9),(926,48,53,10),
                      (899,50,57,12),(879,48,55,12.5),(860,51,59,11.5),
                      (843,57,64,10),(bottom+5,63,66,4.2),(bottom,68,67,.36)]:
                f=(970-z)/155
                wave=sin(phase+f*8.7)*f
                x=(w+layer*4.1)*sin(a)+4.5*wave
                y=3-(d+layer*5)*cos(a)+3*wave
                path.append((x,y,z,width*(1+.12*cos(phase+4*f))))
            _lock(p,path,38+i+layer*19,.8 if layer==0 else .66,8,3,
                  HORSE if layer==0 and i%3==0 else WOOD)
    for i in range(12):
        a=(i/11-.5)*2.6+.046
        path=[]
        for k in range(8):
            f=k/7
            curl=sin(2.39*i+f*8.3)
            x=(51+21*f*f)*sin(a)+2.9*curl
            y=2-(61+17*f*f)*cos(a)+4.3*curl
            z=944-f*(118+10*cos(3.72*i))
            path.append((x,y,z,.27+2.3*sin(pi*f)))
        _lock(p,path,68+i,.83,6,3)
    # Compress the hair beneath the lining of the circlet.
    for pt in p.verts[start:]:
        if pt.z>.945:
            radius=hypot(pt.x/.051,(pt.y-.003)/.053)
            if radius>1:
                scale=1-min(1.,(pt.z-.945)/.015)*(1-1/radius)
                pt.x*=scale
                pt.y=.003+(pt.y-.003)*scale


def build(p):
    _hair(p)
    _crown(p)



