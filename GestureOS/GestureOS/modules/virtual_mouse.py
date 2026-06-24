"""
modules/virtual_mouse.py
Control the OS mouse cursor using hand gestures.

Gestures:
  INDEX only (POINT)  → move cursor
  PINCH               → left click
  PEACE (index+mid)   → scroll
  FIST                → drag
"""

import cv2
import time
import numpy as np
import pyautogui

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.0


class VirtualMouse:
    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()

        # Smoothing
        self._prev_x = 0
        self._prev_y = 0
        self._smooth = 5          # smoothing factor

        # Click state
        self._click_cd   = 0
        self._dragging   = False
        self._scroll_ref = None

        # Active zone (inner frame to reduce edge jitter)
        self._margin = 80         # px margin from frame edge

    # ──────────────────────────────────────────────────────────
    def process(self, frame, lm, fingers, h, w):
        f = fingers
        mx, my = lm[8][0], lm[8][1]   # index tip

        # ── Draw active zone ─────────────────────
        m = self._margin
        cv2.rectangle(frame, (m, m), (w - m, h - m),
                      (0, 255, 200), 1)

        # ── Map to screen ────────────────────────
        ax = np.clip(np.interp(mx, [self._margin, w - self._margin], [0, self.screen_w]), 0, self.screen_w)
        ay = np.clip(np.interp(my, [self._margin, h - self._margin], [0, self.screen_h]), 0, self.screen_h)

        # Smoothing
        sx = self._prev_x + (ax - self._prev_x) / self._smooth
        sy = self._prev_y + (ay - self._prev_y) / self._smooth
        self._prev_x, self._prev_y = sx, sy

        # ── POINT → move ─────────────────────────
        if f == [0, 1, 0, 0, 0]:
            pyautogui.moveTo(sx, sy)
            self._draw_cursor(frame, mx, my, (0, 255, 200))
            if self._dragging:
                pyautogui.mouseUp()
                self._dragging = False

        # ── PINCH → click ────────────────────────
        elif f == [1, 1, 0, 0, 0]:
            tx, ty = lm[4][0], lm[4][1]
            dist = np.hypot(mx - tx, my - ty)
            if dist < 35 and time.time() - self._click_cd > 0.6:
                pyautogui.click()
                self._click_cd = time.time()
                self._draw_click(frame, mx, my)
            else:
                pyautogui.moveTo(sx, sy)
                self._draw_cursor(frame, mx, my, (0, 255, 200))

        # ── PEACE → scroll ────────────────────────
        elif f == [0, 1, 1, 0, 0]:
            mid_y = lm[12][1]
            if self._scroll_ref is None:
                self._scroll_ref = mid_y
            delta = self._scroll_ref - mid_y
            if abs(delta) > 10:
                pyautogui.scroll(int(delta / 15))
                self._scroll_ref = mid_y
            self._draw_scroll_indicator(frame, mx, my, delta)

        # ── FIST → drag ───────────────────────────
        elif f == [0, 0, 0, 0, 0]:
            if not self._dragging:
                pyautogui.mouseDown()
                self._dragging = True
            pyautogui.moveTo(sx, sy)
            self._draw_cursor(frame, mx, my, (255, 50, 50), label="DRAG")

        else:
            self._scroll_ref = None
            if self._dragging:
                pyautogui.mouseUp()
                self._dragging = False

        self._draw_info(frame, f)

    # ──────────────────────────────────────────────────────────
    def _draw_cursor(self, frame, x, y, color, label="CURSOR"):
        cv2.circle(frame, (x, y), 12, color, 2)
        cv2.circle(frame, (x, y),  3, color, -1)
        cv2.putText(frame, label, (x + 15, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    def _draw_click(self, frame, x, y):
        for r in [10, 20, 30]:
            cv2.circle(frame, (x, y), r, (0, 255, 100), 1)
        cv2.putText(frame, "CLICK!", (x + 15, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 100), 2)

    def _draw_scroll_indicator(self, frame, x, y, delta):
        arrow = "▲" if delta > 0 else "▼"
        cv2.putText(frame, f"SCROLL {arrow}", (x + 15, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 0), 2)

    def _draw_info(self, frame, fingers):
        tips = ["👍", "☝", "🖕", "💍", "🤙"]
        s = " ".join(t if fingers[i] else "·" for i, t in enumerate(tips))
        cv2.putText(frame, s, (10, frame.shape[0] - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
