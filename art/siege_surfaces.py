"""Belfry atlas. Riven oak, cut ends, wet hides, hammered straps and woven liveries."""
import forge
from forge import *
from soldier_surfaces import _scratches


def oak(x,y,noise,endgrain):
    # Carry grain around knots. Offset both long checks and the thin latewood
    # rings with the same displacement so cracks follow the softer fibers.
    axis=x+.015*field(3,5)+.005*field(13,7)+.0006*noise
    eyes=0.
    for u,v,r in [(.21,.31,.04),(.84,.82,.047),(.55,.48,.024),(.63,.12,.035),(.25,.92,.018)]:
        a,b=(x-u)/r,(y-v)/r
        rho=np.hypot(a,1.22*b)
        axis-=r*a*np.exp(-.38*rho*rho)
        eyes+=np.exp(-rho*rho*3)*(.48+.13*np.sin(rho*25))+.19*np.exp(-((rho-.72)*9)**2)
    coarse=field(6,51)
    if endgrain:
        axis=np.hypot(x-.48,y-.52)+.006*field(7)
        eyes=0.
    rings=axis*47+2.3*field(4,6)+.11*field(7,54)
    lines=np.exp(-14*(np.sin(TAU*.5*rings)**2))
    checks=lines*np.maximum(0,field(5,39)-.62)
    splinters=.75*field(22,259)+.66*field(12,163)
    shade=1+.10*coarse+.103*field(5,19)+.08*splinters+.06*noise-.20*lines-.42*checks-eyes
    depth=.31*coarse+.19*splinters+.082*noise-.31*lines-.61*checks-.56*eyes
    return shade,depth


def embroidery(x,y):
    """Embroidered keep and a barred gate above two gold chevrons."""
    u=abs(x-.5)
    # Avoid stretching the device where the tip of the guidon tapers.
    base=.12+.48*u
    hem=np.minimum(.46-u,y-base)
    border=(abs(hem-.014)<.009)|(abs(hem-.046)<.004)
    stitch=np.hypot((y*28)%1-.5,38*(u-.427))<.23
    keep=(u<.208-.16*(y-.43))&(y>.433)&(y<.69)
    keep|=(u<.235)&(y>.675)&(y<.795)&((y<.731)|(u<.046)|(u>.142))
    keep|=(u<.229)&(abs(y-.426)<.022)
    arch=(np.hypot(u,np.maximum(0,y-.516)*1.5)<.081)&(y>=.401)
    keep&=~(arch|((abs(u-.112)<.014)&(abs(y-.613)<.033)))
    bars=arch&((abs((u+.016)% .032-.016)<.004)|(abs(y-.495)<.007))&(y>.459)
    bands=(u<.219)&(abs(y-.675)<.009)
    diamonds=(abs(u-.292)+abs((y-.574)*1.27)<.045)|(u+abs((y-.869)*1.4)<.045)
    gold=(bands|bars|diamonds|border|stitch|(abs(y-.934)<.006))&(y>base)
    return keep.astype(float),gold.astype(float)


def paint_siege():
    rng=forge.rng=np.random.default_rng(1291)
    # End grain, rope, heartwood, linen, plate, bronze, cloth, leather,
    # dyed lining, iron, soot, steel, sapwood, pitch, guidon, gilding.
    day=['936338','b1986c','84512c','96672d',
         'ccc8bb','b08b51','e3e4df','493124',
         'b6bec6','514c49','191511','dbd9ce',
         '9a673b','583524','e3e4df','dfad57']
    night=['775036','987c53','6d462d','e5c997',
           '505b6a','a68152','1a395b','34241c',
           '34587d','454245','141114','b7bdbd',
           '825738','472b20','183b63','c59b5c']
    shine=[.71,.96,.73,.89,.38,.48,.87,.65,.89,.54,.97,.32,.72,.76,.91,.35]
    metal=[0,0,0,0,.78,.81,0,0,0,.76,0,.84,0,0,0,.78]
    light,dark,orm,normals=[np.empty((4*N,4*N,3),dtype='f') for _ in range(4)]
    y,x=np.mgrid[0:N,0:N]/N
    for i in range(16):
        grain=field(N)
        mottling=field(6)+.67*field(15)+.42*field(44)+.21*field(117)
        patina=np.clip(.50*mottling+.13*grain-.47,0,1)
        tint=np.zeros((N,N,3))
        rough=shine[i]+.04*mottling+.027*grain
        metallic=metal[i]*(1-.58*patina)
        if i in (WOOD,HORSE,SKIN,STONE):
            shade,depth=oak(x,y,grain,i==STONE)
            shade+=.063*mottling
            # Sun-bleached wood and dark damp pockets of tannin.
            tint[:]=patina[:,:,None]*[.005,.035,.067]
        elif i in (CLOTH,PLUME,FELT,GEM):
            threads=np.sin(TAU*(x*196+y*23))*np.cos(TAU*(y*146-x*17))
            shade=1+.085*mottling+.058*grain+.116*threads
            depth=.161*threads+.063*grain+.15*mottling
            if i==GEM:
                tower,gold=embroidery(x,y)
                shade-=np.maximum(0,.33-y+.059*mottling)
                depth+=.36*tower+.64*gold
                rough-=.48*gold
                metallic+=.73*gold
        elif i==JADE:
            twist=np.cos(TAU*(y*74+x*56)+.48*field(17))
            shade=1+.15*twist+.11*grain+.06*mottling
            depth=.32*twist+.13*grain
        elif i in (HIDE,VOID):
            cracks=np.exp(-abs(field(23)+.34*field(67)+.08*grain)*9)
            shade=1+.13*mottling+.07*grain-.25*cracks
            depth=.16*grain+.24*mottling-.35*cracks
        else:
            score=_scratches(rng,N)
            pits=np.maximum(0,.83*field(190)+.24*grain-1.1)
            hammer=field(36)
            shade=1+.065*mottling+.05*grain-.38*patina-.35*score-.27*pits+.026*hammer
            tint[:]=patina[:,:,None]*[.123,.032,-.018]
            rough+=.17*patina-.22*score+.12*pits
            depth=.43*field(7)+.122*hammer+.036*grain-.44*score-.41*pits
        tile=np.s_[i//4*N:(i//4+1)*N,i%4*N:(i%4+1)*N]
        for sheet,palette in [(light,day),(dark,night)]:
            color=np.array(list(bytes.fromhex(palette[i])))/255.
            if i==GEM:
                thread=[.588,.404,.176] if sheet is light else [.91,.823,.629]
                color=np.where(tower[:,:,None]>0,thread,color)
                color+=gold[:,:,None]*([.89,.679,.349]-color)
            sheet[tile]=color*shade[:,:,None]+tint
        orm[tile]=np.stack([np.ones_like(x),rough,metallic],axis=-1)
        dy,dx=np.gradient(depth)
        vec=np.stack([-dx,-dy,np.ones_like(dx)],axis=-1)
        normals[tile]=.5+.5*vec/np.linalg.norm(vec,axis=-1)[:,:,None]
    for name,data in [('light',light),('dark',dark),('finish',orm),('normal',normals)]:
        image_file('siege_'+name,data,name in ('finish','normal'))

