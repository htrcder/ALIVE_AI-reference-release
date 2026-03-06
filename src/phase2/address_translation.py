# src/phase2/address_translation.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

from phase2.png_tile import Tile

@dataclass
class RegistryCache:
    """
    registry??罹먯떆(遺??媛?띿슜). SSOT ?꾨떂.
    """
    slot_to_offset: Dict[int, int]

def png_xy_to_slot_id(tile: Tile, x: int, y: int) -> int:
    """
    PNG(x,y) -> Head_Slot_ID
    """
    return tile.get(x, y)

def slot_id_to_offset(slot_id: int, registry: RegistryCache) -> int | None:
    """
    Slot_ID -> registry lookup -> Z-bin offset
    (Week1: ?ㅽ뀅, Week2?먯꽌 replay 湲곕컲 蹂듦뎄濡??뺤옣)
    """
    return registry.slot_to_offset.get(slot_id)


from phase2.replay_index import ReplayIndex

def slot_id_to_offset_ssot(slot_id: int, *, registry: RegistryCache | None, replay_index: ReplayIndex) -> int | None:
    """
    ?곗꽑?쒖쐞:
    - registry(罹먯떆) hit硫??ъ슜
    - miss硫?replay_index(SSOT)濡?議고쉶
    """
    if registry is not None:
        v = registry.slot_to_offset.get(slot_id)
        if v is not None:
            return v
    return replay_index.get_offset(slot_id)
