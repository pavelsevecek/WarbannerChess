"""The bishop's woven brocade, linen and orphreys. All three share one UV sheet."""
from math import cos, sin, pi
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
from forge import OUT, image_file, TAU
from soldier_motion import rotation


def paint():
    rng=np.random.default_rng(1138)
    n=1024
    row,col=np.mgrid[:n,:n]
    u=(col+.5)/n
    v=(row+.5)/n

    def noise(step):
        grid=rng.normal(0,1,(step+1,step+1))
        x,y=u*step,v*step
        i,j=x.astype(int),y.astype(int)
        a,b=x-i,y-j
        return ((grid[j,i]*(1-a)+grid[j,i+1]*a)*(1-b)+
                (grid[j+1,i]*(1-a)+grid[j+1,i+1]*a)*b)

    def ink(distance):
        return np.clip(.5-distance*105,0,1)

    def band(axis,where,width):
        return ink(abs(axis-where)-width)

    linen=(u>=.5)&(u<.75)
    stole=u>=.75
    # Paired vines in a staggered lattice of pomegranates and teardrop leaves.
    x,y=u*10,v*6
    b=y%1-.5
    a=abs((x+.5*(np.floor(y)%2))%1-.5)
    berry=np.hypot(a,b*1.22)
    vine=np.abs(a-.246+.185*np.cos(TAU*b))
    leaves=np.hypot((a-.245-.32*b)*2.2,(abs(b)-.155))
    motif=band(vine,0,.015)+band(berry,.121,.017)+ink(berry-.059)
    motif+=ink(leaves-.063)+ink(np.hypot(a-.28,b-.33)-.038)
    motif=np.clip(motif,0,1)
    # Embroidered lower guards with laid gold, cords and a narrow row of pearls.
    t=np.where(linen,v*7.,v*6.)
    stripe=np.maximum(band(t,.261,.022),band(t,.539,.022))
    twist=band(t,.40+.055*np.cos(TAU*24*u),.024)+band(t,.40-.055*np.cos(TAU*24*u),.024)
    beads=ink(np.hypot((u*24)%1-.5,(t-.40)*3)-.101)
    braid=np.clip(stripe+twist+beads,0,1)
    # Tall, interlocking quatrefoils and crosses on the stole. The same
    # selvedges appear on the edges of the skirt, where the cloth opens.
    d=np.abs((u-.875)*8)
    h=(v*5)%1-.5
    r=np.hypot(.36*d,h)
    lobes=.202+.041*np.cos(4*np.arctan2(h,.36*d))
    medallion=band(r-lobes,0,.017)
    cross=np.maximum(ink(np.maximum(.34*d-.025,abs(h)-.137)),
                     ink(np.maximum(.34*d-.107,abs(h+.018)-.024)))
    tips=ink(np.hypot(d*.36-.094,abs(h+.018))-.038)+ink(np.hypot(d*.36,abs(h)-.122)-.046)
    edge=band(d,.81,.038)+band(d,.694,.021)
    curl=band(d,.486+.116*np.cos(TAU*h*2),.029)
    pearls=ink(np.hypot(.36*d,abs(h)-.372)-.034)
    gilt=np.where(stole,np.clip(edge+curl+medallion+pearls,0,1),braid)
    accent=np.where(stole,np.clip(cross+tips+ink(d*-.9+.772),0,1),0.)
    ivory=np.where(stole,1.,linen.astype(float))
    warp=np.sin(TAU*(249*u+11*v))*np.sin(TAU*(346*v-29*u))
    nap=rng.normal(0,1,u.shape)
    age=noise(18)*.076+noise(92)*.046+nap*.037
    mud=np.maximum(0,.17-v+.044*noise(23))*np.maximum(.2,1.6+.65*noise(83))
    shade=1+age+.082*warp-mud*(~stole)
    shade+=np.where(stole,0,motif*np.where(linen,.047,.26))
    for name,base in [('light',[.85,.865,.865]),('dark',[.077,.175,.296])]:
        color=np.where(ivory[:,:,None]>0,[.822,.744,.582],base)
        thread=[.55,.348,.13] if name=='light' else base
        color+=accent[:,:,None]*(thread-np.array([.822,.744,.582]))
        # Tiny alternating highlights on the metallic couching thread.
        gold=np.array([.847,.646,.307])*(1+.15*np.sin(TAU*(u*123+v*192)))[:,:,None]
        color+=gilt[:,:,None]*(gold-color)
        image_file('brocade_'+name,color*shade[:,:,None])
    relief=.118*warp+.04*nap+.17*motif*(~stole)+.25*accent+.64*gilt
    dy,dx=np.gradient(relief)
    normal=np.stack([-dx,-dy,np.ones_like(dx)],-1)
    normal/=np.linalg.norm(normal,axis=2)[:,:,None]
    image_file('brocade_normal',.5+.5*normal,True)
    image_file('brocade_finish',np.stack([np.ones_like(u),.88-.49*gilt+.33*age,.67*gilt],2),True)


def material():
    mat=bpy.data.materials.new("Embroidered vestments")
    mat.use_nodes=True
    tree=mat.node_tree
    surface=tree.nodes.get("Principled BSDF")
    for i,kind in enumerate(("light","finish","normal")):
        tex=tree.nodes.new("ShaderNodeTexImage")
        tex.location=(-760,310-i*320)
        name="brocade_"+kind+".png"
        tex.image=bpy.data.images.load(str(OUT/name))
        tex.image.filepath="//../assets/"+name
        if i==0:
            tree.links.new(tex.outputs[0],surface.inputs['Base Color'])
        else:
            tex.image.colorspace_settings.name='Non-Color'
            node=tree.nodes.new("ShaderNodeSeparateColor" if i==1 else "ShaderNodeNormalMap")
            node.location=(-412,260-i*310)
            tree.links.new(tex.outputs[0],node.inputs['Color'])
            if i==1:
                tree.links.new(node.outputs[1],surface.inputs['Roughness'])
                tree.links.new(node.outputs[2],surface.inputs['Metallic'])
            else:
                tree.links.new(node.outputs[0],surface.inputs['Normal'])
    return mat


def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)



class Weave:
    """Thick panels with continuous longitudinal UVs, hem folds and skin weights."""
    def __init__(self):
        self.points=[]
        self.weights=[]
        self.faces=[]
        self.uv=[]
        self.coords=[]

    def grid(self,width,height,point,uv,weight,reverse=False,thickness=.0028):
        start=len(self.points)
        for j in range(height+1):
            for i in range(width+1):
                u,v=i/width,j/height
                pos=V(point(u,v))
                dx=V(point(min(1,u+.001),v))-V(point(max(0,u-.001),v))
                dy=V(point(u,min(1,v+.001)))-V(point(u,max(0,v-.001)))
                normal=dx.cross(dy).normalized()*(-1 if reverse else 1)
                self.points.extend([pos,pos-normal*thickness])
                self.coords.extend([uv(u,v)]*2)
                self.weights.extend([weight(u,v,pos)]*2)

        def quad(a,b,c,d):
            self.faces.append((d,c,b,a) if reverse else (a,b,c,d))
            self.uv.extend(self.coords[i] for i in self.faces[-1])
        step=(width+1)*2
        for j in range(height):
            for i in range(width):
                a=start+step*j+2*i
                b,c,d=a+2,a+2+step,a+step
                quad(a,b,c,d)
                quad(d+1,c+1,b+1,a+1)
                if i==0:
                    quad(a,d,d+1,a+1)
                if i==width-1:
                    quad(c,b,b+1,c+1)
                if j==0:
                    quad(b,a,a+1,b+1)
                if j==height-1:
                    quad(d,c,c+1,d+1)

    def finish(self,rig):
        mesh=bpy.data.meshes.new('Vestments')
        mesh.from_pydata(self.points,[],self.faces)
        mesh.update()
        mesh.uv_layers.new(name='Weave').data.foreach_set('uv',np.array(self.uv,dtype='f').ravel())
        mesh.polygons.foreach_set("use_smooth",[True]*len(mesh.polygons))
        mesh.materials.append(material())
        obj=bpy.data.objects.new("Vestments",mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent=rig
        groups={b.name:obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
        for i,weights in enumerate(self.weights):
            for key,w in weights.items():
                if w>.0001:
                    groups[key].add([i],w,'REPLACE')
        obj.modifiers.new('Tailored cloth','ARMATURE').object=rig


# Five rings per leg let the lower hem lag behind the knee as the leg swings.
HEIGHTS=(.55,.43,.302,.201,.124)


def anchor(j,s,z):
    h,k,a=[j[key,s].pivot for key in ('thigh','shin','foot')]
    start,end=(h,k) if z>=k.z else (k,a)
    return start.lerp(end,(start.z-z)/(start.z-end.z))


def row_name(s,k):
    return ('Left' if s<0 else 'Right')+'Fold'+str(k)


def hem_weights(s,z):
    for i,(a,b) in enumerate(zip(HEIGHTS,HEIGHTS[1:])):
        if z>=b or i==len(HEIGHTS)-2:
            t=min(1,max(0,(a-z)/(a-b)))
            weights={i:1-t,i+1:t}
            # Round the transition between panels at the knee using a
            # quadratic blend whose weights and first derivative agree.
            for center in (i,i+1):
                if center==0 or center==len(HEIGHTS)-1:
                    continue
                f=max(0.,.37-abs(i+t-center))**2/(4*.37)
                if f:
                    weights[center]-=2*f
                    for k in (center-1,center+1):
                        weights[k]=weights.get(k,0.)+f
            return {row_name(s,k):w for k,w in weights.items()}


def skirts(cloth,j,s,eastern=False):
    # Front and rear openings overlap at the girdle and flare toward the knee.
    # The linen layer wraps closer to the legs and is visible beneath the split.
    for under in [True,False]:
        length=.423 if under else .362
        def seam(u,t):
            down=smooth(.06,.95,t)
            opening=(.012 if under else .042)*down-.01
            a=pi*u
            lateral=sin(a)
            front=cos(a)
            z=.563-length*t
            z+=t*t*(.011*sin(5*a+.74*s)+.004*sin(13*a)+.014*front)
            if not under:
                z+=.042*t**3*abs(front)**6
            leg=anchor(j,s,z)
            fold=.49*sin(13*a+s*.53+t)+.38*cos(22*a+.9*t+s)+.26*sin(31*a-1.9*t)
            pleat=(.004+.01*t**.7)*fold
            room=smooth(.27,.63,t)
            w=.117+.024*smooth(0,.35,t)+.019*t+.012*room-(.017 if under else 0)
            depth=.091+.022*smooth(.01,.41,t)+.005*down+.016*room-(.017 if under else 0)
            # Leave the cloth fuller around the lateral knee fan.
            x=s*(opening+(w-opening+pleat)*lateral**(.85-.14*room))
            y=leg.y*smooth(.02,.43,t)+(depth+pleat)*front
            y+=.017*room*front*lateral
            if not under:
                y+=.006*front**5
            return V((x,y,z))

        def weights(u,t,pt):
            return hem_weights(s,pt.z)
        def uv(u,t):
            return ((.507+.236*u if under else .006+.488*u),.992-.989*t)
        cloth.grid(54,22,seam,uv,weights,s<0)
        if under:
            continue

        # A narrow edge binding carries down the two openings.
        for start in (0.,.971):
            def border(u,t):
                v=start+.029*u
                q=seam(v,t)
                q.y+=.0025*cos(pi*v)
                return q
            cloth.grid(4,22,border,lambda u,t:(.506+.013*u,.98-.973*t),weights,s<0,.0016)

        # Wide orphreys descend from the stole. Map them directly to the
        # pleats so the embroidery and ground fabric always bend together.
        for rear in [False,True]:
            def band(u,t):
                a=.081-.034*t
                v=.018+u*a
                q=seam(1-v if rear else v,t*.982)
                q.y+=(-1 if rear else 1)*.0046
                return q
            # Use just the braided selvedge for the vizier's coat.
            width=.062 if eastern else .246
            cloth.grid(9,22,band,lambda u,t:(.752+width*u,.799-.795*t),weights,(s<0)!=rear)


def stole(cloth,s):
    """Twin shoulder bands follow the breastplate down to the belt."""
    for back in [-1,1]:
        knots=[(.826,.069,.003),(.817,.069,.046),(.787,.063,.077),(.755,.061,.087),
               (.715,.058,.088),(.676,.055,.086),(.628,.049,.081),(.576,.043,.088),
               (.551,.041,.092)]
        def point(u,t):
            a=t*(len(knots)-1)
            i=min(len(knots)-2,int(a))
            z,x,y=V(knots[i]).lerp(V(knots[i+1]),a-i)
            d=(u-.5)*(.043+.004*t)
            y+=.009-.43*d+.0016*sin(12*u+2*t)
            if back<0:
                y-=.003*sin(pi*t)
            return (s*(x+d),back*y,z+.002*cos(7*u))
        def weights(u,t,pt):
            w=smooth(.555,.675,pt.z)
            return {'Breast':w,'Girdle':1-w}
        cloth.grid(12,24,point,lambda u,t:(.752+.246*u,.797-.592*t),weights,back*s<0)

def pose(j,action,t):
    def angles(key):
        return rotation(j[key].clips[action][t][1])
    center=j["hips"].pivot+V(j["hips"].clips[action][t][2])
    pelvis=angles('hips')
    transforms={'Girdle':(center,pelvis),
                'Breast':(center+pelvis@j['chest'].origin,pelvis@angles('chest'))}
    for s in (-1,1):
        thigh=pelvis@angles(('thigh',s))
        shin=thigh@angles(('shin',s))
        hip=center+pelvis@j['thigh',s].origin
        knee=hip+thigh@j['shin',s].origin
        for k,z in enumerate(HEIGHTS):
            v=anchor(j,s,z)
            below=z<.29
            if below:
                point=knee+shin@(v-j['shin',s].pivot)
            else:
                point=hip+thigh@(v-j['thigh',s].pivot)
            # Let the folds turn more gradually than the armor underneath.
            rot=pelvis.slerp(thigh,smooth(.55,.33,z)*.85)
            rot=rot.slerp(shin,.82*smooth(.34,.14,z))
            point=point.lerp(center+pelvis@(v-j['hips'].pivot),1-smooth(.55,.437,z))
            # Keep the coat hanging from the waist. Only a fraction of knee
            # lift and foot rotation should reach the skirt on the swing leg.
            stand=1.-smooth(8,21,t) if action=='die' else 1.
            if k and stand:
                drop=center+pelvis@(v-j['hips'].pivot)
                flex=smooth(.55,.27,z)
                follow=1. if k<=2 else .88
                lag=drop.lerp(point,follow)
                lag.z=drop.z+(.72 if k==2 else .37)*(point.z-drop.z)
                lag.x=drop.x+.92*(point.x-drop.x)
                if k>=2:
                    # Tension draws the hem on a slant from knee to ankle.
                    toe=knee+shin@j['foot',s].origin
                    fraction=(z-.124)/.178
                    slope=toe.y+(.28+.63*fraction)*(knee.y-toe.y)
                    lag.y+=(.13 if k==2 else .42)*(slope-point.y)
                    lag.z=max(.072,lag.z)
                hang=pelvis.slerp(thigh,.34*flex).slerp(shin,.18*flex)
                if action=='kneel':
                    settle=smooth(12,34,t)
                    if s<0:
                        # Drape over the raised thigh and down the front shin.
                        lag.z+=(point.z-lag.z+(.016 if k<=2 else 0))*settle
                        hang=hang.slerp(pelvis.slerp(thigh,(0,.48,.37,.12,0)[k]),settle)
                    elif k>=2:
                        # The other half gathers over the grounded knee.
                        lag.z+=.039*settle
                        lag.x+=.021*settle
                point=point.lerp(lag,stand)
                rot=rot.slerp(hang,stand)
            if k>1:
                # The loose ends trail behind a step. Leave a small clearance
                # below each moving knee and flare outward on the downswing.
                along=(.55-z)/.426
                wave=0.
                if action=='walk':
                    phase=TAU*t/30
                    wave=sin(phase-.64*k+s*.9)
                    point.y+=(-.004+.009*wave)*along**2
                    point.z+=.014*abs(wave)*along**2
                elif action in ('idle','kneel'):
                    wave=sin(TAU*t/120-.46*k+s*.67)*.32
                    if action=='kneel':
                        wave*=1-smooth(0,14,t)
                    point.y+=.018*wave*along
                elif action=='attack':
                    wave=sin(pi*t/42)*sin(TAU*t/21-.35*k)
                    point.y+=.012*wave*along
                    if s<0:
                        # The leading knee lifts the brocade on the first step.
                        lift=smooth(5,10,t)*(1-smooth(10,15,t))
                        point.x-=.011*lift
                        point.y+=.015*lift
                if action=="die":
                    # As the knees turn out, the lower folds fan over the
                    # outside of the bent shin before settling on the field.
                    point.x+=s*.027*along*smooth(11,19,t)
                    if s>0:
                        throw=smooth(9,14,t)*(1-.68*smooth(19,26,t))
                        point+=V((.034,-.042,0))*along*throw
                    point.z=max(point.z,.091+.016*smooth(.16,.35,z))
                else:
                    point.x+=s*.007*wave*along
            transforms[row_name(s,k)]=point,rot
    return transforms


def bind(j,eastern=False):
    cloth=Weave()
    pivots={'Girdle':j['hips'].pivot,'Breast':j['chest'].pivot}
    for s in (-1,1):
        skirts(cloth,j,s,eastern)
        if not eastern:
            stole(cloth,s)
        for k,z in enumerate(HEIGHTS):
            pivots[row_name(s,k)]=anchor(j,s,z)

    data=bpy.data.armatures.new('Drapery')
    rig=bpy.data.objects.new('Drapery',data)
    bpy.context.collection.objects.link(rig)
    rig.parent=j["hips"].obj.parent
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for label,pivot in pivots.items():
        bone=data.edit_bones.new(label)
        bone.head=pivot
        bone.tail=pivot+V((0,.035,0))
    bpy.ops.object.mode_set(mode='OBJECT')
    cloth.finish(rig)
    # The beads and cord drape over the advancing leg with the cloth.
    rosary=j["rosary"].obj
    rosary.parent=rig
    groups={b.name:rosary.vertex_groups.new(name=b.name) for b in data.bones}
    for v in rosary.data.vertices:
        for key,weight in hem_weights(1,v.co.z).items():
            groups[key].add([v.index],weight,"REPLACE")
    rosary.modifiers.new("Rosary","ARMATURE").object=rig

    for action,frames in j['hips'].clips.items():
        previous={}
        for t,*_ in frames:
            for key,(center,rot) in pose(j,action,t).items():
                bone=rig.pose.bones[key]
                if key in previous and previous[key].dot(rot)<0:
                    rot.negate()
                previous[key]=rot
                bone.location=center-pivots[key]
                bone.rotation_quaternion=rot
                bone.keyframe_insert("location",frame=t)
                bone.keyframe_insert("rotation_quaternion",frame=t)
        anim=rig.animation_data
        curves=anim.action
        curves.name="Vestments_"+action
        slot=anim.action_slot
        anim.action=None
        track=anim.nla_tracks.new()
        track.name=action
        strip=track.strips.new(action,0,curves)
        strip.action_slot=slot
        strip.extrapolation='NOTHING'
        track.mute=True
        for bone in rig.pose.bones:
            bone.matrix_basis=Matrix.Identity(4)
    rig.select_set(False)


