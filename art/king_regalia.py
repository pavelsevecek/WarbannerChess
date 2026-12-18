"""The king's bare hands, seal and orb-topped sceptre. All dimensions are local."""
from math import sin, cos, tau

from forge import V, GOLD, TRIM, GEM, HIDE, FELT, STONE, JADE
from soldier import tube, stud


def _bezel(p,c,n,r):
    for mat,h1,h2,r1,r2 in [(TRIM,-.31,.13,1,.96),(GOLD,.12,.23,.96,.83),
                            (GEM,.21,.38,.78,.75),(GEM,.38,.60,.75,.49)]:
        p.rod(mat,c+r*h1*n,c+r*h2*n,r*r1,r*r2,10,False)


def _turn(p,mat,*profile,n=16,smooth=True):
    p.loft(mat,[(p.pivot.z+z,r,r,p.pivot.x,p.pivot.y) for z,r in profile],
           n=n,smooth=smooth)


def _collar(p,z,r,h):
    _turn(p,TRIM,(z-h,r*.76),(z-.56*h,r),(z+.56*h,r),(z+h,r*.76))
    _turn(p,GOLD,(z-.25*h,r+.00063),(z+.25*h,r+.00063))


def _orb(p):
    # A table-cut stone in an open six-leaf crown. Stagger the girdle
    # facets to catch the light independently of the surrounding arches.
    rows=[]
    for z,r,offset in [(.308,.013,0),(.319,.025,.5),(.334,.032,0),
                       (.342,.032,0),(.354,.028,.5),(.366,.016,0),(.369,.009,0)]:
        ring=[]
        for i in range(14):
            a=tau*(i+offset)/14
            ring.append(p.pivot+V((r*cos(a),r*sin(a),z)))
        rows.append(ring)
    p.rings(rows,GEM,False)
    _turn(p,TRIM,(.262,.0095),(.273,.012),(.281,.019),(.293,.0245),
          (.302,.028),(.312,.026),(.316,.021))
    _collar(p,.279,.019,.005)
    _collar(p,.304,.029,.006)
    _turn(p,GOLD,(.309,.026),(.312,.029),(.316,.029),(.318,.026))
    _turn(p,TRIM,(.364,.013),(.369,.014),(.375,.007))
    _collar(p,.372,.010,.003)
    for k in range(6):
        a=tau*k/6
        outward=V((cos(a),sin(a),0))
        def at(r,z,t=0):
            b=a+t*tau/6
            return p.pivot+V((r*cos(b),r*sin(b),z))
        # Paired filigree scrolls form a pierced arcade around the stone.
        tube(p,TRIM,[at(.026,.309),at(.034,.320),at(.039,.338),
                     at(.036,.352),at(.029,.361),at(.013,.370)],.00225,7)
        for side in (-1,1):
            tube(p,GOLD,[at(.026,.316,.5*side),at(.032,.324,.36*side),
                         at(.037,.329,.12*side),at(.040,.337),
                         at(.040,.343,.10*side),at(.038,.344,.19*side),
                         at(.038,.340,.20*side)],.0014,6)
        _bezel(p,at(.040,.335),outward,.006)
        stud(p,at(.037,.351),.0041,FELT)
        # Ribbed lotus cup below the crown, with alternating rubies and pearls.
        tube(p,GOLD,[at(.014,.278),at(.023,.287),at(.028,.301)],.00165)
        _bezel(p,at(.024,.292),outward,.0046)
        stud(p,at(.026,.294,.5),.0032,FELT)
    # A cross pattée, flared and bevelled on all four arms.
    c=p.pivot+V((0,0,.386))
    front=V((0,1,0))
    for i in range(4):
        a=tau*i/4
        radial=V((cos(a),0,sin(a)))
        tangent=radial.cross(front)
        rings=[]
        for h,w,d in [(0,.003,.0024),(.006,.002,.002),
                      (.0108,.0039,.0025),(.012,.0034,.00185)]:
            rings.append([c+h*radial+w*u*tangent+d*v*front for v,u in
                          [(1,-.7),(1,.7),(.62,1),(-.62,1),(-1,.7),
                           (-1,-.7),(-.62,-1),(.62,-1)]])
        p.rings(rings,GOLD,False)
    for s in (-1,1):
        stud(p,c+front*.002*s,.0025,FELT)


def scepter(p):
    """Ceremonial wand, held by the right hand at p.pivot."""
    _turn(p,TRIM,(-.105,.008),(-.073,.0086),(.063,.009),
          (.113,.0077),(.243,.0079),(.272,.011))
    _turn(p,HIDE,(-.046,.010),(.046,.010))
    _turn(p,GOLD,(-.116,.003),(-.114,.009),(-.107,.013),
          (-.100,.013),(-.092,.009),(-.085,.008))
    for z,r in [(-.089,.011),(-.044,.012),(.044,.012),(.064,.0104),
                (.158,.010),(.243,.011),(.261,.012)]:
        _collar(p,z,r,.0046)
    for i in range(6):
        n=V((cos(tau*i/6),sin(tau*i/6),0))
        _bezel(p,p.pivot+V((0,0,-.104))+n*.012,n,.0044)
    for i in range(2):
        helix=[]
        for k in range(65):
            t=k/64
            a=tau*(i*.5+t*3.25)
            helix.append(p.pivot+V((.0085*cos(a),.0085*sin(a),.06+t*.183)))
        tube(p,GOLD,helix,.00135,6)
    _orb(p)


def _palm(p,s):
    # Cross sections start inside the cuff. As the metacarpals flex, the
    # hollow of the palm shifts laterally to cradle the cylindrical grip.
    wrist=[(-.009,0,0,.019,.022),(.001,0,0,.0175,.021),
           (.008,.0008,.0005,.0168,.0218)]
    if s>0:
        palm=[(.016,.003,.001,.016,.023),(.023,.006,.001,.015,.0245),
              (.028,.0105,.001,.013,.025),(.032,.014,.001,.010,.025),
              (.037,.0175,.001,.0085,.025),(.042,.0185,.002,.0084,.024),
              (.047,.018,.003,.0074,.023),(.051,.017,.004,.005,.019)]
    else:
        palm=[(.016,.001,.001,.0157,.023),(.026,.001,.002,.014,.0245),
              (.038,.001,.002,.012,.025),(.045,.002,.002,.011,.025),
              (.051,.002,.003,.009,.024),(.056,.001,.004,.006,.021)]
    rows=[]
    for y,x,z,rx,rz in wrist+palm:
        row=[]
        for k in range(32):
            a=tau*k/32
            # A flattened back with low tendon ridges and a rounder palm.
            u=cos(a)
            v=-sin(a)
            rise=min(1,max(0,(y-.007)*39))
            spread=v*(1+.12*rise*(1-v*v))
            depth=u*(1+.32*rise*(1-u*u))
            ridge=.00046*rise*max(0,u)*cos(tau*(spread*2-.5))
            end=y+rise**2*(.0014*spread-.0031*spread*spread)
            row.append(p.pivot+V((s*(x+rx*depth+ridge),end,z+rz*spread)))
        rows.append(row[::s])
    p.rings(rows,STONE)


def _signet(p,root,axis,normal):
    """Gold seal ring, with a small engraved quatrefoil in an oval bezel."""
    side=axis.cross(normal)
    rows=[]
    for h,r in [(-.003,.0056),(-.002,.0065),(.002,.0065),(.003,.0056)]:
        rows.append([root+axis*h+r*(normal*cos(tau*k/16)+side*sin(tau*k/16))
                     for k in range(16)])
    p.rings(rows,GOLD)
    c=root+.0066*normal
    for mat,d,r in [(TRIM,.0,.0063),(GOLD,.001,.0057),(GEM,.00155,.0046)]:
        p.rod(mat,c+normal*(d-.0014),c+normal*d,r,r*.91,10,False)
    c+=normal*.0018
    for direction in (axis,-axis,side,-side):
        p.rod(GOLD,c,c+direction*.003,.00049,.00092,6)


def _digit(p,s,path,r,thumb=False,ring=False):
    # Transport a flattened section around the joints. The pads stand
    # slightly proud on the palmar side, leaving a shelf for the nail.
    pts=[p.pivot+.001*V((s*x,y,z)) for x,y,z,scale in path]
    base=V((0,0,-s if thumb else s))
    frames=[]
    rows=[]
    for i,(pt,entry) in enumerate(zip(pts,path)):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        lateral=(base-tangent*tangent.dot(base)).normalized()
        dorsal=tangent.cross(lateral)
        radius=r*entry[3]
        row=[]
        for k in range(12):
            a=tau*k/12
            u,v=cos(a),sin(a)
            depth=v*(.89+.19*u*u) if v>0 else v*1.03
            row.append(pt+radius*(lateral*u+dorsal*depth))
        frames.append((tangent,lateral,dorsal,radius))
        rows.append(row)
    p.rings(rows,STONE)
    # The nail follows the last phalanx, with a rounded cuticle and tip.
    nails=[]
    for i,w in [(-5,.43),(-4,.69),(-3,.68),(-2,.45)]:
        _,lat,out,rad=frames[i]
        nails.append([pts[i]+lat*(r*w*u)+out*(rad*.902+r*d)
                      for u,d in [(-.93,-.24),(-1,-.126),(-.58,.006),
                                  (0,.032),(.58,.006),(1,-.126),(.93,-.24)]][::-1])
    p.rings(nails,JADE)
    if ring:
        t,_,n,_=frames[2]
        _signet(p,pts[2],t,n)


def hand(p,s):
    """Local +Y continues from the wrist. Right palm wraps the sceptre at y=.041."""
    _palm(p,s)
    # Coordinates in thousandths of a square. Each row ends in a scale
    # factor controlling the swelling of the joints and taper of the tip.
    for k,(z,r) in enumerate([(20,.00595),(7.8,.00605),(-4.0,.00565),(-14.9,.005)]):
        if s>0:
            # The little finger sits back on the grip. The other fingertips
            # tuck under the thumb, each on its own arc.
            t=(.5,0,1,3.1)[k]
            path=[(16,37,z,1.10),(18,44,z,1.13),(17,49,z,1.06),
                  (13,54,z,1),(9,57,z-.35,1.045),(5,58,z-.45,.975),
                  (-2,58,z-.55,.90),(-8,56.6,z-.7,.94),(-12,53.6,z-.75,.895),
                  (-14.9,49.6+t*.46,z-.7,.81),(-15.7,46.4+t*.63,z-.58,.80),
                  (-15.9,43.9+t*.8,z-.4,.70),(-15.75,42.1+t,z-.2,.51),
                  (-15.5,40.7+t,z,.16)]
        else:
            scale=(.95,1,.94,.79)[k]
            spread=(.071,.007,-.034,-.115)[k]
            def point(x,y,f):
                return (x-.056*k*y,49+y*scale,z+spread*y,f)
            path=[point(2,-6,1.09),point(2.6,2,1.12),point(1.7,9,.99),
                  point(.9,15,.91),point(-.5,20,.96),point(-1.9,23,1.01),
                  point(-3.5,26,.95),point(-6.8,31,.86),point(-9.2,34,.89),
                  point(-11.4,36,.83),point(-14.5,38,.79),point(-17.7,39.5,.74),
                  point(-20.1,40.3,.52),point(-21.5,40.6,.16)]
        _digit(p,s,path,r,ring=(s<0 and k==2))
    if s>0:
        thumb=[(1,8,8,1.47),(-4,14,12,1.57),(-10,20,16,1.32),
               (-14,24,19,1.12),(-17,30,21,1.09),(-19,35,21,1.00),
               (-20.6,39,19,.99),(-21,42,17,.95),(-21.2,45,14,.90),
               (-21,48,11,.87),(-20,50,9,.67),(-19,51,8,.24)]
    else:
        thumb=[(1,8,9,1.5),(-4,15,13,1.51),(-9,23,17,1.30),
               (-13,29,21,1.12),(-15,34,25,1.11),(-16,42,28,.99),
               (-17,48,30,1.01),(-18,51,31,.97),(-19,55,31,.90),
               (-20,59,31,.84),(-21,62,30,.63),(-21,63,30,.21)]
    _digit(p,s,thumb,.0071,thumb=True)
