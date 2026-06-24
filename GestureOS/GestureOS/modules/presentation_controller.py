"""
modules/presentation_controller.py
Control presentations (PowerPoint, Google Slides, PDF viewers)
using hand gestures.

Gestures:
  Swipe RIGHT → next slide  (→ key)
  Swipe LEFT  → prev slide  (← key)
  OPEN_PALM   → start/stop slideshow (F5 / Escape)
  FIST        → laser pointer mode (draws on screen)
  POINT       → move laser dot
  THUMBS_UP   → blank screen (B key)
"""

import cv2
import time
import numpy as np
import pyautogui


class PresentationController:
    def __init__(self):
        self._prev_x     = None
        self._action_cd  = 0
        self._cd_time    = 1.0
        self._laser_mode = False
        self._slideshow  = False
        self._last_action= "Ready"
        self._action_ts  = 0
        self._slide_num  = 1

    # ──────────────────────────────────────────────────────────
    def process(self, frame, lm, fingers, gesture, h, w):
        cx = lm[9][0]
        ix, iy = lm[8][0], lm[8][1]
        now = time.time()
        cooldown_ok = now - self._action_cd > self._cd_time

        action = None

        # ── FIST → toggle laser pointer ──────────
        if gesture == "FIST" and cooldown_ok:
            self._laser_mode = not self._laser_mode
            action = "🔴 Laser ON" if self._laser_mode else "Laser OFF"
            self._action_cd = now

        # ── LASER mode: draw pointer ──────────────
        if self._laser_mode and gesture == "POINT":
            # Draw glowing red dot
            for r, alpha in [(20, 0.3), (10, 0.6), (5, 1.0)]:
                cv2.circle(frame, (ix, iy), r, (0, 0, 255), -1)
            cv2.circle(frame, (ix, iy), 3, (255, 255, 255), -1)

        # ── OPEN_PALM → slideshow toggle ──────────
        elif gesture == "OPEN_PALM" and cooldown_ok:
            if not self._slideshow:
                pyautogui.press("f5")
                self._slideshow = True
                action = "▶ Start Slideshow"
            else:
                pyautogui.press("escape")
                self._slideshow = False
                action = "⏹ End Slideshow"
            self._action_cd = now

        # ── THUMBS_UP → blank/unblank ─────────────
        elif gesture == "THUMBS_UP" and cooldown_ok:
            pyautogui.press("b")
            action = "⬛ Blank Screen"
            self._action_cd = now

        # ── Swipe → slide navigation ──────────────
        elif gesture in ("PEACE", "THREE") and self._prev_x is not None:
            dx = cx - self._prev_x
            if dx > 90 and cooldown_ok:
                pyautogui.press("right")
                self._slide_num += 1
                action = f"→  Slide {self._slide_num}"
                self._action_cd = now
            elif dx < -90 and cooldown_ok:
                pyautogui.press("left")
                self._slide_num = max(1, self._slide_num - 1)
                action = f"←  Slide {self._slide_num}"
                self._action_cd = now

        if action:
            self._last_action = action
            self._action_ts   = now

        self._prev_x = cx
        self._draw_slides_ui(frame, h, w, now)

    # ──────────────────────────────────────────────────────────
    def _draw_slides_ui(self, frame, h, w, now):
        # Slide counter top-right
        cv2.putText(frame, f"Slide {self._slide_num}",
                    (w - 140, 50),
                    cv2.FONT_HERSHEY_DUPLEX, 0.8,
                    (200, 200, 200), 1)

        # Laser mode indicator
        if self._laser_mode:
            cv2.putText(frame, "🔴 LASER", (w - 130, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 50, 255), 2)

        # Action overlay
        if now - self._action_ts < 2.0:
            cv2.putText(frame, self._last_action,
                        (w//2 - 180, h//2),
                        cv2.FONT_HERSHEY_DUPLEX, 1.1, (50, 255, 50), 2)

        # Hints
        hints = "✌ Swipe←→ Slide  |  ✋ Slideshow  |  ✊ Laser  |  👍 Blank"
        cv2.putText(frame, hints, (20, h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (140, 140, 140), 1)
