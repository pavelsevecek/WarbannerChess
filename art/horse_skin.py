"""Continuous, weighted horse anatomy for the mounted knight.
The temporary sculpt is fused in Blender. Only the retopologized surface and
its deform bones are saved. Angles are baked from the same samples as the tack.
"""
from math import sin, cos, pi, radians
import bpy
import forge
from forge import Part, V, SKIN, HIDE, TAU, Euler
from mathutils import Matrix

# Cross-sections of the rib cage. Station, half width, bottom, spine.
BARREL=[
    (-.523,.022,.676,.74),(-.511,.07,.613,.783),(-.475,.121,.546,.832),
    (-.423,.148,.514,.864),(-.357,.159,.521,.876),(-.297,.156,.552,.87),
    (-.222,.149,.536,.852),(-.145,.155,.493,.842),(-.05,.17,.461,.838),
    (.029,.173,.449,.846),(.108,.168,.452,.875),(.17,.156,.464,.897),
    (.235,.148,.476,.90),(.309,.142,.494,.865),(.366,.122,.518,.806),
    (.408,.09,.555,.738),(.427,.056,.59,.701),(.431,.015,.619,.659)]
# Z, width, half depth, center along Y.
NECK=[(.593,.097,.085,.263),(.695,.139,.149,.256),(.777,.138,.165,.241),
      (.839,.126,.156,.242),(.897,.111,.142,.266),(.961,.097,.126,.302),
      (1.021,.087,.109,.343),(1.072,.079,.092,.39),(1.10,.065,.071,.414),
      (1.117,.033,.045,.424)]


def musculature():
    p=Part("Sculpt")
    cage=[]
    for y,w,bot,top in BARREL:
        row=[]
        for i in range(40):
            a=TAU*i/40
            # Slight ridge above the rib cage. The belly is broader than the back.
            u=-sin(a)
            f=(1-.113*u)*(1-.068*u*u)
            row.append((w*cos(a)*f,y,(bot+top)/2+u*(top-bot)*.5))
        cage.append(row)
    p.rings(cage,SKIN)
    p.loft(SKIN,[(z,w,d,0,y) for z,w,d,y in NECK],32)
    # The stifle projects forwards, while the hocks sit behind the thigh.
    for s in (-1,1):
        def muscle(x,y,z,rx,ry,rz,a=0):
            p.ball(SKIN,(x*s,y,z),(rx,ry,rz),(a,0,0),24,15)

        def leg(x,profile):
            p.loft(SKIN,[(z,w,d,x*s,y) for z,w,d,y in profile],20)

        muscle(.081,-.385,.676,.095,.146,.176,3)
        muscle(.112,-.344,.633,.075,.108,.163,18)
        muscle(.112,-.277,.572,.067,.082,.134,30)
        muscle(.096,-.393,.596,.067,.089,.158,18)
        leg(.109,[(.251,.025,.029,-.407),(.286,.037,.057,-.406),
             (.326,.037,.048,-.384),(.411,.052,.071,-.33),
             (.482,.065,.095,-.294),(.539,.076,.117,-.304),(.634,.059,.106,-.336)])
        # Hamstring and point of hock, tendon, cannon and pastern.
        muscle(.112,-.384,.413,.032,.04,.15,-17)
        muscle(.11,-.434,.297,.028,.028,.042,20)
        leg(.11,[(.034,.029,.03,-.372),(.068,.028,.032,-.393),(.094,.03,.033,-.406),
            (.118,.026,.03,-.41),(.153,.021,.026,-.412),(.232,.021,.029,-.408),
            (.278,.028,.04,-.402),(.321,.03,.036,-.393)])

        # Paired pectorals and the oblique plane of the scapula.
        muscle(.068,.332,.627,.079,.09,.127,10)
        muscle(.105,.252,.703,.064,.102,.165,21)
        muscle(.116,.252,.619,.053,.072,.129,-24)
        muscle(.099,.210,.583,.058,.082,.116,-5)
        muscle(.06,.331,.801,.047,.052,.157,-13)
        leg(.106,[(.249,.025,.031,.295),(.286,.032,.039,.299),
            (.335,.026,.036,.294),(.392,.036,.044,.269),
            (.45,.048,.067,.247),(.51,.055,.075,.227),(.556,.063,.086,.227)])
        muscle(.105,.208,.452,.032,.038,.094,22)
        leg(.108,[(.036,.029,.029,.314),(.066,.026,.031,.3),
            (.091,.03,.034,.281),(.112,.029,.032,.279),(.146,.021,.026,.282),
            (.226,.022,.027,.293),(.266,.026,.033,.296),(.293,.031,.038,.30)])
    p.finish()
    return p.obj


def apply_modifier(obj,kind,**settings):
    modifier=obj.modifiers.new(kind,kind)
    for key,val in settings.items():
        setattr(modifier,key,val)
    bpy.ops.object.modifier_apply(modifier=modifier.name)


def remesh(obj,name):
    """Fuse a mount's overlapping muscles into a single deformable coat."""
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    obj.data.remesh_voxel_size=.005
    obj.data.use_remesh_preserve_volume=True
    bpy.ops.object.voxel_remesh()
    apply_modifier(obj,'SMOOTH',iterations=10,factor=.68)
    count=sum(len(p.vertices)-2 for p in obj.data.polygons)
    apply_modifier(obj,'DECIMATE',ratio=min(1.,25500/count),use_collapse_triangulate=True)
    obj.name=obj.data.name=name
    mesh=obj.data
    mesh.materials.clear()
    mesh.materials.append(forge.material)
    obj.select_set(False)


def fuse():
    horse=musculature()
    remesh(horse,"Charger")
    mesh=horse.data
    uv=mesh.uv_layers.active or mesh.uv_layers.new(name="Coat")
    colors=mesh.color_attributes.new(name="Points",type='FLOAT_COLOR',domain='POINT')
    for vert in mesh.vertices:
        x,y,z=vert.co
        sock=smooth(.148,.395,z+.016*sin(y*99+x*51))
        f=(.34+.66*sock)*(.91+.09*smooth(.48,.59,z))
        f*=1.-.38*max(0,-vert.normal.z)**3
        colors.data[vert.index].color=(f,f,f,1)
    for poly in mesh.polygons:
        poly.use_smooth=True
        # A continuous side projection follows the grain of the short hair.
        # Mixing X into both coordinates protects the top and front silhouette.
        for i in poly.loop_indices:
            x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
            u=.502+.813*y+.481*abs(x)
            v=.035+.795*z+.238*abs(x)
            uv.data[i].uv=((SKIN%4+u)/4,(SKIN//4+v)/4)
    mesh.update()
    return horse


def smooth(low,high,value):
    t=min(1,max(0,(value-low)/(high-low)))
    return t*t*(3-2*t)


def influences(v):
    x,y,z=v
    side=1 if x>0 else -1
    neck=smooth(.712,.957,z+.72*(y-.18))*smooth(.588,.812,z)*smooth(.07,.24,y)
    # Anchor the pectorals under the breastplate. A rotated shoulder blade
    # moves the leg and the loose skin on the flank, leaving the sternum still.
    if y>0:
        neck*=smooth(.735,.86,z)
    if abs(y)<.115 or z>.832:
        return {"body":1.-neck,"neck":neck}
    front=y>0
    root="shoulder" if front else "hip"
    levels=[(.788,"body"),(.579,root),(.452,"elbow" if front else "stifle"),
            (.235,"knee" if front else "hock"),(.065,"fore_fetlock" if front else "hind_fetlock")]
    # Fade the big muscles into the barrel, but leave the distal bones firm.
    for idx,(a,b) in enumerate(zip(levels,levels[1:])):
        if z>b[0] or idx==len(levels)-2:
            half=[.13,.083,.048,.028][idx]
            center=[.68,.51,.285,.101][idx]
            weight=smooth(center-half,center+half,z)
            mask=smooth(.115,.245,abs(y)) if z>.46 else 1.
            if front:
                mask*=1-smooth(.495,.639,z+.16*(y-.27))
            first="body" if idx==0 else (a[1],side)
            weights={first:mask*weight,(b[1],side):mask*(1-weight)}
            weights["body"]=weights.get("body",0.)+1.-mask
            return {**{k:v*(1-neck) for k,v in weights.items()}, "neck":neck}


def straps(coat):
    """Fit the breeching and girth to the final sculpt and deform with its skin."""
    from mathutils.bvhtree import BVHTree
    from soldier import SoldierPart, tube, stud
    p=SoldierPart("Saddle_leathers")
    mesh=coat.data
    surface=BVHTree.FromPolygons([v.co for v in mesh.vertices],
                                 [poly.vertices[:] for poly in mesh.polygons])
    # Cast inward at each sample, preserving the shallow groove below the tail.
    for axis,width,center in [('y',.022,-.358),('z',.047,.656)]:
        rows=[]
        for d in [-.5,.5]:
            row=[]
            for i in range(45):
                a=pi*(i/44-.5)
                if axis=='y':
                    radial=V((sin(a),-cos(a),0))
                    mid=V((0,center,.674+.046*sin(a)**4+width*d))
                else:
                    radial=V((sin(a),0,-cos(a)))
                    mid=V((0,-.01+width*d,center))
                pt,normal,_,_=surface.ray_cast(mid+radial*.35,-radial)
                row.append(pt+normal*.006)
            rows.append(row if axis=='y' else row[::-1])
        p.rings([row+[pt-V((0,0,-.003) if axis=='z' else (0,-.003,0))
                      for pt in reversed(row)] for row in rows],HIDE)
        for row in rows:
            tube(p,HIDE,row,.0023)
        if axis=='y':
            for i in (4,8,12,16,28,32,36,40):
                stud(p,rows[0][i].lerp(rows[1][i],.5),.0036)
    p.finish()
    return p.obj


def reins():
    def stations_for(s):
        hand=("hand",-1)
        stations=[((s*.064,.602,.914),{"poll":1}),
                  ((s*.085,.534,.891),{"poll":.78,"neck":.22}),
                  ((s*.115,.455,.878),{"poll":.42,"neck":.58}),
                  ((s*.135,.371,.885),{"poll":.18,"neck":.82}),
                  ((s*.144,.271,.921),{"neck":.85,hand:.15}),
                  ((s*.118,.17,.973),{"neck":.55,hand:.45})]
        if s>0:
            stations.extend([((.073,.134,1.008),{"neck":.29,hand:.71}),
                             ((-.014,.115,1.03),{"neck":.12,hand:.88})])
        stations.append(((-.162,.109,1.044),{hand:1.}))
        return stations
    return rein_mesh(stations_for)


def rein_mesh(stations_for):
    # Deform the leather along a slack arc between the bit and its anchor.
    from soldier import SoldierPart, tube
    p=SoldierPart("Reins")
    weights=[]
    for s in (-1,1):
        stations=stations_for(s)
        # Interpolate both curve and weights on a quadratic B-spline.
        path=[]
        chain=[stations[0],*stations,stations[-1]]
        for i in range(len(stations)):
            for t in (0.,.25,.5,.75):
                mix={}
                point=V()
                for (at,joints),amt in zip(chain[i:i+3],(.5*(1-t)**2,.5+t-t*t,.5*t*t)):
                    point+=V(at)*amt
                    for name,w in joints.items():
                        mix[name]=mix.get(name,0)+w*amt
                weights.extend([mix]*8)
                path.append(point)
        tube(p,HIDE,path,.0041,8)
    p.finish()
    return p.obj,weights


def bind(j):
    obj=fuse()
    bind_mount(j,"Equine",[(obj,None),(straps(obj),None),reins()],influences)


def bind_mount(j,label,surfaces,weights_for):
    """Bake coat and tack from the same joint samples as the rigid pieces."""
    arm=bpy.data.armatures.new(label)
    rig=bpy.data.objects.new(label,arm)
    bpy.context.collection.objects.link(rig)
    parent=j["body"].obj.parent
    rig.parent=parent
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    names={}
    parents={"body":None,"neck":"body","poll":"neck"}
    if "seat" in j:
        parents.update({"seat":"body","chest":"seat",("upper",-1):"chest",
                        ("fore",-1):("upper",-1),("hand",-1):("fore",-1)})
    for s in (-1,1):
        for segment in (("shoulder","elbow","knee","fore_fetlock"),("hip","stifle","hock","hind_fetlock")):
            last="body"
            for key in segment:
                parents[key,s]=last
                last=key,s
    bpy.ops.object.mode_set(mode='EDIT')
    for key,previous in parents.items():
        bone=arm.edit_bones.new("Flex_"+j[key].obj.name)
        names[key]=bone.name
        bone.head=j[key].pivot
        bone.tail=bone.head+V((0,.052,0))
        if previous is not None:
            bone.parent=arm.edit_bones[names[previous]]
    bpy.ops.object.mode_set(mode='OBJECT')
    for surface,influence in surfaces:
        surface.parent=rig
        if influence is None:
            influence=[weights_for(v.co) for v in surface.data.vertices]
        groups={key:surface.vertex_groups.new(name=name) for key,name in names.items()}
        for i,vertex in enumerate(influence):
            for key,weight in vertex.items():
                if weight>0.00001:
                    groups[key].add([i],weight,'REPLACE')
        surface.modifiers.new("Skin","ARMATURE").object=rig
    for name in j["body"].clips:
        for key,bone_name in names.items():
            bone=rig.pose.bones[bone_name]
            bone.rotation_mode='XYZ'
            for frame,angles,*offset in j[key].clips.get(name,[]):
                bone.location=V(offset[0]) if offset else V((0,0,0))
                bone.rotation_euler=Euler(tuple(map(radians,angles)))
                bone.keyframe_insert("location",frame=frame)
                bone.keyframe_insert("rotation_euler",frame=frame)
        anim=rig.animation_data
        action=anim.action
        action.name=label+"_"+name
        slot=anim.action_slot
        anim.action=None
        track=anim.nla_tracks.new()
        track.name=name
        strip=track.strips.new(name,0,action)
        strip.action_slot=slot
        strip.extrapolation='NOTHING'
        track.mute=True
        for bone in rig.pose.bones:
            bone.matrix_basis=Matrix.Identity(4)
    rig.select_set(False)
    print(label,"skin triangles:",len(surfaces[0][0].data.polygons))

