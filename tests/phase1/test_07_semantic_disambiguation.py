from src.phase1.disambiguation import Sense, choose_sense

def test_choose_sense_by_context_and_tag():
    senses = [
        Sense(sense_id="APPLE_FRUIT", tag16=0x1111, keywords=("과일", "먹", "맛")),
        Sense(sense_id="APPLE_COMPANY", tag16=0x2222, keywords=("아이폰", "주가", "애플워치")),
    ]

    q1 = "애플 과일 맛이 어때?"
    assert choose_sense(q1, senses).sense_id == "APPLE_FRUIT"

    q2 = "애플 주가랑 아이폰 판매"
    assert choose_sense(q2, senses).sense_id == "APPLE_COMPANY"

    # required_tag16 우선
    q3 = "애플"
    assert choose_sense(q3, senses, required_tag16=0x2222).sense_id == "APPLE_COMPANY"
