"""A continuous battlefield with the same origin and scale as the chess pieces."""
from random import Random
from math import sin, cos
import bpy
import numpy as np
from forge import Part, V, OUT, TAU, STONE, TRIM, WOOD, IRON, GOLD, HIDE
from terrain import elevation, coverage, ground_maps
import outworks
import undergrowth
import treeline
import camp


def earth_material():
    mat=bpy.data.materials.new("Rutted clay and turf")
    mat.use_nodes=True
    tree=mat.node_tree
    bs=tree.nodes.get("Principled BSDF")
    for name,y in [('field',390),('field_surface',46),('field_normal',-290)]:
        tex=tree.nodes.new("ShaderNodeTexImage")
        tex.location=(-780,y)
        tex.image=bpy.data.images.load(str(OUT/(name+".png")))
        tex.image.filepath="//../assets/"+name+".png"
        if name=='field':
            tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
        else:
            normal=name=='field_normal'
            tex.image.colorspace_settings.name='Non-Color'
            node=tree.nodes.new('ShaderNodeNormalMap' if normal else 'ShaderNodeSeparateColor')
            node.location=(-418,y)
            tree.links.new(tex.outputs[0],node.inputs['Color'])
            tree.links.new(node.outputs[0 if normal else 1],bs.inputs['Normal' if normal else 'Roughness'])
    return mat


def land():
    # Retain the fine cart ruts and square edges, taper off to broad hills.
    pos=np.r_[np.linspace(0,4,81),np.linspace(4,4.8,25)[1:],np.linspace(4.8,8,37)[1:],
              np.linspace(8,14,25)[1:],np.arange(14.5,24,.5),np.arange(24,41,1),54,78,100]
    axis=[float(v) for v in np.r_[-pos[:0:-1],pos]]
    n=len(axis)
    m=bpy.data.meshes.new('Field')
    bpy.context.collection.objects.link(bpy.data.objects.new('Field',m))
    verts=[(x,y,elevation(x,y)) for y in axis for x in axis]
    faces=[(i,i+1,i+n+1,i+n) for i in range(n*(n-1)) if i%n!=n-1]
    m.from_pydata(verts,[],faces)
    m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    # Reuse only the verge at great distances, so the check pattern never repeats.
    def uv(v):
        if abs(v)>8:
            v=(6+abs(abs(v)%4-2))*(1 if v>0 else -1)
        return .5+v/16
    coords=np.array([(uv(x),uv(y)) for x,y,z in verts],dtype='f')
    layer=m.uv_layers.new(name='Field')
    layer.data.foreach_set('uv',coords[np.asarray(faces,dtype='i')].ravel())
    m.materials.append(earth_material())
    m.update()


def pegs():
    # Low, iron-bound oak plugs mark the ranks and files beside the wheel tracks.
    p=Part("Markers")
    for side in (-1,1):
        for k in range(-4,5):
            for x,y in [(side*4.108,k),(k,4.108*side)]:
                base=V((x,y,elevation(x,y)))
                def pin(mat,b,t,r,s):
                    p.rod(mat,base+V((0,0,b)),base+V((0,0,t)),r,s,10,False)
                pin(WOOD,-.047,.034,.056,.049)
                pin(IRON,.014,.033,.053,.051)
                pin(TRIM,.031,.037,.052,.049)
                pin(WOOD,.037,.041,.043,.041)
                pin(GOLD,.041,.045,.012,.009)
    p.finish()


def scatter():
    # Broken flint and sandstone collect in pockets where the cart tracks drain.
    p=Part("Scree")
    rng=Random(941)
    rand=rng.uniform
    tones=[]
    for _ in range(465):
        x,y=rand(-8.3,8.3),rand(-8.3,8.3)
        fringe=max(abs(x),abs(y))>4.5
        for j in range(rng.randint(2,7)):
            a=x+rng.gauss(0,.153)
            b=y+rng.gauss(0,.153)
            inside=max(abs(a),abs(b))<4
            if inside and (j>1 or (a%1-.5)**2+(b%1-.5)**2<.083):
                continue
            r=rand(.012,.036)*(1 if inside else 1.68)
            if j==0 and fringe and coverage(a,b)>.5:
                r=rand(.056,.18)
            h=r*rand(.35,.83)
            z=elevation(a,b)-h*.32
            phase=rand(0,TAU)
            wide=rand(.48,1.03)
            n=rng.randint(8,11) if r>.067 else 6
            before=len(p.verts)
            pts=[]
            lean=rand(-.39,.39)
            tilt=rand(-.47,.47)
            for k in range(n):
                t=TAU*(k+rand(-.19,.19))/n
                dx,dy=cos(t)*r*rand(.72,1.22),sin(t)*r*wide
                pts.append(V((dx*cos(phase)-dy*sin(phase),dy*cos(phase)+dx*sin(phase),h*tilt*cos(t))))
            rows=[]
            profile=[(-1.,.71),(.32,1.),(.83,.66),(.97,.26)]
            if r>.067:
                profile=[(-1.,.76),(.19,1.),(.57,.93),(.81,.71),(.98,.4),(1.,.18)]
            for level,width in profile:
                rows.append([V((a+lean*r*level,b,z+h*(level+rand(-.09,.09))))+
                             pt*width*rand(.87,1.14) for pt in pts])
            p.rings(rows,STONE,True)
            light=rand(.45,.98)
            tint=rng.choice([(.78,.86,.92),(1.,.78,.56),(.91,.85,.76)])
            for v in p.verts[before:]:
                shadow=max(.13,min(1.,.27+.8*(v.z-z)/h))*rand(.8,1.1)
                tones.append((*[q*light*shadow for q in tint],1.))
    p.finish()
    layer=p.mesh.color_attributes.new(name="Stone",type='FLOAT_COLOR',domain='POINT')
    layer.data.foreach_set('color',np.asarray(tones,dtype='f').ravel())
    p=Part("Brushwood")
    for _ in range(286):
        x,y=rand(-7.9,7.9),rand(-7.9,7.9)
        if max(abs(x),abs(y))<4.25:
            continue
        a=rand(0,TAU)
        w=rand(.005,.017)
        pt=V((x,y,elevation(x,y)))
        for k in range(rng.randint(2,5)):
            a+=rand(-.56,.56)
            x+=cos(a)*w*9
            y+=sin(a)*w*9
            end=V((x,y,elevation(x,y)+w*.6))
            p.rod(WOOD if k else HIDE,pt,end,w,w*.8,5,False)
            pt=end
            w*=.81
    p.finish()


def build(repaint=True):
    if repaint:
        ground_maps()
    land()
    pegs()
    scatter()
    undergrowth.build(elevation,coverage)
    outworks.build(elevation)
    treeline.build(elevation)
    camp.build(elevation)


