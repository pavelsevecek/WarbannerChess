"""Portrait, spun gold, silk damask and parade harness for both armies."""
import forge
from forge import *
from soldier_surfaces import _mail, _scratches
from queen_face import paint as portrait


def paint_queen():
    # Lips, iris, hair, pearl, tempered plate, antique gilt, silk, hide,
    # linked mail, iron, kohl, silver, umber, complexion, enamel, gilding.
    day=['a94f48','3a6378','d6973e','f4e8cd',
         'c7c7c4','af7d3b','dddfdf','43221b',
         '77756f','494541','1e1311','dee2df',
         '835027','d59c7b','dce9f1','e5b44f']
    night=day.copy()
    night[4:10]=['414a58','ad7945','193752','301d1b','666666','343133']
    night[GEM]='164b94'
    rough=[.484,.21,.47,.37,.30,.39,.82,.64,.49,.48,.80,.24,.57,.555,.19,.275]
    metal=[0,0,.025,.12,.82,.78,0,0,.73,.77,0,.88,0,0,.29,.79]
    paint_court("regalia",1412,day,night,rough,metal,portrait)


def paint_court(atlas,seed,day,night,rough,metal,paint_face,textiles=None):
    """Share the metal, portrait and strand finishes across the two sovereigns."""
    rng=forge.rng=np.random.default_rng(seed)
    y,x=np.mgrid[0:N,0:N]/N
    light,dark,orm,normal=[np.empty((4*N,4*N,3),dtype='f') for _ in range(4)]
    for i in range(16):
        grain=field(N)
        cloud=field(7)+.61*field(23)+.38*field(76)
        tint=np.zeros((N,N,3))
        shine=rough[i]+.028*cloud+.015*grain
        oxide=np.zeros_like(x)
        if textiles and i in textiles:
            shade,depth=textiles[i](x,y,grain,cloud)
        elif i==SKIN:
            color=paint_face(x,y)
            shade=1+.014*grain+.011*cloud
            depth=.018*grain+.032*cloud
        elif i in (STONE,FELT,JADE,GEM,VOID):
            shade=1+.023*cloud+.018*grain
            depth=.024*grain+.038*cloud
        elif i in (WOOD,HORSE):
            phase=x+.007*field(3,5)+.002*field(8,24)
            locks=.097*field(5,40)+.086*field(18,143)+.065*field(31,289)
            filaments=np.cos(157*TAU*phase)
            shade=1+locks+.112*filaments+.039*grain+.041*cloud
            tint[:,:,2]=np.maximum(0,shade-1)*.28
            depth=locks*.88+.132*filaments+.031*grain
            shine-=.12*locks
        elif i==PLUME:
            mail=_mail(x,y)
            shade=.42+.84*mail+.06*grain
            depth=1.1*mail
            shine=.61-.23*mail+.018*grain
        elif i==CLOTH:
            # A diagonal lattice of four-lobed flowers woven into the silk.
            u,v=x*9,y*12
            a=(u+np.floor(v)*.5)%1-.5
            b=v%1-.5
            edge=.23+.072*np.cos(4*np.arctan2(a,b))
            pattern=np.exp(-((np.hypot(a,b)-edge)*26)**2)
            pattern+=np.exp(-((abs(a)*1.5+abs(b)-.119)*24)**2)
            weave=np.sin(TAU*(x*145+y*15))*np.cos(TAU*(y*189-x*9))
            shade=1+.07*cloud+.059*grain+.25*pattern+.13*weave
            depth=.112*weave+.17*pattern+.048*grain
        elif i==HIDE:
            cracks=np.exp(-abs(field(18)+.34*field(59)+.11*grain)*8)
            shade=1+.11*cloud-.21*cracks+.085*grain
            depth=.09*grain-.22*cracks+.127*cloud
        else:
            oxide=np.clip(.52*cloud+.13*grain-.83,0,1)
            score=_scratches(rng,N)
            pits=np.clip(.7*field(236)+.23*grain-1.32,0,1)
            grind=.02*field(400,14)
            shade=1+.032*cloud+.032*grain+grind-.35*oxide-.42*pits-.28*score
            tint[:]=oxide[:,:,None]*[.067,.02,-.016]
            depth=.29*field(8)+.064*field(80)+.02*grain+grind-.29*score-.32*pits
            shine+=.19*oxide+.13*pits-.14*score
        tile=np.s_[i//4*N:(i//4+1)*N,i%4*N:(i%4+1)*N]
        for sheet,palette in [(light,day),(dark,night)]:
            base=color if i==SKIN else np.array(list(bytes.fromhex(palette[i])))/255.
            sheet[tile]=base*shade[:,:,None]+tint
        orm[tile]=np.stack([np.ones_like(x),shine,metal[i]*(1-.48*oxide)],axis=-1)
        dy,dx=np.gradient(depth)
        n=np.stack([-dx,-dy,np.ones_like(x)],axis=-1)
        normal[tile]=.5+.5*n/np.linalg.norm(n,axis=-1)[:,:,None]
    for name,data in [('light',light),('dark',dark),('finish',orm),('normal',normal)]:
        image_file(atlas+'_'+name,data,name in ('finish','normal'))

