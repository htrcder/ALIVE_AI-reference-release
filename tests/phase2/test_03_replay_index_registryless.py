from pathlib import Path

from src.phase2.replay_index import SlotsLogReplay
from src.phase2.address_translation import slot_id_to_offset_ssot, RegistryCache

def test_registryless_replay_restores_offsets(tmp_path: Path):
    log = tmp_path / "slots.log"
    log.write_text(
        '{"t":"PUT","slot":1,"off":100}\n'
        '{"t":"PUT","slot":2,"off":200}\n'
        '{"t":"DEL","slot":1}\n'
        '{"t":"PUT","slot":3,"off":300}\n',
        encoding="utf-8"
    )

    replay = SlotsLogReplay(log).replay()

    # registry 없이도 SSOT로 조회 가능
    assert slot_id_to_offset_ssot(2, registry=None, replay_index=replay) == 200
    assert slot_id_to_offset_ssot(1, registry=None, replay_index=replay) is None
    assert slot_id_to_offset_ssot(3, registry=None, replay_index=replay) == 300

def test_registry_overrides_when_present(tmp_path: Path):
    log = tmp_path / "slots.log"
    log.write_text('{"t":"PUT","slot":2,"off":200}\n', encoding="utf-8")
    replay = SlotsLogReplay(log).replay()

    reg = RegistryCache(slot_to_offset={2: 999})
    assert slot_id_to_offset_ssot(2, registry=reg, replay_index=replay) == 999
