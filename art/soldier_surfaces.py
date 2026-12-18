"""Blender texture generator. All four maps share the 4 x 4 forge atlas layout."""
import forge
from forge import *

MAIL = JADE


def _mail(x, y):
    # Stagger the links and change their handedness on alternating courses.
    # The closest strand owns the highlight at each crossing.
    u, v = x*56, y*76
    surface = np.full_like(u, -1.)
    for k in [-1, 0, 1]:
        row = np.floor(v)+k
        sign = 2*(row%2)-1
        dv = v-row-.5
        du = (u+row*.5)%1-.5
        r = np.hypot(du/.447, (dv+du*sign*.46)/.656)
        section = np.clip(1-((r-1)*3.52)**2, 0, 1)
        ring = np.where(section>0, np.sqrt(section)+.56*dv+.17*sign*du,-1)
        surface = np.maximum(surface,ring)
    return np.maximum(surface+.26,0)


def _scratches(rng, size):
    marks=np.zeros((size,size))
    for _ in range(390):
        a=rng.normal(.64,.48) if rng.random()<.62 else rng.random()*TAU
        width=rng.uniform(.37,1.3)
        t=np.arange(rng.integers(4,110))
        x,y=rng.integers(size,size=2)
        v=np.sin(pi*t/len(t))**.5*rng.uniform(.2,1)
        for d in [0,1]:
            px=(x+t*cos(a)-d*width*sin(a)).astype(int)%size
            py=(y+t*sin(a)+d*width*cos(a)).astype(int)%size
            marks[py,px]=np.maximum(marks[py,px],v*(1-.65*d))
    return marks


def _mount(white, black, orm, normal):
    """Use the three unused tiles for a dapple gray, a bay, soft nose and eyes."""
    for i in (SKIN,STONE,GEM):
        tile=np.s_[i//4*N:(i//4+1)*N,i%4*N:(i%4+1)*N]
        nap=field(378,42)+field(221,84)*.55+field(N)*.68
        grain=field(9)+.62*field(31)+.24*field(154)
        if i==SKIN:
            # The dapples break up in finer hair at the edges of each rosette.
            edge=np.abs(field(18)+.28*field(47)+.14*field(116)+.07*nap)
            bloom=np.exp(-2.7*edge**2)
            white[tile]=(1+.072*grain+.047*nap-.203*bloom)[:,:,None]*[.74,.722,.688]
            black[tile]=(1+.088*grain+.057*nap-.049*bloom)[:,:,None]*[.408,.205,.114]
            shine=.60+.055*grain+.06*nap
        elif i==STONE:
            white[tile]=(1+.07*grain+.07*nap)[:,:,None]*[.26,.232,.218]
            black[tile]=(1+.07*grain+.07*nap)[:,:,None]*[.144,.109,.105]
            shine=.715+.045*grain
        else:
            white[tile]=black[tile]=[.053,.033,.02]
            shine=np.full((N,N),.126)
        orm[tile]=np.stack([np.ones_like(nap),shine,np.zeros_like(nap)],axis=2)
        dy,dx=np.gradient(nap*.064+grain*.045)
        v=np.stack([-dx,-dy,np.ones_like(nap)],axis=-1)
        normal[tile]=.5+.5*v/np.linalg.norm(v,axis=-1)[:,:,None]
    normal[tile]=[.5,.5,1.]


def paint_soldier():
    rng=forge.rng=np.random.default_rng(1453)
    # Gold appliqué stands out against the white shields and cloaks.
    light=['706557','646264','734527','a57634',
           'c8c8bf','ae874f','e2e3df','45281b',
           'bdc3c7','4c4b48','151313','dadad3',
           '926039','54413a','6f7160','c7a367']
    dark=light.copy()
    dark[3:9]=['d9c7a0','444e58','908062','182f49','32201b','2d4c69']
    dark[11]='b2b8b6'
    rough=[.78,.47,.62,.84, .33,.43,.91,.59, .89,.46,.88,.24, .69,.94,.57,.31]
    metal=[.03,.72,0,0, .81,.82,.01,.02, 0,.79,0,.89, .01,0,.57,.81]
    white,black,orm,normal=[np.empty((4*N,4*N,3),dtype='f') for _ in range(4)]
    y,x=np.mgrid[0:N,0:N]/N
    for i in range(16):
        grain=field(N)
        stain=field(6)+.67*field(16)+.35*field(50)+.22*field(128)
        oxide=np.clip(.65*stain+.11*grain-.75,0,1)
        pit=np.clip(.7*field(231)+.2*grain-1.3,0,1)
        tint=np.zeros((N,N,3))
        polish=rough[i]+.04*stain+.026*grain
        if i==MAIL:
            link=_mail(x,y)
            shade=.41+.82*link+.052*grain
            polish=.63-.22*link+.02*grain
            depth=1.12*link
        elif i==WOOD:
            lines=y*100+field(83,5)*.78+field(4,2)*3.
            shade=1+.121*field(75,5)+.086*np.cos(TAU*lines)+.032*grain
            depth=.092*np.cos(TAU*lines)+.091*field(240,8)
        elif i in (FELT,CLOTH,PLUME,SKIN):
            threads=np.sin(TAU*(x*158+y*21))*np.cos(TAU*(y*158-x*21))
            shade=1+.129*stain+.084*grain+.145*threads
            shade-=.27*np.maximum(0,field(4,82)*.37+stain*.12-.34)
            depth=.146*threads+.062*grain+.12*stain
        elif i in (HIDE,HORSE,STONE,VOID):
            crease=np.exp(-abs(field(21)+.37*field(76)+.10*grain)*8)
            shade=1+.085*grain+.125*stain-.18*crease
            depth=.109*grain+.24*stain-.21*crease
        else:
            scuff=_scratches(rng,N)
            brushed=field(410,14)*.028
            shade=1+.039*stain+brushed+.042*grain-.53*oxide-.52*pit-.22*scuff
            tint[:]=oxide[:,:,None]*[.071,.011,-.034]
            polish+=.25*oxide+.18*pit-.19*scuff
            depth=.38*field(9)+.09*field(79)+.022*grain+brushed-.48*scuff-.41*pit
        tile=np.s_[i//4*N:(i//4+1)*N,i%4*N:(i%4+1)*N]
        for atlas,palette in [(white,light),(black,dark)]:
            base=np.array(list(bytes.fromhex(palette[i])))/255.
            atlas[tile]=base*shade[:,:,None]+tint
        orm[tile]=np.stack([np.ones_like(x),polish,metal[i]*(1-.43*oxide)],axis=-1)
        dy,dx=np.gradient(depth)
        vec=np.stack([-dx,-dy,np.ones_like(x)],axis=-1)
        normal[tile]=.5+.5*vec/np.linalg.norm(vec,axis=-1)[:,:,None]
    _mount(white,black,orm,normal)
    image_file("soldier_light",white)
    image_file("soldier_dark",black)
    image_file("soldier_finish",orm,True)
    image_file("soldier_normal",normal,True)


def armor_material(atlas="soldier", label="Man at arms • harness"):
    """Use the light army maps for the editable Blender file."""
    mat=forge.material
    mat.name=label
    nodes=mat.node_tree.nodes
    bs=nodes.get("Principled BSDF")
    for tex in list(nodes):
        if tex.type!='TEX_IMAGE':
            continue
        is_color=tex.location.y>0
        img=tex.image
        name=atlas+('_light' if is_color else '_finish')
        img.filepath="//../assets/"+name+".png"
        img.name=name
    tex=nodes.new("ShaderNodeTexImage")
    tex.location=(-740,-428)
    tex.image=bpy.data.images.load(str(OUT/(atlas+"_normal.png")))
    tex.image.colorspace_settings.name='Non-Color'
    tex.image.filepath="//../assets/"+atlas+"_normal.png"
    bump=nodes.new("ShaderNodeNormalMap")
    bump.location=(-400,-400)
    mat.node_tree.links.new(tex.outputs[0],bump.inputs[1])
    mat.node_tree.links.new(bump.outputs[0],bs.inputs['Normal'])

