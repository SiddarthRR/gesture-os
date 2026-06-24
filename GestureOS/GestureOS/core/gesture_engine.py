"""
core/gesture_engine.py
Classifies hand gestures from MediaPipe landmarks.
No ML training needed — pure geometric logic on finger states.
"""

import math
from typing import List, Tuple
import numpy as np


# Landmark indices (MediaPipe standard)
WRIST      = 0
THUMB_TIP  = 4;  THUMB_IP  = 3;  THUMB_MCP = 2;  THUMB_CMC = 1
INDEX_TIP  = 8;  INDEX_PIP = 6;  INDEX_MCP = 5
MIDDLE_TIP = 12; MIDDLE_PIP= 10; MIDDLE_MCP= 9
RING_TIP   = 16; RING_PIP  = 14; RING_MCP  = 13
PINKY_TIP  = 20; PINKY_PIP = 18; PINKY_MCP = 17


class GestureEngine:

    def fingers_up(self, lm: List[Tuple[int, int, float]], hand_side: str = "Right") -> List[int]:
        """
        Returns [thumb, index, middle, ring, pinky] — 1=up, 0=down.
        lm: list of (x, y, z) pixel coords, 21 points. If landmarks are missing,
        returns all zeros.
        hand_side: 'Right' or 'Left' to interpret thumb orientation correctly.
        """
        # Safety: ensure we have 21 landmarks
        if not lm or len(lm) < 21:
            return [0, 0, 0, 0, 0]

        fingers: List[int] = []

        # Thumb — compare x axis using handedness (robust to small jitter)
        try:
            thumb_tip_x = lm[THUMB_TIP][0]
            thumb_ip_x  = lm[THUMB_IP][0]
        except Exception:
            return [0, 0, 0, 0, 0]

        if hand_side == "Left":
            fingers.append(1 if thumb_tip_x + 5 < thumb_ip_x else 0)
        else:
            fingers.append(1 if thumb_tip_x > thumb_ip_x + 5 else 0)

        # Other 4 fingers — tip y < pip y means extended (y grows downward)
        tips = [INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
        pips = [INDEX_PIP, MIDDLE_PIP, RING_PIP,  PINKY_PIP]
        for tip, pip in zip(tips, pips):
            tip_y = lm[tip][1]
            pip_y = lm[pip][1]
            fingers.append(1 if tip_y + 3 < pip_y else 0)

        return fingers

    def classify(self, lm: list, fingers: list) -> str:
        """Returns a named gesture string."""
        f = fingers

        if f == [0, 0, 0, 0, 0]:
            return "FIST"

        if f == [1, 1, 1, 1, 1]:
            return "OPEN_PALM"

        if f == [0, 1, 0, 0, 0]:
            return "POINT"

        if f == [0, 1, 1, 0, 0]:
            return "PEACE"

        if f == [1, 1, 0, 0, 0]:
            return "L_SHAPE"

        if f == [1, 0, 0, 0, 0]:
            return "THUMBS_UP"

        if f == [0, 0, 0, 0, 1]:
            return "PINKY"

        if f == [1, 0, 0, 0, 1]:
            return "ROCK"

        # Pinch — dynamic threshold based on hand scale
        if self.is_pinch(lm):
            return "PINCH"

        if f == [0, 1, 1, 1, 0]:
            return "THREE"

        return "UNKNOWN"

    def pinch_distance(self, lm: list) -> float:
        """Normalized distance between thumb and index tip (0-1)."""
        d = self._dist(lm[THUMB_TIP], lm[INDEX_TIP])
        scale = self._dist(lm[WRIST], lm[MIDDLE_MCP]) or 1
        return min(1.0, d / (scale * 1.5))

    def is_pinch(self, lm: list, threshold: float = 0.28) -> bool:
        """Return True if thumb and index are pinched (normalized distance < threshold)."""
        try:
            pd = self.pinch_distance(lm)
            return pd < threshold
        except Exception:
            return False

    def swipe_direction(self, prev_x: float, curr_x: float,
                        prev_y: float, curr_y: float,
                        threshold: int = 60) -> str:
        dx = curr_x - prev_x
        dy = curr_y - prev_y
        if abs(dx) > abs(dy):
            if dx >  threshold: return "RIGHT"
            if dx < -threshold: return "LEFT"
        else:
            if dy >  threshold: return "DOWN"
            if dy < -threshold: return "UP"
        return "NONE"

    @staticmethod
    def _dist(p1, p2) -> float:
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])
