"""Run with blender -b --factory-startup --python-exit-code 1 --python art/create.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from forge import *
from army import ARMIES

targets = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
roles = ["pawn","rook","knight","bishop","queen","king"]
armies = {army:[army+"_"+role for role in roles] for army in ARMIES}
targets = targets or ["paint","soldier_maps","board","landscapes","night_gear",*roles,*armies]
for name in [item for target in targets for item in armies.get(target,[target])]:
    if name=="soldier_maps" or (name in ("pawn","knight","bishop") and not (OUT/"soldier_light.png").exists()):
        from soldier_surfaces import paint_soldier
        paint_soldier()
        if name=="soldier_maps":
            continue
    if name=="bishop":
        from vestments import paint as weave
        from bishop_portrait import paint as paint_bishop
        weave()
        paint_bishop()
    if name=="rook":
        from siege_surfaces import paint_siege
        paint_siege()
    if name=="queen":
        from queen_surfaces import paint_queen
        paint_queen()
    if name=="king":
        from king_surfaces import paint_king
        paint_king()
    if name=="paint":
        paint()
        continue
    reset()
    if name=="board":
        from board import build
        build()
    elif name=="landscapes":
        from landscapes import build
        build()
    elif name=="night_gear":
        from night_gear import build
        build()
    else:
        from army import build
        build(name)
    export(name)

