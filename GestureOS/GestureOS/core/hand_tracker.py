"""
core/hand_tracker.py
Real-time hand landmark detection using MediaPipe.
Compatible with mediapipe 0.9.x and 0.10.x on Windows.
"""

import cv2
import numpy as np
import mediapipe as mp

# ── Robust import for any mediapipe version ──────────────────
try:
    _hands_mod = mp.solutions.hands
    _draw_mod  = mp.solutions.drawing_utils
except AttributeError:
    import importlib
    _hands_mod = importlib.import_module("mediapipe.python.solutions.hands")
    _draw_mod  = importlib.import_module("mediapipe.python.solutions.drawing_utils")


class HandTracker:
    def __init__(self, max_hands=2, detection_conf=0.7, tracking_conf=0.6):
        self.mp_hands = _hands_mod
        self.mp_draw  = _draw_mod

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
        )

    def find_hands(self, frame: np.ndarray, draw: bool = True):
        """
        Returns list of dicts:
            { "landmarks": [(x_px, y_px, z),...], "bbox": (x,y,w,h), "side": str }
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self.hands.process(rgb)
        rgb.flags.writeable = True

        h, w = frame.shape[:2]
        hands_data = []

        if not results.multi_hand_landmarks:
            return hands_data

        for idx, hand_lm in enumerate(results.multi_hand_landmarks):
            if draw:
                self._draw_neon_skeleton(frame, hand_lm)

            lm_list, xs, ys = [], [], []
            for lm in hand_lm.landmark:
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append((cx, cy, lm.z))
                xs.append(cx); ys.append(cy)

            pad = 20
            bx = max(0, min(xs) - pad); by = max(0, min(ys) - pad)
            bw = min(w, max(xs) + pad) - bx; bh = min(h, max(ys) + pad) - by

            side = "Right"
            if results.multi_handedness:
                side = results.multi_handedness[idx].classification[0].label

            hands_data.append({"landmarks": lm_list, "bbox": (bx, by, bw, bh), "side": side})

        return hands_data

    def _draw_neon_skeleton(self, frame, hand_lm):
        DrawSpec = self.mp_draw.DrawingSpec
        self.mp_draw.draw_landmarks(frame, hand_lm, self.mp_hands.HAND_CONNECTIONS,
            DrawSpec(color=(0, 60, 80), thickness=6, circle_radius=8),
            DrawSpec(color=(0, 40, 80), thickness=5))
        self.mp_draw.draw_landmarks(frame, hand_lm, self.mp_hands.HAND_CONNECTIONS,
            DrawSpec(color=(0, 255, 200), thickness=2, circle_radius=4),
            DrawSpec(color=(0, 200, 255), thickness=2))
