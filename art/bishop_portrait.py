"""Exposed face, hair and eyelashes of the mitred bishop, shared by both armies."""
from math import exp
import bpy
import numpy as np
from forge import OUT, TAU, SKIN, WOOD, HORSE, HIDE, VOID, image_file
import king_face
from bishop_hair import hair


# Keep the portrait at the same resolution as the king's. Only the short
# locks, eyebrows and lashes need space beside the painted face.
TILES={WOOD:(.34,.21,.137), HORSE:(.22,.149,.108),
       HIDE:(.186,.097,.068), VOID:(.092,.055,.041)}


def paint():
    y,x=np.mgrid[0:512,0:512]/512
    skin=king_face.paint(x,y,iris=(.43,.315,.166))
    # A cool shadow of stubble along the jaw. Keep the lips and eye strip clear.
    z=(y-.215)/.00536+852
    a=abs(x-.5)*100
    jaw=np.clip((880+.014*a*a-z)/7,0,1)*np.clip((z-853)/7,0,1)
    rng=np.random.default_rng(274)
    skin+=jaw[:,:,None]*(rng.normal(-.057,.037,jaw.shape)[:,:,None]+[-.035,0,.023])
    sheet=np.empty((512,1024,3))
    sheet[:,:512]=skin
    y,x=np.mgrid[0:256,0:256]/256
    for i,base in enumerate(TILES.values()):
        u,v=512+256*(i%2),256*(i//2)
        wave=x+.004*np.sin(TAU*(2*y+3*x))
        strands=.14*np.cos(87*TAU*wave)+.09*np.cos(42*TAU*wave)
        shade=1+strands+rng.normal(0,.067,(1,256))+rng.normal(0,.035,x.shape)
        sheet[v:v+256,u:u+256]=shade[:,:,None]*base
    image_file("bishop_portrait",sheet)


def portrait_uv(u,v):
    col,row=int(4*u),int(4*v)
    slot=4*row+col
    x,y=4*u-col,4*v-row
    if slot==SKIN:
        return .5*x,y
    tile=list(TILES).index(slot)
    return .5+.25*(tile%2+x),.5*(tile//2+y)


def build(head,joint):
    king_face.portrait(head,joint)
    # A slimmer lower jaw and a shorter, straighter nose. Leave the animated
    # orbital area and the painted UVs in register.
    for v in head.verts:
        if v.y>0 and .856<v.z<.918:
            v.x*=1-.096*exp(-((v.z-.877)/.018)**2)
            v.y-=.0046*exp(-(v.x/.008)**2-((v.z-.905)/.009)**2)
    hair(head)


def dress(parts):
    mat=bpy.data.materials.new("Bishop • complexion and hair")
    mat.use_nodes=True
    tree=mat.node_tree
    shader=tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value=.59
    tex=tree.nodes.new("ShaderNodeTexImage")
    tex.location=(-640,310)
    tex.image=bpy.data.images.load(str(OUT/"bishop_portrait.png"))
    tex.image.filepath="//../assets/bishop_portrait.png"
    tree.links.new(tex.outputs[0],shader.inputs["Base Color"])
    for p in parts:
        uv=p.mesh.uv_layers.active
        uv.data.foreach_set('uv',np.array([portrait_uv(u,v) for u,v in p.uvs],dtype='f').ravel())
        p.mesh.materials[0]=mat
