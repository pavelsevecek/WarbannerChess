"""Court gown and velvet train. Rest coordinates are in the king's root space."""
from math import sin,cos,pi,atan2
from mathutils import Vector as V
from forge import bind_layers,TAU,PLATE as ERMINE,PLUME as VELVET,CLOTH,GOLD,TRIM,VOID,FELT
from soldier import tube,edge,stud,angle
from soldier_motion import rotation,curve

HEM=(.565,.481,.397,.303,.218,.13,.077)
TRAIN=(.805,.725,.625,.505,.375,.246,.129,.038)


def smooth(x):
    u=min(1.,max(0.,x))
    return u*u*(3.-2.*u)


def outer(a,z):
    down=max(0.,(.559-z)/.475)
    front=max(0,cos(a))
    pleat=.008*cos(14*a+.64*down)*(.54+down)+.005*sin(21*a-1.46*down)
    pleat+=.004*cos(7*a+down*2)+.004*cos(32*a)*down
    tucked=smooth((z-.497)/.064)
    r=.119+.061*down**.7+pleat-.023*tucked
    d=.102+.045*down+pleat+.014*front-.024*tucked
    x=sin(a)*r
    y=cos(a)*d-.018*down
    z+=down**2*(.038*front**5+.005*sin(8*a+.55))
    return V((x,y,z))


def gown(p):
    # Godets sewn into the skirt flare out below the girdle.
    heights=[.074,.081,.09,.098,.104,.122,.13,.147,.175,.20,.227,.26,.29,
             .318,.34,.37,.398,.428,.46,.48,.505,.523,.552,.577,.59]
    n=96
    rings=[[outer(angle(i,n),z) for i in range(n)] for z in heights]
    for i,mat in enumerate([VELVET,TRIM,VELVET,GOLD,VELVET,TRIM,VELVET]):
        p.rings(rings[i:i+2],mat,True,False)
    p.rings(rings[7:],CLOTH,True,False)
    lining=[[v*.975+V((0,0,.006)) for v in row] for row in rings[:10]]
    p.rings([row[::-1] for row in lining],VELVET,True,False)
    p.rings([lining[0],rings[0]],VELVET,True,False)
    p.rings([lining[-1],[v.lerp(V((0,0,.211)),.88) for v in lining[-1]]],VOID,True,False)
    for k in (1,3,6,7):
        edge(p,rings[k],.0016,GOLD)
    # The center placket is bound in two fine bands of gold lace.
    for s in (-1,1):
        for a in (.11,.153):
            tube(p,TRIM if a==.11 else GOLD,
                 [outer(a*s,z)+V((0,.002,0)) for z in heights[4:]],.0022)
    for i in range(10):
        mid=outer(0,.173+i*.04)
        mid.y+=.004
        p.ball(TRIM,mid,(.005,.004,.009),n=8,m=5)
        stud(p,mid+V((0,.004,0)),.0026,FELT)
    for i in range(36):
        a=angle(i,36)
        pt=outer(a,.113)
        stud(p,pt,.0031,GOLD)


def train_point(u,t,depth=0):
    set_in=1-smooth(t/.19)
    width=.141+.073*t+.009*sin(pi*t)-.044*set_in
    x=u*width
    fullness=.013+.006*t
    fold=fullness*(.79*cos(4.6*pi*u+.76*t)+.36*cos(7.8*pi*u-1.46*t))
    fold+=.0035*sin(12*pi*u+.87*t)
    y=-.112-.11*t-.025*sin(t*pi)+(.066+.031*t)*u*u+fold-depth
    y+=set_in*(.069-.052*u*u-fold)
    z=.796-.76*t+(.055*u*u+.008*cos(14*u+.73))*t**3
    z-=.044*u*u*(1-t)**6
    return V((x,y,z))


def train(p,emblem):
    # Front and back share the hem. Each raised edge rolls into the lining.
    n=84
    levels=[i/33 for i in range(34)]
    rows=[]
    for t in levels:
        rows.append([train_point(i*2/n-1,t,d) for d,span in
                     [(0,range(n,-1,-1)),(-.009,range(n+1))] for i in span])
    p.rings(rows,VELVET,True)
    for s in (-1,1):
        for u,mat,r in [(1,ERMINE,.010),(.935,TRIM,.0035),(.896,GOLD,.0016)]:
            tube(p,mat,[train_point(s*u,t,.002) for t in levels],r,8)
    for t,r,mat in [(1,.007,ERMINE),(.979,.0025,GOLD),(.956,.0019,TRIM),(.92,.0023,GOLD)]:
        tube(p,mat,[train_point(i*2/n-1,t,.003) for i in range(n+1)],r,7)
    for i in range(23):
        u=(i-11)*.077
        for s in (-1,1):
            tube(p,TRIM,[train_point(u-.035,.939,.004),
                 train_point(u,.939+s*.015,.004),train_point(u+.035,.939,.004)],.0015,5)
        stud(p,train_point(u,.939,.005),.003,FELT)
    emblem(p)


def eagle(p):
    # Goldwork embroidered directly on the velvet, following every fold.
    # The double line of feathers spreads either side of the central breast.
    def pt(x,z,d=.005):
        return train_point(x,.455-z,d)
    def stitch(path,r=.0023,mat=TRIM):
        points=[]
        for (x,z),(xx,zz) in zip(path,path[1:]):
            n=max(2,int(88*abs(xx-x)+40*abs(zz-z)))
            points.extend(pt(x+(xx-x)*i/n,z+(zz-z)*i/n) for i in range(n))
        tube(p,mat,points+[pt(*path[-1])],r,5)
    for s in (-1,1):
        def draw(seq,r=.0024,mat=TRIM):
            stitch([(s*x,y) for x,y in seq],r,mat)
        draw([(.01,-.039),(.106,.002),(.074,.04),(.032,.064)],.005,GOLD)
        draw([(.03,.015),(.18,.041),(.30,.085),(.455,.097),(.624,.133),
              (.57,.085),(.43,.05),(.312,.048),(.16,.014)],.004,GOLD)
        for i in range(7):
            x=.153+.063*i
            z=.032+.012*i
            end=-.071+.023*i
            draw([(x,z),(x+.046,end+.019),(x+.10,end),(x+.066,end+.03),
                  (x+.052,z+.004)],.0027,TRIM if i%2 else GOLD)
        draw([(.06,-.005),(.159,-.056),(.248,-.047)],.0036)
        draw([(.172,-.054),(.219,-.066)],.002)
        draw([(.026,-.029),(.156,-.125),(.062,-.107),(0,-.14)],.003,GOLD)
        draw([(0,-.044),(.06,-.098)],.0034)
        draw([(.115,.153),(.152,.192),(.05,.17),(0,.202)],.0029,GOLD)
        draw([(0,.154),(.118,.154)],.0036)
        stud(p,pt(.149*s,.192),.005,FELT)
    stitch([(-.07,.026),(-.106,.076),(-.19,.087),(-.104,.105),
            (-.008,.11),(.061,.094),(.012,.079),(.055,.027)],.004,GOLD)
    stud(p,pt(-.067,.094,.008),.004,FELT)
    stud(p,pt(0,.202),.006,GOLD)
    stitch([(0,.047),(0,-.024)],.0054,GOLD)


def pivot(r,c):
    z=TRAIN[r]
    t=(.805-z)/.767
    return V((c*(.141+.073*t),-.112-.11*t+.07*c*c,z))


def hem_pivot(r,s):
    return V((.066*s,0,HEM[r]))


def weights(v,levels,col):
    r=0
    while r<len(levels)-2 and v.z<levels[r+1]:
        r+=1
    f=max(0.,min(1.,(levels[r]-v.z)/(levels[r]-levels[r+1])))
    for k,w in ((r,1-f),(r+1,f)):
        for name,amount in col(k):
            if amount*w>.000001:
                yield name,amount*w


def train_weights(v):
    def row(k):
        x=min(1.,abs(v.x)/pivot(k,1).x)
        return [(f'Train_{k}_0',1-x),(f'Train_{k}_{1 if v.x>0 else -1}',x)]
    return weights(v,TRAIN,row)


def hem_weights(v):
    a=(atan2(v.x,v.y)/TAU%1)*8
    i=int(a)
    x=a-i
    def row(k):
        return [(f'Gown_{k}_{i%8}',1-x),(f'Gown_{k}_{(i+1)%8}',x)]
    return weights(v,HEM,row)


def pose(j,action,t,a,o):
    poses={}
    hips=a['hips']
    hip=j['hips'].pivot+o['hips']
    torso=hips@a['chest']
    chest=hip+hips@j['chest'].origin
    fall=smooth((t-10)/20) if action=='die' else 0
    kneel=action=='kneel'
    if kneel:
        descent=min(1.,max(0.,(.509-hip.z)/.229))
        step_back=smooth((t-7)/9)*(1-smooth((t-17)/13))
    walk=action=='walk'
    legs={}
    for s in (-1,1):
        thigh=hips@a['thigh',s]
        shin=thigh@a['shin',s]
        joint=hip+hips@j['thigh',s].origin
        knee=joint+thigh@j['shin',s].origin
        ankle=knee+shin@j['foot',s].origin
        for r,z in enumerate(HEM):
            orig=hem_pivot(r,s)
            root=hip+hips@(orig-j['hips'].pivot)
            # Loosely follow the leading shin, with extra room at the knee.
            leg=joint.lerp(knee,(.52-z)/.23) if z>.29 else knee.lerp(ankle,(.29-z)/.243)
            k=smooth((.551-z)/.154)
            delta=leg-root
            shift=V((.54*delta.x,.84*delta.y,.45*delta.z))
            point=root+shift*k
            phase=TAU*t/(30 if walk else 120)
            point.y+=k*.009*sin(phase-r*.43+s)
            point.z=max(point.z,z-.021)
            rot=hips.slerp(rotation((0,0,0)),.85*k)
            if action=='die':
                point=point.lerp(leg+V((0,0,.028)),fall)
                point.z=max(point.z,.15*fall)
                rot=rot.slerp(thigh.slerp(shin,smooth((.45-z)/.32)),fall)
            legs[r,s]=point,rot
    # Each knee pushes the front of the robe out. The moving heel lifts
    # the back independently. Blend at the side seams to avoid a sharp fold.
    for r,z in enumerate(HEM):
        left,right=legs[r,-1][0],legs[r,1][0]
        span=abs(left.y-right.y)
        for i in range(8):
            u=sin(i*TAU/8)
            v=cos(i*TAU/8)
            s=1 if u>0 else -1
            point,rot=legs[r,s]
            point=point.copy()
            if abs(u)<.01:
                point=left.lerp(right,.5)
                rot=legs[r,-1][1].slerp(legs[r,1][1],.5)
            low=smooth((.27-z)/.175)
            point.y+=v*span*(.39 if abs(u)<.01 else .20)*(1-fall)
            point.z+=low*min(.052,span*.2)*(1-fall)
            if walk and v<0:
                point.z+=low*.04*smooth((span-.16)/.1)
            if kneel:
                # The left knee lifts the front panel over the thigh. The
                # opposite side gathers on the ground around the bent leg.
                lift=(.76,.19,0,0,0,.08,.49,1.)[i]
                front=(0,.056,.142,.19,.2,.203,.205)[r]
                raised=(.325,.34,.338,.295,.213,.109,.062)[r]
                tucked=(.325,.265,.207,.148,.093,.052,.024)[r]
                point.y+=(hip.y+front*lift-point.y)*descent
                point.z+=(tucked+(raised-tucked)*lift-point.z)*descent
            poses[f'Gown_{r}_{i}']=point,rot
    for r,z in enumerate(TRAIN):
        l=(.805-z)/.767
        for c in (-1,0,1):
            pt=pivot(r,c)
            root=chest+torso@(pt-j['chest'].pivot)
            phase=TAU*(t-l*4.7-c*.72)/(30 if walk else 120)
            flutter=sin(phase+c*.72-l*1.2)
            drop=hip+pt-j['hips'].pivot
            drop.z=max(drop.z,z-.006)
            pull=.019*flutter
            bow=.049+.009*cos(phase*2+c)
            if walk:
                bow=.092+.022*cos(phase*2+c*.92)
                bow+=.111*(.5+.5*cos(2*TAU*(t-13)/30))**3*l
                pull+=.022*sin(phase)
            if action=='attack':
                pull,bow=curve(t-6*l,[(0,0,.054),(12,.016,.067),(21,.048,.122),
                                      (30,-.031,.081),(38,.007,.057),(42,0,.054)])
            drop+=V((pull,-bow,.51*bow+.012*flutter))*l
            f=smooth(l*2.5)
            point=root.lerp(drop,f)
            rot=torso.slerp(rotation((0,0,-80*pull)),f)
            if kneel:
                # Sweep the train clear of the back step, then let it pool
                # behind the raised heel as the shoulders drop.
                height=z+o['hips'].z
                spread=max(0.,.055-height)
                rest=V((hip.x+pt.x*(1+.3*spread),hip.y+pt.y-.13*l-.575*spread,
                        max(.04,height)+.014*l))
                point=point.lerp(rest,f*descent)
                point.y-=.065*l*f*step_back
                rot=rot.slerp(rotation((-82*smooth(spread/.16),0,0)),f*descent)
            if action=='die':
                # As his back hits the ground, spread the train down the field.
                settle=smooth((t-7)/19)
                rest=V((hip.x+pt.x*1.17,-.552-.49*l+.07*abs(c),.082-.021*l))
                point=point.lerp(rest,settle)
                point.z=max(point.z,.042)
                rot=rot.slerp(rotation((-86,0,0)),settle)
            poses[f'Train_{r}_{c}']=point,rot
    return poses


def bind(j,samples):
    pivots={f'Train_{r}_{c}':pivot(r,c) for r in range(len(TRAIN)) for c in (-1,0,1)}
    pivots.update({f'Gown_{r}_{i}':hem_pivot(r,0 if i%4==0 else (1 if i<4 else -1))
                   for r in range(len(HEM)) for i in range(8)})
    bind_layers('CourtDress',j,samples,pivots,{'train':train_weights,'gown':hem_weights},pose)
