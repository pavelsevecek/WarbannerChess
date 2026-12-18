"""Dispatch Blender piece generators without loading unrelated sculpt modules."""
from importlib import import_module


def build(role):
    module={"pawn":"soldier","knight":"knight","bishop":"bishop",
            "rook":"rook","queen":"queen","king":"king"}[role]
    import_module(module).build()


