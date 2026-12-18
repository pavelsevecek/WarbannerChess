"""Blender field painting. Distances are measured in board squares, +Y goes north."""
from math import sin, pi
import numpy as np
import forge
from forge import field, image_file

SIZE=4096
SPAN=16
SCALE=SIZE//SPAN


def smooth(left,right,v):
    t=max(0.,min(1.,(v-left)/(right-left)))
    return t*t*(3-2*t)


def paths(x,y,fn=sin,maximum=max,minimum=min):
    """Width of the perimeter trail, and cart roads winding away to each side."""
    a,b=abs(x),abs(y)
    edge=maximum(a,b)
    # Round off corners where the wagon changes direction.
    turn=minimum(a,b)-3.72
    apron=edge+.18*maximum(0.,turn)**2
    lane=abs(apron-4.35-.034*fn(3*y+4*x)-.023*fn(6*y-3*x))-.27
    cross=minimum(abs(y-.88*fn(1.4*x)-.047*x*x)-.33,
                  abs(x+.61*fn(1.06*y)+.19*y)-.27)
    return minimum(lane,cross+maximum(0.,4.26-edge)*3.)


def elevation(x,y):
    edge=max(abs(x),abs(y))
    # Keep anchors at the square centers, slightly lower the trampled seams.
    rx,ry=sin(pi*x),sin(pi*y)
    wear=max(0.,1.-min(abs(rx),abs(ry))*3.65)
    z=.0024*sin(11*x-4*y)*sin(14*y+x)+.0017*sin(17*y+6*x)+.0025*rx*ry
    z-=.009*wear*wear*(1-smooth(3.98,4.14,edge))
    if edge>3.99:
        way=paths(x,y)
        shoulder=smooth(-.13,.27,way)
        z-=smooth(3.99,4.26,edge)*(.028*(1-shoulder)+.023*smooth(.061,.0,abs(way)))
        z+=smooth(4.14,6.6,edge)*(.23*sin(1.35*x+.9*y)+.12*sin(2.3*y-.4*x)
                                +.052*sin(3.9*x-2.64*y)+.029*sin(5.5*x+4*y))*(.35+.65*shoulder)
        z+=smooth(6.8,14.,edge)*(.69+.54*sin(.69*x+.5*y)+.45*sin(.89*y-.35*x))
        z+=smooth(13.,32.,edge)*(2.4+1.53*sin(.31*x+.41*y)+1.2*sin(.73*y-.28*x))
    return z


def coverage(x,y):
    if max(abs(x),abs(y))<=4:
        dx=sin(pi*(x+.012*sin(14*y+3*x)))
        dy=sin(pi*(y+.012*sin(14*x-7*y)))
        return smooth(-.077,.083,dx*dy)
    return smooth(-.13,.25,paths(x,y))*(.86+.14*sin(11*x-3*y))


def sat(x):
    return np.clip(x,0.,1.)


def ramp(a,b,v):
    t=sat((v-a)/(b-a))
    return t*t*(3.-2.*t)


def noise(seed,scale,x,y):
    # Every strip looks up the same deterministic lattice, never identical tiles.
    rng=np.random.default_rng(seed)
    grid=rng.standard_normal((scale+2,scale+2),dtype='f')
    u,v=x*scale,y*scale
    i,j=u.astype('i'),v.astype('i')
    u,v=u-i.astype('f'),v-j.astype('f')
    u*=u*(3-2*u)
    v*=v*(3-2*v)
    return ((grid[j,i]*(1-u)+grid[j,i+1]*u)*(1-v)+
            (grid[j+1,i]*(1-u)+grid[j+1,i+1]*u)*v)


def mix(a,b,t):
    return a+(b-a)*t[...,None]


def pigment(rgb):
    return np.array(rgb,dtype='f')/255.


def clay_cells(x,y,period=173):
    # Separation of the two closest clods forms winding drying fissures.
    xi,yi=np.floor(x).astype('i'),np.floor(y).astype('i')
    dx,dy=x-xi.astype('f'),y-yi.astype('f')
    rng=np.random.default_rng(451)
    dots=rng.uniform(.08,.92,(2,period,period)).astype('f')
    first=np.full_like(x,5.)
    second=first.copy()
    for a in range(-1,2):
        for b in range(-1,2):
            r=(a+dots[0,(yi+b)%period,(xi+a)%period]-dx)**2+(b+dots[1,(yi+b)%period,(xi+a)%period]-dy)**2
            second=np.minimum(second,np.maximum(r,first))
            first=np.minimum(first,r)
    return np.sqrt(second)-np.sqrt(first)


def wearmarks():
    # Press oval heels and open horseshoes into a few arcs of soft earth.
    marks=np.zeros((SIZE,SIZE),'f')
    rng=np.random.default_rng(4401)
    for i in range(28):
        side=i%4
        trail=rng.uniform(-4.,2.7)
        across=rng.uniform(4.05,4.54)
        shoe=i%3==0
        for j in range(rng.integers(4,10)):
            x=trail+.03*rng.normal()
            y=across+.059*(-1)**j+.014*rng.normal()
            a=rng.uniform(-.15,.15)+.16*(-1)**j
            for _ in range(side):
                x,y,a=y,-x,a-pi/2
            u,v=round(SIZE*.5+SCALE*x),round(SIZE*.5+SCALE*y)
            t=np.s_[v-29:v+29,u-29:u+29]
            if marks[t].shape!=(58,58):
                continue
            by,bx=np.mgrid[-29:29,-29:29]/SCALE
            ax=bx*np.cos(a)+by*np.sin(a)
            ay=by*np.cos(a)-bx*np.sin(a)
            if shoe:
                d=np.hypot(ax/.049,ay/.041)
                mask=ramp(.22,.04,abs(d-.83))*ramp(-.04,-.018,ax)
            else:
                sole=np.hypot((ax-.025)/.048,ay/.029)
                heel=np.hypot((ax+.052)/.022,ay/.023)
                mask=ramp(1.14,.76,np.minimum(sole,heel))
            marks[t]=np.maximum(marks[t],mask*rng.uniform(.35,1.))
            trail+=rng.uniform(.28,.49)
            across+=rng.uniform(-.04,.04)
    return marks


def soil(color,height,surface):
    marks=wearmarks()
    rng=np.random.default_rng(3005)
    for k in range(0,SIZE,256):
        part=np.s_[k:k+256,:]
        v,u=(np.mgrid[k:k+256,:SIZE].astype('f')+.5)/SIZE
        x,y=(u-.5)*SPAN,(v-.5)*SPAN
        n=lambda seed,s: noise(seed,s,u,v)
        basin=n(11,9)*.55+n(23,22)*.31+n(67,49)*.2
        wash=n(43,31)*.58+n(21,73)*.37+n(108,213)*.31
        clump=n(52,111)*.61+n(13,284)*.48+n(17,562)*.28
        grit=n(12,675)*.63+n(14,1355)*.44+rng.normal(0.,.4,x.shape).astype('f')
        fleck=rng.standard_normal(x.shape,dtype='f')
        ax=x+.012*n(572,94)+.008*n(241,207)+.004*grit+.003*fleck
        by=y+.013*n(101,126)+.007*n(121,305)+.005*n(9,718)+.003*fleck
        edge=np.maximum(abs(ax),abs(by))
        inner=ramp(4.04,3.98,edge)
        dx,dy=np.sin(pi*ax),np.sin(pi*by)
        distance=np.minimum(abs(dx),abs(dy))/pi
        sod=ramp(-.043,.049,np.sign(dx*dy)*distance+.009*clump)
        way=paths(ax,by,np.sin,np.maximum,np.minimum)+.012*clump
        rut=ramp(.052,.003,abs(way))
        path=ramp(.26,-.092,way)*(1-inner)
        verge=ramp(-.16,.35,way+.11*wash+.05*grit)
        turf=sod*inner+verge*(1-inner)
        border=ramp(.051,.008,distance)*inner
        # Dry islands of silver grass interspersed with deep, cooler moss.
        moss=ramp(-.96,1.14,.6*basin+.52*wash+.65*clump+.16*grit)
        parched=ramp(.45,1.62,.46*basin-.85*wash+.56*clump+.18*grit)
        meadow=mix(pigment([42,65,35]),pigment([102,122,55]),moss)
        meadow=mix(meadow,pigment([147,131,74]),parched*.79)
        # Loose grit, exposed roots and bare patches even on a grassy square.
        turf*=1-.83*ramp(.88,1.78,-clump+.38*grit+.45*wash+.17*fleck)
        turf+=.58*(1-turf)*ramp(1.22,1.94,clump+.62*wash-.29*grit-.32*path)
        meadow*=(1+.134*grit+.082*fleck+.09*clump)[:,:,None]
        moisture=ramp(-.82,1.24,basin*.84-.47*clump-.38*wash+.48*path+.39*rut)
        puddle=ramp(.6,1.45,.52*basin+.33*wash+.19*grit+.81*rut)*path
        loam=mix(pigment([185,150,109]),pigment([121,83,55]),moisture)
        loam=mix(loam,pigment([81,62,47]),.38*path+.38*puddle)
        cracks=clay_cells(7.6*(ax+.029*clump),7.6*(by+.028*wash))
        cracks=ramp(.072,.003,cracks)*ramp(-.32,.98,clump+wash-.4*path-.13*grit)
        gravel=ramp(.62,1.69,grit+.24*clump+.26*fleck)
        loam*=(1+.067*wash+.047*clump+.072*grit+.044*fleck-.36*cracks-.19*rut)[...,None]
        loam=mix(loam,pigment([201,179,149]),.5*gravel)
        rgb=mix(loam,meadow,turf)
        dent=marks[part]*(1-.33*sat(grit))
        color[part]=rgb*(1-.19*border-.41*dent-.084*(1-inner))[:,:,None]
        height[part]=(.84*clump+.55*grit+.19*fleck+1.18*gravel-1.36*cracks
                      +turf*(1.78+.73*grit+.35*fleck)-2.32*border-4.*dent-3.1*rut)*(1-.82*puddle)
        block=lambda a:a.reshape(64,4,SIZE//4,4).mean(axis=(1,3))
        surface[k//4:k//4+64]=np.stack([block(turf),block(.95-.22*moisture-.44*puddle+.12*turf),
                                        block(path)],axis=2)


def scatter(color,height,surface):
    # Layer wind-laid, bent blades and fragments of broken straw. Their relief
    # is baked as well, retaining the shape when viewed at a grazing angle.
    rng=np.random.default_rng(319)
    for i in range(19):
        x,y=rng.integers(20,SIZE-20,size=(2,80000))
        cover=surface[y//4,x//4,0]
        keep=rng.random(x.size)<.032+.97*cover
        x,y,cover=x[keep],y[keep],cover[keep]
        n=x.size
        t=rng.uniform(0,2*pi,n)+.42*np.sin(y*.009)
        turn=rng.normal(.0,.32,n)
        length=rng.uniform(3,16,n)
        dry=(rng.random(n)<.085)|(cover<.46)
        leaf=color[y,x]*rng.uniform(.9,1.54,(n,1))
        leaf[dry]=pigment([184,152,90])*rng.uniform(.67,1.27,(dry.sum(),1))
        width=rng.uniform(.6,1.25,n)
        for j in range(15):
            u=j/15.
            a=t+turn*u
            p=(y+length*u*np.sin(a)).astype('i')
            q=(x+length*u*np.cos(a)).astype('i')
            alpha=width*(1-u*.62)
            color[p+1,q]*=(1-.18*alpha)[:,None]
            color[p,q]=mix(color[p,q],leaf*(.7+u*.58),alpha*.87)
            height[p,q]+=alpha*1.68
    # Angular pale and slate aggregate, embedded a little below the surface.
    for size,count in [(1.6,116000),(3.3,38000),(6.6,7700)]:
        x,y=rng.integers(12,SIZE-12,(2,count))
        cover=surface[y//4,x//4,0]
        keep=(rng.random(count)<1.-.81*cover)
        x,y=x[keep],y[keep]
        n=x.size
        radius=rng.uniform(.47,1.,n)*size
        shape=rng.uniform(.61,1.42,n)
        lean=rng.uniform(-.48,.48,n)
        base=rng.uniform(.52,1.21,(n,1))*pigment([184,158,125])
        for j in range(-int(size*1.45),int(size*1.45)+1):
            for i in range(-int(size*1.45),int(size*1.45)+1):
                d=(np.abs(i+j*lean)**2.4+np.abs(j*shape)**2.4)**(1/2.4)/radius
                ix=d<1.32
                p,q=y[ix]+j,x[ix]+i
                k=d[ix]
                dome=sat(1-k*k)**.54
                chip=base[ix]*(.79+.24*dome[:,None])
                under=color[p,q]*(1-.28*ramp(1.32,.86,k))[:,None]
                color[p,q]=mix(under,chip,.92*ramp(1.04,.71,k))
                height[p,q]=height[p,q]*(1-.51*dome)+dome*(1.86+.54*radius[ix])


def grain_map():
    """Tileable close-range grain, with two slope components and a mineral mask."""
    forge.rng=np.random.default_rng(520)
    mineral=.55*field(9)+.51*field(24)+.4*field(54)+.34*field(142)
    sand=field(375)+.52*field(512)
    grit=field(111)+.54*field(197)
    ridges=abs(grit+.32*mineral)
    occlusion=np.exp(-ridges*7.)*ramp(-.2,1.1,mineral)
    silicate=ramp(1.21,1.69,-sand+.5*grit)
    relief=.38*mineral+.36*grit+.15*sand-.49*occlusion+.24*silicate
    value=.5+.145*mineral+.109*grit+.064*sand-.25*occlusion+.17*silicate
    dx=np.roll(relief,1,1)-np.roll(relief,-1,1)
    dy=np.roll(relief,1,0)-np.roll(relief,-1,0)
    weight=.5/np.sqrt(dx*dx+dy*dy+1.)
    image_file("field_grain",np.stack([.5+dx*weight,.5+dy*weight,value],axis=2),True)


def ground_maps():
    grain_map()
    color=np.empty((SIZE,SIZE,3),'f')
    height=np.empty((SIZE,SIZE),'f')
    surface=np.empty((SIZE//4,SIZE//4,3),'f')
    soil(color,height,surface)
    print("Painted paths and soil",flush=True)
    scatter(color,height,surface)
    image_file('field',color)
    image_file('field_surface',surface,True)
    gy,gx=np.gradient(height)
    color[:,:,0]=-gx*.39
    color[:,:,1]=-gy*.39
    color[:,:,2]=1
    color/=np.linalg.norm(color,axis=2)[:,:,None]
    image_file('field_normal',.5+.5*color,True)
