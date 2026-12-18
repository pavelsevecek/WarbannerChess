"""Sandy dromedary coat, smooth weights for the neck and long, jointed legs."""
from math import cos, sin
from forge import Part, SKIN, TAU, HIDE, HORSE, STONE
from horse_skin import smooth, remesh, rein_mesh, bind_mount


class Fur(int):
    def __new__(cls,r,g,b):
        mat=int.__new__(cls,SKIN)
        mat.tint=(r,g,b,1.)
        return mat


COAT=Fur(1.,.634,.329)
LIGHT=Fur(1.,.845,.622)
DARK=Fur(.48,.242,.11)


# Rib cage, rump and the single hump. Y, half width, belly and spine.
BARREL=[(-.54,.027,.735,.797),(-.527,.074,.699,.836),(-.48,.115,.661,.886),
        (-.40,.15,.606,.923),(-.35,.16,.606,.964),(-.31,.165,.593,1.012),
        (-.24,.172,.581,1.102),(-.20,.176,.567,1.138),(-.17,.18,.553,1.123),
        (-.13,.18,.542,1.076),(-.09,.183,.54,1.034),(-.02,.18,.53,.968),
        (.07,.176,.535,.942),(.145,.165,.536,.945),(.22,.144,.56,.928),
        (.29,.13,.60,.887),(.365,.093,.645,.82),(.40,.04,.669,.731)]


def sculpt():
    p=Part("Sculpt")
    rows=[]
    for y,width,belly,spine in BARREL:
        row=[]
        for i in range(48):
            a=TAU*i/48
            h=-sin(a)
            w=width*(1-.14*h-.24*max(0,h)**2)
            row.append((w*cos(a),y,(belly+spine+h*(spine-belly))*.5))
        rows.append(row)
    p.rings(rows,SKIN)
    # The base sweeps forwards beneath the throat, then curves back to the skull.
    p.loft(SKIN,[(z,w,d,0,y) for z,w,d,y in [
        (.63,.068,.097,.301),(.684,.118,.153,.321),(.742,.128,.161,.343),
        (.79,.118,.157,.371),(.849,.098,.131,.414),(.909,.09,.109,.448),
        (.971,.084,.095,.462),(1.038,.078,.083,.45),(1.094,.074,.08,.436),
        (1.15,.075,.076,.425),(1.193,.068,.068,.427),(1.222,.041,.052,.431)]],36)

    for s in (-1,1):
        def muscle(x,y,z,w,d,h,pitch=0):
            p.ball(SKIN,(s*x,y,z),(w,d,h),(pitch,0,0),24,16)
        def limb(x,stations):
            p.loft(SKIN,[(z,w,d,s*x,y) for z,w,d,y in stations],22)
        # Powerful thighs above a prominent backward hock, narrow shanks.
        muscle(.087,-.382,.739,.086,.135,.161,9)
        muscle(.11,-.354,.66,.064,.097,.132,22)
        muscle(.112,-.419,.647,.053,.062,.149,14)
        limb(.111,[(.311,.026,.034,-.418),(.355,.035,.049,-.427),
             (.393,.036,.054,-.407),(.468,.046,.065,-.357),
             (.53,.057,.083,-.304),(.596,.068,.109,-.319),(.677,.061,.102,-.34)])
        muscle(.11,-.411,.476,.023,.031,.137,-14)
        muscle(.11,-.454,.364,.027,.027,.041)
        limb(.11,[(.038,.035,.042,-.389),(.077,.03,.034,-.403),
             (.106,.028,.034,-.413),(.149,.022,.025,-.418),(.258,.02,.024,-.423),
             (.317,.024,.027,-.425),(.35,.03,.043,-.425),(.374,.03,.04,-.426)])
        # Narrow shoulders and long forelegs with darker knee pads.
        muscle(.079,.27,.738,.08,.107,.164,-8)
        muscle(.108,.235,.676,.059,.077,.134,-21)
        muscle(.073,.326,.732,.062,.087,.116,-4)
        limb(.105,[(.288,.024,.03,.291),(.327,.035,.044,.292),
             (.363,.031,.037,.29),(.427,.029,.036,.272),(.51,.036,.056,.245),
             (.584,.051,.074,.227),(.649,.061,.086,.245)])
        limb(.105,[(.037,.034,.044,.302),(.067,.029,.032,.283),
             (.098,.028,.032,.274),(.129,.021,.023,.274),(.236,.019,.023,.283),
             (.29,.024,.028,.289),(.316,.029,.037,.292),(.335,.029,.035,.29)])
    p.finish()
    remesh(p.obj,"Dromedary")
    mesh=p.obj.data
    uv=mesh.uv_layers.active or mesh.uv_layers.new(name="Coat")
    colors=mesh.color_attributes.new(name="Points",type='FLOAT_COLOR',domain='POINT')
    for v in mesh.vertices:
        x,y,z=v.co
        knee=.33 if y>0 else .355
        shade=(.62+.38*smooth(.063,.19,z))*(1-.35*max(0,-v.normal.z)**2)
        shade*=.61+.39*smooth(.018,.076,abs(z-knee))
        colors.data[v.index].color=tuple(shade*c for c in COAT.tint[:3])+(1.,)
    for poly in mesh.polygons:
        poly.use_smooth=True
        for i in poly.loop_indices:
            x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=((SKIN%4+.46+.625*y+.15*z+.16*abs(x))/4,
                           (SKIN//4+.098+.61*z+.18*y+.12*abs(x))/4)
    mesh.update()
    return p.obj


def influences(v):
    x,y,z=v
    side=1 if x>0 else -1
    neck=smooth(.212,.424,y)*smooth(.688,.933,z)
    if z>.84 or abs(y)<.11:
        return {"body":1-neck,"neck":neck}
    if y>0:
        joints=("body","shoulder","elbow","knee","fore_fetlock")
        levels=(.766,.578,.33,.10)
    else:
        joints=("body","hip","stifle","hock","hind_fetlock")
        levels=(.77,.556,.35,.103)
    blend=smooth(.11,.218,abs(y))*(1-smooth(.59,.78,z)) if y>0 else smooth(.11,.252,-y)
    for i,(center,span) in enumerate(zip(levels,(.125,.085,.044,.027))):
        if z>=center-span or i==3:
            f=smooth(center-span,center+span,z)
            weights={"body":1-blend}
            for k,w in [(joints[i],f),(joints[i+1],1-f)]:
                key=k if k=="body" else (k,side)
                weights[key]=weights.get(key,0.)+w*blend
            return {**{k:v*(1-neck) for k,v in weights.items()},"neck":neck}


def foot(p):
    # The foot spreads into a broad pad, with a pair of toenails at the front.
    x,y=p.pivot.xy
    p.loft(STONE,[(.001,.049,.066,x,y+.009),(.008,.054,.073,x,y+.009),
                   (.021,.053,.067,x,y+.006),(.036,.048,.053,x,y-.003)],28)
    p.loft(DARK,[(.025,.05,.056,x,y),(.042,.043,.045,x,y-.008),
                  (.061,.033,.034,x,y-.013),(.079,.026,.028,x,y-.019)],24)
    for s in (-1,1):
        p.ball(HORSE,(x+s*.024,y+.056,.026),(.021,.031,.017),(-17,0,-s*9))
        p.ball(HIDE,(x+s*.024,y+.079,.013),(.017,.01,.01))


def bind(j,bit):
    def rein(s):
        # Bow in both hands, reins hitched to either side of the pommel.
        return [(bit(s),{"poll":1}),
                ((s*.103,.534,1.088),{"poll":.78,"neck":.22}),
                ((s*.12,.431,1.021),{"poll":.35,"neck":.65}),
                ((s*.13,.311,.994),{"neck":.52,"body":.48}),
                ((s*.122,.222,1.005),{"neck":.18,"body":.82}),
                ((s*.09,.123,1.048),{"body":1})]
    bind_mount(j,"Camel",[(sculpt(),None),rein_mesh(rein)],influences)
