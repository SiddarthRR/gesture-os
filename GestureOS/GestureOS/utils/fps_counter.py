"""
utils/fps_counter.py
Rolling average FPS counter.
"""

import time
from collections import deque


class FPSCounter:
    def __init__(self, window=30):
        self._times  = deque(maxlen=window)
        self._last   = time.time()

    def update(self) -> float:
        now = time.time()
        self._times.append(now - self._last)
        self._last = now
        if len(self._times) < 2:
            return 0.0
        avg = sum(self._times) / len(self._times)
        return 1.0 / avg if avg > 0 else 0.0
