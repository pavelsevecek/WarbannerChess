"""Dispatch Blender piece generators without loading unrelated sculpt modules."""
from importlib import import_module


def build(role):
    if role.startswith("eastern_"):
        role=role.removeprefix("eastern_")
        if role=="rook":
            return import_module("catapult").build()
        if role in ("king","queen"):
            return import_module("eastern_royals").build(role)
        module="soldier" if role=="pawn" else role
        return import_module(module).build(import_module("eastern"))
    module={"pawn":"soldier","knight":"knight","bishop":"bishop",
            "rook":"rook","queen":"queen","king":"king"}[role]
    import_module(module).build()


