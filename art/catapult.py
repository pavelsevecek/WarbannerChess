"""Wheeled torsion catapult with a lacquered spoon and eight-pointed sunbursts."""
from math import cos, sin, pi, radians, degrees, atan2

from forge import (V, TAU, PLATE, SILVER, IRON, WOOD, HORSE, SKIN, JADE,
                   GOLD, TRIM, HIDE, CLOTH, PLUME, FELT)
from rook import SiegePart, bolt, SIDES
import rook_carriage
from soldier import tube
from soldier_surfaces import armor_material
import catapult_motion as motion


def sunburst(p, center, normal, radius):
    """A folded, eight-pointed inlay over a slightly domed boss."""
    c, n = V(center), V(normal)
    u = V((0,0,1))
    v = n.cross(u)
    for mat, height, size in [(GOLD,0,1), (TRIM,.038,.69)]:
        points = []
        for i in range(16):
            a = i*TAU/16
            length = radius * size * (.60 if i%2 else 1)
            points.append(c + length*(u*cos(a)+v*sin(a)))
        p.rings([[pt+n*(radius*h) for pt in points]
                 for h in (height-.023,height+.045)],mat,False)
    p.rod(GOLD,c,c+n*radius*.13,radius*.34,radius*.31,n=12)
    p.rod(PLATE,c+n*radius*.13,c+n*radius*.24,radius*.255,radius*.18,n=8,smooth=False)


def cheek(joint,s):
    """A rake brace, vertical stop post and two strapped mortises per side."""
    x = s*.207
    p = joint(('cheek',s),'Cheek_'+str(s),(x,.305,.232),'chassis')
    p.box(SKIN,(x,0,.272),(.076,.688,.08),.004)
    p.box(WOOD,(x,.302,.499),(.077,.072,.525),.005)
    p.box(CLOTH,(x,.339,.501),(.059,.006,.373),.001)
    for d in SIDES:
        p.box(GOLD,(x+.026*d,.343,.502),(.005,.003,.372))
        for z in (.346,.598,.715):
            bolt(p,(x+d*.017,.344,z),(0,1,0),.005,TRIM)
        for y in (-.298,.302):
            bolt(p,(x+.042*s,y+d*.018,.27),(s,0,0),.009,GOLD)
    for y in (-.298,.302):
        p.box(IRON,(x,y,.27),(.083,.068,.074),.002)
    # A strip of painted wood, framed in thin gold piping along the brace.
    a, b = V((x,-.301,.301)), V((x,.285,.683))
    direction = (b-a).normalized()
    angle = degrees(atan2(-direction.y,direction.z))
    length = (b-a).length
    center = (a+b)*.5
    normal = V((s,0,0))
    up = V((0,-direction.z,direction.y))
    def slab(mat,pt,dimensions):
        p.box(mat,pt,dimensions,.0015,(angle,0,0))
    slab(HORSE,center,(.064,.079,length))
    slab(CLOTH,center+up*.04,(.036,.005,length-.088))
    for d in SIDES:
        slab(GOLD,center+up*.04+normal*.019*d,(.005,.006,length-.088))
    for d in (-1,0,1):
        bolt(p,center+up*.042+direction*d*.19,up,.007,GOLD)
    for face in SIDES:
        c = center + normal*.033*face
        slab(CLOTH,c,(.005,.063,length-.047))
        for d in SIDES:
            slab(GOLD,c+up*.03*d,(.006,.0055,length-.038))
        for i in range(-2,3):
            pt = c+direction*i*.084
            bolt(p,pt+normal*.002*face,normal*face,.007,GOLD)
        for d in SIDES:
            pt = c+direction*.289*d
            slab(IRON,pt,(.008,.084,.067))
            for k in SIDES:
                slab(TRIM,pt+direction*k*.031,(.010,.088,.007))
            bolt(p,pt+normal*.004*face,normal*face,.013,GOLD)
    # An iron shoe backs up the stop. A small chased cap protects the post.
    p.box(IRON,(x,.302,.694),(.085,.080,.087),.003)
    p.box(PLATE,(x,.302,.754),(.09,.086,.042),.004)
    for z in (.653,.734,.77):
        p.box(GOLD,(x,.302,z),(.093,.09,.01),.002)
    p.loft(TRIM,[(z,r,r,x,.302) for z,r in
                 [(.772,.041),(.787,.039),(.797,.030),(.814,.012),(.822,.006)]],
           n=32,flutes=8,depth=.075)
    p.ball(GOLD,(x,.302,.824),(.009,.009,.012),n=10,m=5)
    for i in range(5):
        z = .595+i*.010
        points = [(x+u*.044,.302+v*.040,z+.0008*u) for u,v in [
            (-1,-.76),(-.73,-1),(.73,-1),(1,-.76),(1,.76),(.73,1),(-.73,1),(-1,.76)]]
        tube(p,JADE,points,.0051,n=6,closed=True)
    sunburst(p,(x+s*.045,.302,.694),(s,0,0),.041)
    # The two cheeks hold the transverse skein clear of the deck.
    y,z = motion.AXLE.y,motion.AXLE.z
    p.box(WOOD,(x,y,.359),(.072,.166,.106),.004)
    p.box(IRON,(x,y,.412),(.084,.174,.018),.003)
    for d in SIDES:
        p.box(IRON,(x,y+d*.074,.346),(.082,.022,.147),.002)
        bolt(p,(x+s*.042,y+d*.074,.306),(s,0,0),.007,TRIM)
    for mat,l,r,w,w2 in [(IRON,.241,.254,.077,.082),(GOLD,.254,.264,.081,.078),
                         (CLOTH,.264,.269,.071,.071)]:
        p.rod(mat,(s*l,y,z),(s*r,y,z),w,w2,n=24)
    sunburst(p,(s*.269,y,z),(s,0,0),.068)


def stop(joint):
    """A leather-wrapped buffer takes the shock at the end of the stroke."""
    p = joint('stop','Padded_crossbeam',(0,.302,.694),'chassis')
    p.box(SKIN,(0,.302,.694),(.478,.058,.059),.004)
    for s in SIDES:
        for x in (.088,.154):
            p.box(IRON,(s*x,.302,.694),(.025,.071,.071),.003)
            bolt(p,(s*x,.338,.694),(0,1,0),.007,GOLD)
        p.rod(TRIM,(s*.108,.302,.694),(s*.137,.302,.694),.044,n=14)
    p.rod(HIDE,(-.077,.302,.694),(.077,.302,.694),.047,n=18)
    for i in range(-4,5):
        x = i*.016
        p.rod(HIDE,(x-.008,.302,.694),(x+.008,.302,.694),.05,.049,n=16)


def apron(joint):
    """Double-sided woven valance. The inlaid geometry follows its folds."""
    p = joint('apron','Silk_apron',(0,.353,.669),'stop')
    p.rod(TRIM,(-.194,.353,.669),(.194,.353,.669),.009,n=10)
    for i in range(-3,4):
        x = i*.045
        p.rod(HIDE,(x-.012,.353,.669),(x+.012,.353,.669),.012,n=10)
        bolt(p,(x,.365,.669),(0,1,0),.004,GOLD)
    def position(u,v):
        folds = .007*sin(7*pi*u+v)+.004*cos(11*pi*u-v)
        return V(((u-.5)*.31,.354+folds+.018*v*v,.669-v*(.335-.149*abs(u-.5))))
    for side in SIDES:
        n = 32
        start = len(p.verts)
        for j in range(n+1):
            for i in range(n+1):
                u,v = i/n,j/n
                p.verts.append(position(u,v)+V((0,side*.00065,0)))
                if i and j:
                    a = start+(j-1)*(n+1)+i-1
                    edge = min(i,n+1-i,n+1-j,j)
                    field = PLUME if edge<=3 else CLOTH
                    mat = GOLD if edge in (2,4) else field
                    p.face([a,a+1,a+n+2,a+n+1][::side],mat,True,
                           lambda pt: (.5+pt.x*2.8,.04+(pt.z-.33)*2.65))
    # Radiating embroidery and a band of small lozenges at the hem.
    for side in SIDES:
        def stitch(u,v):
            return position(u,v)+V((0,.002*side,0))
        center = stitch(.5,.47)
        for r,mat in [(.29,GOLD),(.20,FELT)]:
            points = []
            for i in range(16):
                a = TAU*i/16
                distance = r*(.60 if i%2 else 1)
                points.append(V((.5+distance*cos(a),.47+distance*sin(a))))
            # Subdivide along the fold so the threads stay on the fabric.
            hem = [stitch(*points[i-1].lerp(pt,j/5))
                   for i,pt in enumerate(points) for j in range(5)]
            tube(p,mat,hem,.0045,closed=True)
        p.ball(GOLD,center,(.018,.011,.017),n=10,m=5)
        for i in range(-3,4):
            u = .5+.097*i
            tube(p,GOLD,[stitch(u+.023*cos(a*pi/2),.812+.027*sin(a*pi/2))
                         for a in range(4)],.002,n=5,closed=True)
    for i in range(-2,3):
        pt = position(.5+.22*i,1)
        p.ball(TRIM,pt,(.006,.006,.008),n=8,m=4)
        p.rod(GOLD,pt-V((0,0,.006)),pt-V((0,0,.033)),.003,.009,n=9)


def skein(p):
    """Twisted bundles of cord around the transverse pin and throwing arm."""
    c = motion.AXLE
    p.rod(IRON,c-V((.25,0,0)),c+V((.25,0,0)),.049,n=20)
    for s in SIDES:
        for i in range(16):
            strand = []
            for j in range(10):
                t = j/9
                a = TAU*i/16+t*.91
                r = .055+.005*sin(pi*t)
                strand.append(c+V((s*(.046+.127*t),r*cos(a),r*sin(a))))
            tube(p,JADE,strand,.0113,n=7)
        for x in (.062,.149):
            p.rod(HIDE,c+V((s*x,0,0)),c+V((s*(x+.012),0,0)),.07,n=18)


def spoon(joint):
    """The bowl's inner radius clears a single carved shot."""
    p = joint('arm','Throwing_arm',motion.AXLE,'chassis')
    skein(p)
    c = motion.AXLE
    p.box(WOOD,c+V((0,0,.25)),(.098,.078,.664),.009)
    for i,z in enumerate([-.053,.064,.116,.464,.51,.58]):
        p.box(IRON,c+V((0,0,z)),(.109,.088,.024),.003)
        for d in SIDES:
            bolt(p,c+V((d*.055,0,z)),(d,0,0),.007,GOLD)
        if i in (2,3):
            p.box(GOLD,c+V((0,0,z)),(.110,.089,.008),.001)
    for d in SIDES:
        p.box(CLOTH,c+V((d*.05,0,.289)),(.004,.057,.321),.001)
        for s in SIDES:
            p.box(GOLD,c+V((d*.052,s*.028,.289)),(.003,.005,.321))
    b = motion.SHOT
    def radial(a):
        return V((cos(a),0,-sin(a)))
    def band(mat,section):
        rows = [[b+V((0,y,0))+radial(TAU*i/48)*r for i in range(48)] for y,r in section]
        p.rings(rows,mat,True,False)
    # Curved outside, turned-over lip and recessed inside of the scoop.
    band(CLOTH,[(-.147,.001),(-.143,.047),(-.123,.094),(-.092,.126),
                (-.058,.145),(-.027,.151),(-.012,.152)])
    band(IRON,[(-.012,.152),(.003,.151),(.003,.132),(-.036,.128),(-.078,.108),
               (-.106,.080),(-.123,.041),(-.128,.001)])
    for y in (-.028,-.009):
        band(GOLD,[(y-.007,.149),(y-.005,.157),(y+.005,.157),(y+.007,.149)])
    band(TRIM,[(-.147,.044),(-.14,.068),(-.128,.086),(-.124,.085)])
    for i in range(12):
        a = TAU*i/12
        r = radial(a)
        tube(p,TRIM,[b+V((0,y,0))+r*w for y,w in
                     [(-.138,.067),(-.124,.095),(-.093,.126),(-.059,.145),(-.031,.151)]],.0045)
        bolt(p,b+V((0,-.018,0))+r*.152,r,.005,SILVER)
    p.rod(IRON,b-V((0,.138,0)),b-V((0,.15,0)),.06,.056,n=24)
    sunburst(p,b-V((0,.15,0)),(0,-1,0),.053)
    p.verts = [motion.rotate(pt,motion.REST) for pt in p.verts]
    at = motion.rotate(motion.SHOT,motion.REST)
    shot = joint('shot','Shot',at,'chassis')
    # Unwrap the shot across one continuous patch of hammered iron.
    n,m = 28,16
    shot.ball(IRON,at,(.119,.119,.119),n=n,m=m)
    shot.uvs.clear()
    for face in shot.faces:
        seam = any(i%n==0 for i in face) and any(i%n==n-1 for i in face)
        for i in face:
            u = 1 if seam and i%n==0 else (i%n)/n
            v = (i//n)/m
            shot.uvs.append(((IRON%4+.04+.92*u)/4,(IRON//4+.07+.86*v)/4))


def windlass(joint):
    p = joint('drum','Winding_drum',(0,-.266,.374),'chassis')
    for s in SIDES:
        x = s*.151
        post = joint(('bearing',s),'Windlass_bearing_'+str(s),(x,-.266,.232),'chassis')
        post.box(WOOD,(x,-.266,.324),(.041,.071,.184),.003)
        post.box(IRON,(x,-.266,.386),(.049,.076,.067),.003)
        p.rod(IRON,(x,-.266,.374),(s*.231,-.266,.374),.019,n=14)
        p.rod(TRIM,(s*.201,-.266,.374),(s*.223,-.266,.374),.027,n=14)
        for i in range(2):
            a = i*pi/2+.3
            c = V((s*.211,-.266,.374))
            delta = V((0,.082*cos(a),.082*sin(a)))
            p.rod(HORSE,c-delta,c+delta,.008,n=8)
            for end in SIDES:
                p.ball(TRIM,c+delta*end,(.01,.01,.01),n=8,m=4)
    p.rod(SKIN,(-.176,-.266,.374),(.176,-.266,.374),.033,n=16)
    for i in range(-9,10):
        x = i*.01
        p.rod(JADE,(x-.005,-.266,.374),(x+.005,-.266,.374),.044,.042,n=18)
    for s in SIDES:
        p.rod(IRON,(s*.094,-.266,.374),(s*.115,-.266,.374),.054,n=16)
        p.rod(TRIM,(s*.099,-.266,.374),(s*.11,-.266,.374),.055,n=16)


def build():
    armor_material('siege','Mangonel • riven oak, silk and brass')
    root = SiegePart('Root')
    joints = {}
    def joint(key,name,pivot,parent):
        part = SiegePart(name,pivot,root if parent is None else joints[parent])
        joints[key] = part
        return part
    rook_carriage.build(joint)
    for side in SIDES:
        cheek(joint,side)
    stop(joint)
    apron(joint)
    windlass(joint)
    spoon(joint)
    root.finish()
    for part in joints.values():
        part.finish()
        if part.mesh and part.mesh.validate():
            raise ValueError('Invalid geometry on '+part.obj.name)
    motion.animate(joints)
