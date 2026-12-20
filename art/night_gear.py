"""Shared night equipment. Each mesh is local to the joint that wears it."""
from math import cos, sin
import bpy
import soldier, eastern, vikings, romans, celts
from forge import GOLD, HIDE, IRON, TRIM, VOID, WOOD, TAU
from soldier import SoldierPart, armor_material


def bare_arms():
    # The day meshes batch shields into the glove or the rider's bracer.
    # Use the same sculptors and pivots, stopping before the shield is added.
    glove=SoldierPart("Gauntlet",(-.162,.15,.582))
    soldier.gauntlet(glove,-1)
    glove.finish()
    upper=SoldierPart("Joint_Shoulder",(-.117,0,.795))
    hand=SoldierPart("Joint_Wrist",glove.pivot)
    for i,kit in enumerate([soldier,eastern,vikings,romans,celts]):
        name="knights" if kit==soldier else kit.__name__
        fore=SoldierPart(name+"_bracer",(-.155,.012,.617))
        kit.arm(upper,fore,hand,-1)
        fore.finish()
        fore.obj.location.x+=i*.15
    for part in (upper,hand):
        bpy.data.objects.remove(part.obj,do_unlink=True)


def torch(mounted=False):
    p=SoldierPart("MountedTorch" if mounted else "Torch")
    p.rod(WOOD,(0,0,-.114),(0,0,.279),.012,.015)
    if mounted:
        # Iron socket with a flared foot set into the rook's timber or roof.
        p.loft(IRON,[(-.108,.044,.044),(-.022,.044,.044),(-.003,.029,.029),(.054,.024,.024)],12)
        for z,r in [(-.023,.045),(.042,.027)]:
            p.rod(GOLD,(0,0,z),(0,0,z+.01),r,n=12)
    else:
        p.rod(HIDE,(0,0,-.056),(0,0,.056),.015)
        for z in (-.115,-.058,.053):
            p.rod(TRIM,(0,0,z),(0,0,z+.008),.017)
    for z in (.218,.249):
        p.rod(TRIM,(0,0,z),(0,0,z+.008),.017)
    p.loft(IRON,[(.226,.016,.016),(.26,.019,.019),(.282,.039,.039),(.29,.04,.04)])
    # Pitch-soaked wick held in a flared, pierced iron basket.
    p.loft(VOID,[(.285,.034,.034),(.322,.041,.041),(.342,.031,.031)],12)
    for i in range(8):
        a=TAU*i/8
        p.box(IRON,(.042*cos(a),.042*sin(a),.313),(.006,.012,.057),.001,(0,8,i*45))
    for z,r in [(.28,.041),(.324,.048)]:
        p.rod(TRIM,(0,0,z),(0,0,z+.009),r,r+.001,16)
    p.finish()
    if mounted:
        p.obj.location.x=.23


def build():
    armor_material()
    bare_arms()
    torch()
    torch(mounted=True)
