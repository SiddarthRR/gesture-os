import pytest
from core.gesture_engine import GestureEngine


def make_all_up_landmarks():
    # Create 21 landmarks where tips are higher (smaller y) than pips.
    lm = [(0, 0, 0) for _ in range(21)]
    # Wrist
    lm[0] = (100, 300, 0)
    # Thumb: ip at x=120, tip at x=160 (Right hand)
    lm[1] = (110, 260, 0)  # THUMB_CMC
    lm[2] = (120, 240, 0)  # THUMB_MCP
    lm[3] = (130, 220, 0)  # THUMB_IP
    lm[4] = (160, 200, 0)  # THUMB_TIP

    # Index
    lm[5] = (170, 260, 0)
    lm[6] = (175, 220, 0)
    lm[7] = (180, 180, 0)
    lm[8] = (185, 150, 0)

    # Middle
    lm[9] = (200, 260, 0)
    lm[10] = (205, 220, 0)
    lm[11] = (210, 180, 0)
    lm[12] = (215, 150, 0)

    # Ring
    lm[13] = (230, 270, 0)
    lm[14] = (235, 230, 0)
    lm[15] = (240, 190, 0)
    lm[16] = (245, 160, 0)

    # Pinky
    lm[17] = (260, 280, 0)
    lm[18] = (265, 240, 0)
    lm[19] = (270, 200, 0)
    lm[20] = (275, 170, 0)

    return lm


def test_open_palm_classification():
    ge = GestureEngine()
    lm = make_all_up_landmarks()
    f = ge.fingers_up(lm, hand_side='Right')
    assert f == [1, 1, 1, 1, 1]
    assert ge.classify(lm, f) == 'OPEN_PALM'
