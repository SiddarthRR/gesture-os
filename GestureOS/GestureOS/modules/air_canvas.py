"""
modules/air_canvas.py
Draw in the air using your index finger.

Gestures:
  INDEX only      → draw
  PEACE           → erase (eraser mode)
  THUMBS_UP       → clear canvas
  THREE fingers   → cycle color
  OPEN_PALM       → stop drawing (lift pen)
"""

import cv2
import numpy as np


COLORS = [
    (0,   255, 200),   # Cyan
    (255,  50, 200),   # Magenta
    (50,  255,  50),   # Green
    (255, 200,   0),   # Yellow
    (255,  80,  30),   # Orange
    (80,   80, 255),   # Blue
    (255, 255, 255),   # White
]
COLOR_NAMES = ["CYAN", "MAGENTA", "GREEN", "YELLOW", "ORANGE", "BLUE", "WHITE"]


class AirCanvas:
    def __init__(self, eraser_size=60, brush_size=5):
        self._canvas      = None
        self._prev_pt     = None
        self._drawing     = False
        self._color_idx   = 0
        self._eraser_mode = False
        self._brush_size  = brush_size
        self._eraser_size = eraser_size
        self._color_cd    = 0   # cooldown for color switch
        self._clear_cd    = 0

    # ──────────────────────────────────────────────────────────
    def process(self, frame, lm, fingers, h, w):
        if self._canvas is None:
            self._canvas = np.zeros((h, w, 3), dtype=np.uint8)

        ix, iy = lm[8][0], lm[8][1]   # index tip
        f = fingers

        import time
        now = time.time()

        # ── Color cycle: THREE fingers ────────────
        if f == [0, 1, 1, 1, 0] and now - self._color_cd > 0.8:
            self._color_idx = (self._color_idx + 1) % len(COLORS)
            self._color_cd  = now
            self._prev_pt   = None

        # ── Clear: THUMBS_UP ──────────────────────
        elif f == [1, 0, 0, 0, 0] and now - self._clear_cd > 1.0:
            self._canvas = np.zeros((h, w, 3), dtype=np.uint8)
            self._clear_cd = now
            self._prev_pt  = None

        # ── Eraser: PEACE ─────────────────────────
        elif f == [0, 1, 1, 0, 0]:
            self._eraser_mode = True
            self._drawing     = False
            cv2.circle(self._canvas, (ix, iy),
                       self._eraser_size, (0, 0, 0), -1)
            cv2.circle(frame, (ix, iy),
                       self._eraser_size, (200, 200, 200), 2)
            self._prev_pt = None

        # ── Draw: INDEX only ─────────────────────
        elif f == [0, 1, 0, 0, 0]:
            self._eraser_mode = False
            self._drawing     = True
            cur_color = COLORS[self._color_idx]

            if self._prev_pt is not None:
                cv2.line(self._canvas, self._prev_pt, (ix, iy),
                         cur_color, self._brush_size)
            self._prev_pt = (ix, iy)

            # Brush dot on frame
            cv2.circle(frame, (ix, iy), self._brush_size + 2, cur_color, -1)

        # ── Lift pen: OPEN_PALM or other ──────────
        else:
            self._prev_pt = None
            self._drawing = False

        self._draw_palette(frame, h, w)
        self._draw_canvas_info(frame, h)

    # ──────────────────────────────────────────────────────────
    def overlay(self, frame: np.ndarray) -> np.ndarray:
        """Blend canvas on top of camera frame."""
        if self._canvas is None:
            return frame
        mask = cv2.cvtColor(self._canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(mask, 5, 255, cv2.THRESH_BINARY)
        frame_bg = cv2.bitwise_and(frame, frame,
                                   mask=cv2.bitwise_not(mask))
        canvas_fg = cv2.bitwise_and(self._canvas, self._canvas, mask=mask)
        return cv2.add(frame_bg, canvas_fg)

    # ──────────────────────────────────────────────────────────
    def _draw_palette(self, frame, h, w):
        swatch_size = 30
        gap = 8
        start_x = 20
        y = h - 60

        for i, color in enumerate(COLORS):
            x = start_x + i * (swatch_size + gap)
            cv2.rectangle(frame, (x, y),
                          (x + swatch_size, y + swatch_size), color, -1)
            if i == self._color_idx:
                cv2.rectangle(frame, (x - 3, y - 3),
                              (x + swatch_size + 3, y + swatch_size + 3),
                              (255, 255, 255), 2)

    def _draw_canvas_info(self, frame, h):
        cur_name = COLOR_NAMES[self._color_idx]
        cur_col  = COLORS[self._color_idx]
        mode_str = "ERASER" if self._eraser_mode else f"BRUSH  {cur_name}"
        cv2.putText(frame, mode_str, (20, h - 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, cur_col, 2)
        # Hints
        hints = "☝Draw | ✌Erase | 3-Cycle Color | 👍Clear"
        cv2.putText(frame, hints, (20, h - 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (150, 150, 150), 1)
