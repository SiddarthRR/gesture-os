"""
modules/media_controller.py
Control media playback with hand gestures.

Gestures:
  OPEN_PALM  → play / pause
  Swipe LEFT → previous track
  Swipe RIGHT→ next track
  THUMBS_UP  → volume up (system key)
  PINKY      → volume down
  FIST       → mute toggle
"""

import cv2
import time
import platform
import numpy as np
import pyautogui


class MediaController:
    def __init__(self):
        self._prev_x    = None
        self._action_cd = 0      # cooldown between actions
        self._cd_time   = 1.2    # seconds

        self._last_action = "—"
        self._action_show = 0    # timestamp to show action label
        self._muted = False

    # ──────────────────────────────────────────────────────────
    def process(self, frame, lm, fingers, gesture, h, w):
        cx = lm[9][0]   # palm center (middle finger MCP)
        cy = lm[9][1]
        now = time.time()
        cooldown_ok = now - self._action_cd > self._cd_time

        action = None

        if cooldown_ok:
            # ── OPEN_PALM → Play/Pause ────────────
            if gesture == "OPEN_PALM":
                pyautogui.press("playpause")
                action = "⏯  Play / Pause"

            # ── FIST → Mute ───────────────────────
            elif gesture == "FIST":
                pyautogui.press("volumemute")
                self._muted = not self._muted
                action = "🔇 Mute" if self._muted else "🔊 Unmute"

            # ── THUMBS_UP → Volume up ─────────────
            elif gesture == "THUMBS_UP":
                pyautogui.press("volumeup")
                action = "🔊 Volume Up"

            # ── PINKY → Volume down ───────────────
            elif gesture == "PINKY":
                pyautogui.press("volumedown")
                action = "🔉 Volume Down"

            # ── Swipe detection for prev/next ─────
            elif gesture in ("POINT", "PEACE") and self._prev_x is not None:
                dx = cx - self._prev_x
                if dx > 80:
                    pyautogui.press("nexttrack")
                    action = "⏭  Next Track →"
                elif dx < -80:
                    pyautogui.press("prevtrack")
                    action = "⏮  Prev Track ←"

        if action:
            self._last_action = action
            self._action_show = now
            self._action_cd   = now

        self._prev_x = cx

        self._draw_media_ui(frame, h, w, now)

    # ──────────────────────────────────────────────────────────
    def _draw_media_ui(self, frame, h, w, now):
        # Central action display
        if now - self._action_show < 2.0:
            alpha = 1.0 - (now - self._action_show) / 2.0
            overlay = frame.copy()
            cv2.rectangle(overlay, (w//2 - 200, h//2 - 50),
                          (w//2 + 200, h//2 + 50), (20, 20, 20), -1)
            frame[:] = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
            color = tuple(int(c * alpha) for c in (0, 255, 180))
            cv2.putText(frame, self._last_action,
                        (w//2 - 150, h//2 + 15),
                        cv2.FONT_HERSHEY_DUPLEX, 1.0, color, 2)

        # Bottom hint bar
        hints = [
            "✋ Pause/Play",
            "✊ Mute",
            "👍 Vol+",
            "← Swipe → Skip",
        ]
        hint_str = "  |  ".join(hints)
        cv2.putText(frame, hint_str, (20, h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (140, 140, 140), 1)
