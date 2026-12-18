"""Running gear for the tower. Wheels turn about fixed iron-shod axles."""
from math import atan2, cos, sin

from forge import V, TAU, HORSE, IRON, SILVER, SKIN, STONE, TRIM, WOOD
from soldier import tube


def hoop(p, mat, section, start, stop, steps, uv=None, closed=False):
    """Sweep an axial/radial cross section round the nave."""
    rows = []
    for j in range(steps+1):
        a = start + (stop-start)*j/steps
        rows.append([p.pivot + V((x,r*cos(a),r*sin(a))) for x,r in section])
    p.rings(rows, mat, False, not closed, uv)


def rim(p, side, phase):
    c = p.pivot
    # Six bent felloes, two spoke tenons to each. Unwrap along the curvature
    # so even on the inside face the oak fibres follow the arc of the wheel.
    section = [(-.025,.107),(.025,.107),(.028,.110),(.028,.136),
               (-.028,.136),(-.028,.110)]
    for i in range(6):
        a = phase + TAU*i/6
        mid = a+TAU/12
        u = .22+.11*(i%5)
        def grain(pt):
            x,y,z = pt-c
            along = atan2(z*cos(mid)-y*sin(mid), y*cos(mid)+z*sin(mid))
            return (u+3*(x+side*((y*y+z*z)**.5-.121)), .5+.52*along)
        hoop(p, WOOD, section, a+.005, a+TAU/6-.005, 8, grain)
        # Forged fishplate across the joint, with two peened heads.
        x0,x1 = sorted((side*.027,side*.031))
        hoop(p, IRON, [(x0,.109),(x1,.109),(x1,.137),(x0,.137)], a-.134,a+.134,3)
        for da in (-.077,.077):
            pt = c + V((side*.030,.123*cos(a+da),.123*sin(a+da)))
            p.rod(SILVER,pt,pt+V((side*.004,0,0)),.004,.0026,n=6,smooth=False)
    # Shrunk iron tyre with a shallow crown and hammered bevels.
    hoop(p, IRON, [(-.031,.1355),(.031,.1355),(.031,.141),(.027,.144),
                   (-.027,.144),(-.031,.141)], phase, phase+TAU, 48, closed=True)


def spokes(p, side, phase):
    for i in range(12):
        a = phase+TAU*(i+.5)/12
        radial = V((0,cos(a),sin(a)))
        # X crossed with this tangent points out along the spoke.
        tang = V((0,sin(a),-cos(a)))
        # Chamfered, waisted spokes, splayed slightly out towards the rim.
        rows = []
        for r,w,h in [(.039,.016,.009),(.054,.014,.008),(.093,.010,.0065),(.113,.012,.007)]:
            centre = p.pivot + radial*r + V((side*.06*(r-.113),0,0))
            rows.append([centre+V((x*w,0,0))+tang*y*h for x,y in [
                (-.8,-1),(.8,-1),(1,-.63),(1,.63),(.8,1),(-.8,1),(-1,.63),(-1,-.63)]])
        def grain(pt):
            v = pt-p.pivot
            return (.16+.058*i+5*(v.x+v.dot(tang)), .12+v.dot(radial)*6)
        p.rings(rows, HORSE if i in (2,9) else WOOD, False, True, grain)
        peg = p.pivot+radial*.12+V((side*.027,0,0))
        p.rod(SKIN,peg,peg+V((side*.003,0,0)),.004,.0035,n=6)


def hub(p, side, phase):
    c = p.pivot
    def sleeve(mat, profile, n=20):
        rows = []
        for x,r in profile:
            rows.append([c+V((side*x,r*cos(phase+TAU*k/n),side*r*sin(phase+TAU*k/n)))
                         for k in range(n)])
        def grain(pt):
            x,y,z = pt-c
            return (.5+.14*atan2(z,y), .5+7*x)
        base = len(p.verts)
        p.rings(rows, mat, False, mat!=WOOD, grain if mat==WOOD else None)
        if mat==WOOD:
            def end_grain(pt):
                return (.5+11*(pt.y-c.y),.5+11*(pt.z-c.z))
            p.face(list(range(base+n-1,base-1,-1)),STONE,False,end_grain)
            p.face(list(range(len(p.verts)-n,len(p.verts))),STONE,False,end_grain)

    sleeve(WOOD,[(-.042,.033),(-.038,.039),(-.021,.041),(-.016,.044),
                 (.015,.044),(.022,.041),(.037,.038),(.041,.035)])
    sleeve(IRON,[(-.040,.038),(-.038,.041),(-.025,.043),(-.023,.041)])
    sleeve(IRON,[(.017,.043),(.019,.045),(.030,.043),(.032,.040)])
    sleeve(TRIM,[(.035,.038),(.036,.040),(.040,.039),(.042,.035)])
    sleeve(IRON,[(.0415,.030),(.046,.030),(.049,.027)])
    sleeve(SILVER,[(.048,.022),(.051,.021)])
    for j in range(6):
        a = phase+TAU*j/6
        pt = c + V((side*.046,.024*cos(a),.024*sin(a)))
        p.rod(TRIM, pt, pt+V((side*.005,0,0)), .0035,.0023,n=6,smooth=False)


def axle_end(p, s, d):
    y = d*.218
    p.box(IRON,(s*.249,y,.143),(.017,.086,.067),.003)
    p.rod(IRON,(s*.254,y,.144),(s*.382,y,.144),.019,.016,16)
    p.rod(SILVER,(s*.380,y,.144),(s*.384,y,.144),.016,.013,12)
    # A tapered linchpin and its pull ring stay still as the wheel turns.
    p.rod(IRON,(s*.369,y-.005,.110),(s*.369,y+.005,.172),.003,.0055,n=6,smooth=False)
    tube(p,IRON,[(s*.369,y+.006+.010*cos(TAU*i/12),.181+.010*sin(TAU*i/12))
                 for i in range(12)],.0024,5,True)


def platform(p):
    # Two axle beds and two transoms under the longitudinal sills.
    for d in (-1,1):
        p.box(WOOD,(0,d*.218,.143),(.502,.081,.062),.004)
        p.box(SKIN,(0,d*.317,.147),(.509,.066,.054),.003)
    for x in (-.21,0,.21):
        p.box(WOOD,(x,0,.194),(.078,.70,.04),.003)
    for i in range(11):
        y = (i-5)*.70/11
        # The two outermost boards at either end carry the posts. Keep
        # their bearing faces flat and put the nails on the inset planks.
        outer = abs(i-5)>=4
        height = .232 if outer else .2314
        p.box(HORSE if i in (3,7) else WOOD,(0,y,(height+.214)/2),(.514,.062,height-.214),.0015)
        if outer:
            continue
        for x in (-.21,0,.21):
            p.rod(IRON,(x,y,.230),(x,y,.232),.0035,.003,n=6)
    for d in (-1,1):
        for s in (-1,1):
            axle_end(p,s,d)
            p.box(IRON,(s*.25,d*.218,.192),(.005,.04,.044))
            p.rod(SILVER,(s*.252,d*.218,.194),(s*.257,d*.218,.194),.006,.004,n=6)
            # End straps tie the transom into the two outer beams.
            x = s*.21
            p.box(IRON,(x,d*.351,.17),(.043,.006,.104),.0015)
            for z in (.136,.194):
                p.rod(SILVER,(x,d*.353,z),(x,d*.358,z),.006,.004,n=6,smooth=False)
            # Hanging haul rings through staples on both end beams.
            x = s*.125
            p.box(IRON,(x,d*.351,.153),(.026,.006,.036),.002)
            tube(p,IRON,[(x,d*.352,.161),(x,d*.368,.161),
                         (x,d*.368,.143),(x,d*.352,.143)],.004)
            tube(p,IRON,[(x+.022*cos(TAU*j/16),d*.361,.129+.022*sin(TAU*j/16))
                         for j in range(16)],.0038,7,True)


def build(joint):
    platform(joint('chassis','Undercarriage',(0,0,.144),None))
    for s,side in [(-1,'Left'),(1,'Right')]:
        for d,end in [(-1,'Rear'),(1,'Front')]:
            # Keep the baked motion on the bearing so the game can retain the
            # final spoke angle and add the extra travel of the outside wheels.
            pivot = (s*.307,d*.218,.144)
            joint(('wheel',s,d),f'Joint_Axle_{side}_{end}',pivot,'chassis')
            p = joint(('tire',s,d),f'Wheel_{side}_{end}',pivot,('wheel',s,d))
            phase = d*.139+s*.071
            rim(p,s,phase)
            spokes(p,s,phase)
            hub(p,s,phase)
