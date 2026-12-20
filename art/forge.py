"""Geometry, hand-painted palettes and procedural surface work for Blender 5."""
from pathlib import Path
from math import pi, cos, sin, radians, atan2, sqrt
import bpy
import numpy as np
from mathutils import Vector, Euler, Matrix

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
ART = ROOT / "art"
TAU = 2*pi
V = Vector
STONE, JADE, WOOD, FELT, PLATE, TRIM, CLOTH, HIDE, PLUME, IRON, VOID, SILVER, HORSE, SKIN, GEM, GOLD = range(16)
N = 512


def field(h, w=None):
    """Periodic eased value noise. One octave with independent warp axes."""
    if w is None:
        w = h
    lattice = rng.normal(0, 1, (h, w))
    def coords(count):
        t = np.arange(N)*count/N
        a = t.astype(int)
        u = t-a
        return a, (a+1) % count, u*u*(3-2*u)
    a, b, u = coords(w)
    plane = lattice[:, a]*(1-u) + lattice[:, b]*u
    c, d, v = coords(h)
    return plane[c]*(1-v[:, None]) + plane[d]*v[:, None]


def image_file(name, data, linear=False):
    h, w = data.shape[:2]
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    if linear:
        img.colorspace_settings.name = 'Non-Color'
    pixels = np.ones((h,w,4), dtype='f')
    pixels[:,:,:3] = np.clip(data, 0, 1)
    img.pixels.foreach_set(pixels.ravel())
    img.filepath_raw = str(OUT / (name + ".png"))
    img.file_format = 'PNG'
    img.save()


def paint():
    global rng
    rng = np.random.default_rng(1864)
    light = ['8e8777','687936','604027','b49f59',
             'd6cfc1','b88b49','e2e3df','40281e',
             'bdc3c7','504b44','191816','b0b3ae',
             'a07856','ad6951','dce9f1','bd924e']
    dark = light.copy()
    dark[4:9] = ['38404c','889196','193654','261c22','29507c']
    dark[12:15] = ['402d25','955543','497683']
    rough = [.88,.91,.62,.93, .38,.35,.89,.68, .76,.46,.67,.33, .74,.65,.27,.36]
    metal = [0,0,0,0, .64,.7,0,.04, 0,.69,.1,.81, 0,0,.36,.71]
    ivory, obsidian, orm = [np.empty((N*4,N*4,3),dtype='f') for _ in range(3)]
    y,x = np.mgrid[0:N,0:N]/N
    for i in range(16):
        grain = field(N)
        cloud = sum(field(2**j)*.74**(j-2) for j in range(2,9))
        tint = np.zeros((N,N,3))
        if i in [STONE, JADE]:
            wave = 2*x + 1.7*y + .34*cloud + field(3)
            lode = np.abs(np.sin(wave*2.9))
            veins = np.exp(-lode*38) + .28*np.exp(-lode*5)
            fine = np.exp(-np.abs(np.sin((wave + field(5)*.16)*7))*30)
            shade = (.030 if i==STONE else .086)*cloud + .023*grain
            shade += (-.14 if i==STONE else .34)*(veins + fine*.3)
            tint[:] = (veins*.044)[:,:,None] * [1,.38,-.24]
        elif i == WOOD:
            phase = y*98 + 2*field(4,2) + .48*field(30,5) + field(170,4)*.27
            shade = (.058*np.sin(TAU*phase) + .062*field(200,7) + .042*grain
                     + .14*field(28,3) + .053*cloud)
        elif i in [FELT,CLOTH,PLUME]:
            threads = np.sin(x*TAU*180)*np.cos(y*TAU*180)
            shade = .06*cloud + .081*grain + .1*threads
            if i==FELT:
                shade += .17*field(10)
        else:
            scratches = np.maximum(field(370,7)-1.45,0)
            shade = .078*cloud + .064*grain - .20*scratches
            wear = np.maximum(field(11)*.8 + field(81)*.45 + grain*.25 - .92,0)
            shade -= .32*wear
            tint[:] = wear[:,:,None]*[.014,-.023,-.061]
            if i == IRON:
                shade += .17*np.sin(x*TAU*51+np.sin(y*TAU*60)*2.1)
            if i in [TRIM, GOLD, IRON]:
                shade -= .13*np.maximum(cloud-1.1,0)
        tile = np.s_[(i//4)*N:(i//4+1)*N,(i%4)*N:(i%4+1)*N]
        for img, palette in [(ivory,light),(obsidian,dark)]:
            base = np.array(list(bytes.fromhex(palette[i])))/255.
            img[tile] = base*(1+shade[:,:,None])+tint
        orm[tile] = np.stack([np.ones_like(x), rough[i] - .31*shade + .024*grain,
                              metal[i]+.018*cloud],axis=-1)
    image_file("ivory",ivory)
    image_file("obsidian",obsidian)
    image_file("finish",orm,True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    bpy.context.scene.frame_end = 90
    bpy.context.preferences.filepaths.save_version = 0
    global material
    material = bpy.data.materials.new("Ivory • enamel & gilt")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    link = material.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    for name, y in [('ivory',340),('finish',-40)]:
        tex = nodes.new('ShaderNodeTexImage')
        tex.location = (-750,y)
        tex.image = bpy.data.images.load(str(OUT / (name+'.png')))
        if y > 0:
            link(tex.outputs[0], bs.inputs['Base Color'])
        else:
            tex.image.colorspace_settings.name = 'Non-Color'
            sep = nodes.new("ShaderNodeSeparateColor")
            sep.location = (-405, y)
            link(tex.outputs[0], sep.inputs[0])
            link(sep.outputs[1], bs.inputs['Roughness'])
            link(sep.outputs[2], bs.inputs['Metallic'])
        tex.image.filepath = "//../assets/" + name + ".png"


def export(name):
    from army import ARCHERS
    scene = bpy.context.scene
    scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(ART/(name+".blend")), relative_remap=False)
    # Maps are shared between all the runtime meshes. Godot applies the chosen livery.
    scenery = name in ("board", "landscapes")
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+".glb")), export_format='GLB',
        export_animations=not scenery, export_animation_mode='NLA_TRACKS',
        export_frame_step=1, export_force_sampling=True, export_image_format='NONE',
        export_vertex_color='ACTIVE' if name.endswith('knight') or name=="night_gear" or scenery or name.startswith(('egyptians_','celts_')) else 'MATERIAL',
        # The bowstring has constant, non-rest transforms in some clips.
        export_optimize_animation_keep_anim_object=(name=="egyptians_knight" or
            name.endswith("_bishop") and name.partition("_")[0] in ARCHERS),
        export_materials='EXPORT', export_optimize_animation_size=True, export_yup=True)


def bind_layers(label,j,samples,pivots,layers,pose):
    """Skin flowing meshes in root space and sample the same clips as the body."""
    data=bpy.data.armatures.new(label)
    rig=bpy.data.objects.new(label,data)
    bpy.context.collection.objects.link(rig)
    rig.parent=j['hips'].obj.parent
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,point in pivots.items():
        bone=data.edit_bones.new(name)
        bone.head=point
        bone.tail=point+V((0,.023,0))
    bpy.ops.object.mode_set(mode='OBJECT')
    for part,weights in layers.items():
        obj=j[part].obj
        obj.parent=rig
        groups={k:obj.vertex_groups.new(name=k) for k in pivots}
        for v in obj.data.vertices:
            for k,w in weights(v.co):
                groups[k].add([v.index],w,'REPLACE')
        obj.modifiers.new('Flow','ARMATURE').object=rig
    for action,frames in samples.items():
        last={}
        for t,(angles,offsets) in enumerate(frames):
            for k,(pt,q) in pose(j,action,t,angles,offsets).items():
                bone=rig.pose.bones[k]
                if k in last and q.dot(last[k])<0:
                    q=-q
                last[k]=q
                bone.location=pt-pivots[k]
                bone.rotation_quaternion=q
                bone.keyframe_insert('location',frame=t)
                bone.keyframe_insert('rotation_quaternion',frame=t)
        anim=rig.animation_data
        curves=anim.action
        curves.name=label+'_'+action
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


class Part:
    """Batch surfaces around one anatomical pivot. Points are authored in rest space."""
    def __init__(self, name, pivot=(0,0,0), parent=None):
        self.pivot = V(pivot)
        self.verts, self.faces, self.uvs, self.smooth = [], [], [], []
        self.inlays=[]
        self.mesh = None if name == "Root" or name.startswith("Joint_") else bpy.data.meshes.new(name)
        self.obj = bpy.data.objects.new(name,self.mesh)
        bpy.context.collection.objects.link(self.obj)
        if parent:
            self.obj.parent = parent.obj
        self.origin = self.pivot - (parent.pivot if parent else V((0,0,0)))
        self.obj.location = self.origin

    def finish(self):
        mesh = self.mesh
        if mesh is None:
            self.obj.empty_display_size=.1
            return
        mesh.from_pydata([v-self.pivot for v in self.verts],[],self.faces)
        mesh.update()
        mesh.materials.append(material)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        uv = mesh.uv_layers.new(name="Atlas")
        uv.data.foreach_set('uv',np.array(self.uvs,dtype='f').ravel())
        if self.inlays:
            colors=np.ones((len(self.uvs),4),dtype='f')
            for start,end,tint in self.inlays:
                colors[start:end]=tint
            layer=mesh.color_attributes.new(name="Inlay",type='FLOAT_COLOR',domain='CORNER')
            layer.data.foreach_set("color",colors.ravel())
        mesh.update()

    def face(self, inds, mat, smooth=False, planar=None):
        verts = [self.verts[i] for i in inds]
        if hasattr(mat,"tint"):
            self.inlays.append((len(self.uvs),len(self.uvs)+len(inds),mat.tint))
        if planar:
            uv = [planar(v) for v in verts]
        else:
            a,b,c = verts[:3]
            n = (b-a).cross(c-a)
            ix, iy = [(1,2),(0,2),(0,1)][max(range(3),key=lambda j: abs(n[j]))]
            scale = .72 if mat!=WOOD else 1.
            uv = [(v[ix]*scale+.5,v[iy]*scale+.5) for v in verts]
            dx = .5 - sum(t[0] for t in uv)/len(uv)
            dy = .5 - sum(t[1] for t in uv)/len(uv)
            # Preserve continuity for adjacent faces inside the central atlas region.
            if all(.02 < u < .98 for t in uv for u in t):
                dx=dy=0
            uv = [(a+dx,b+dy) for a,b in uv]
        self.uvs.extend([((mat%4 + min(.985,max(.015,u)))/4,
                          (mat//4 + min(.985,max(.015,v)))/4) for u,v in uv])
        self.faces.append(inds)
        self.smooth.append(smooth)

    def rings(self, rows, mat, smooth=True, caps=True, planar=None):
        n = len(rows[0])
        idx = len(self.verts)
        self.verts.extend(V(p) for row in rows for p in row)
        if caps:
            self.face(list(range(idx+n-1,idx-1,-1)), mat, False, planar)
        for j in range(len(rows)-1):
            for k in range(n):
                a = idx+k
                b = idx+(k+1)%n
                self.face([a,b,b+n,a+n], mat, smooth, planar)
            idx += n
        if caps:
            self.face(list(range(idx,idx+n)),mat,False,planar)

    def loft(self, mat, profile, n=20, flutes=0, depth=.0, smooth=True, phase=0):
        # (z, x radius, y radius, [x center, y center])
        rows=[]
        for z,rx,ry,*ctr in profile:
            x,y = ctr or (0,0)
            ring=[]
            for i in range(n):
                t = TAU*i/n+phase
                f = 1+depth*cos(flutes*t)
                ring.append((x+rx*cos(t)*f,y+ry*sin(t)*f,z))
            rows.append(ring)
        self.rings(rows,mat,smooth)

    def ball(self,mat, center, radii, rot=(0,0,0), n=14,m=9):
        matrix = Euler(tuple(radians(a) for a in rot)).to_matrix()
        x,y,z = radii
        rows=[]
        for k in range(m+1):
            a = (k/m-.5)*(pi-.018)
            rows.append([V(center)+matrix@V((x*cos(a)*cos(TAU*i/n),y*cos(a)*sin(TAU*i/n),z*sin(a))) for i in range(n)])
        self.rings(rows,mat)

    def box(self,mat,center,dims, bevel=0, rot=(0,0,0), planar=None):
        matrix = Euler(tuple(radians(a) for a in rot)).to_matrix()
        x,y,z = [d/2 for d in dims]
        b = min(bevel,x*.95,y*.95,z*.95)
        rows=[]
        for dz,shrink in ([(-z,b),(-z+b,0),(z-b,0),(z,b)] if b else [(-z,0),(z,0)]):
            a,c = x-shrink,y-shrink
            d = b*.37 if shrink else b
            pts = [(a,-c+d),(a,c-d),(a-d,c),(-a+d,c),(-a,c-d),(-a,-c+d),(-a+d,-c),(a-d,-c)]
            if not b:
                pts=pts[::2]
            rows.append([V(center)+matrix@V((u,v,dz)) for u,v in pts])
        self.rings(rows,mat,False,True,planar)

    def rod(self,mat,start,end,r,r2=None,n=12,smooth=True):
        a,b=V(start),V(end)
        axis=(b-a).normalized()
        u=axis.orthogonal().normalized()
        v=axis.cross(u)
        circle=[u*cos(TAU*i/n)+v*sin(TAU*i/n) for i in range(n)]
        self.rings([[p+vec*rad for vec in circle] for p,rad in [(a,r),(b,r if r2 is None else r2)]], mat,smooth)

    def path(self,mat,points,r,n=8):
        for a,b in zip(points,points[1:]):
            self.rod(mat,a,b,r,n=n)
        for p in points[1:-1]:
            self.ball(mat,p,(r,r,r),n=n,m=4)

    def clip(self,name,frames):
        """Key a rigid articulated part and place its action in a shared named NLA track."""
        obj=self.obj
        for frame, angles, *offset in frames:
            obj.rotation_euler = tuple(map(radians,angles))
            obj.location = self.origin + V(offset[0] if offset else (0,0,0))
            obj.keyframe_insert("rotation_euler",frame=frame)
            obj.keyframe_insert("location",frame=frame)
        data=obj.animation_data
        action=data.action
        action.name=obj.name+"_"+name
        slot = data.action_slot
        data.action=None
        track=data.nla_tracks.new()
        track.name=name
        strip=track.strips.new(name,0,action)
        strip.action_slot=slot
        strip.extrapolation='NOTHING'
        track.mute=True
        obj.rotation_euler=(0,0,0)
        obj.location=self.origin

