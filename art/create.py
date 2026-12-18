"""Run with blender -b --factory-startup --python-exit-code 1 --python art/create.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from forge import *

targets = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
for name in targets or ["paint","soldier_maps","board","pawn","rook","knight","bishop","queen","king"]:
    if name=="soldier_maps" or (name in ("pawn","knight","bishop") and not (OUT/"soldier_light.png").exists()):
        from soldier_surfaces import paint_soldier
        paint_soldier()
        if name=="soldier_maps":
            continue
    if name=="bishop":
        from vestments import paint as weave
        weave()
    if name=="paint":
        paint()
        continue
    reset()
    if name=="board":
        from board import build
        build()
    else:
        from army import build
        build(name)
    export(name)

