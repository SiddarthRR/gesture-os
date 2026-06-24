"""
modules/volume_control.py
Control system volume with thumb-index pinch distance.
Works on Windows (pycaw), macOS (osascript), Linux (amixer).
"""

import cv2
import math
import platform
import numpy as np


class VolumeControl:
    def __init__(self):
        self.system = platform.system()
        self._volume_pct = 50
        self._vol_bar_y  = 0       # for animated bar
        self._interface  = None
        self._volume_obj = None
        self._vol_range  = (0, 100)
        self._init_backend()

    # ──────────────────────────────────────────────────────────
    def _init_backend(self):
        if self.system == "Windows":
            try:
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                from comtypes import CLSCTX_ALL
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_,
                                              CLSCTX_ALL, None)
                self._volume_obj = interface.QueryInterface(IAudioEndpointVolume)
                vmin, vmax, _ = self._volume_obj.GetVolumeRange()
                self._vol_range = (vmin, vmax)
                self.backend = "pycaw"
            except Exception:
                self.backend = "fallback"
        elif self.system == "Darwin":
            self.backend = "macos"
        else:
            self.backend = "linux"

    def _set_volume(self, pct: float):
        """Set volume 0-100."""
        pct = max(0, min(100, pct))
        try:
            if self.backend == "pycaw":
                import numpy as np
                vol = np.interp(pct, [0, 100], self._vol_range)
                self._volume_obj.SetMasterVolumeLevel(vol, None)
            elif self.backend == "macos":
                import subprocess
                subprocess.run(["osascript", "-e",
                                f"set volume output volume {int(pct)}"],
                               capture_output=True)
            elif self.backend == "linux":
                import subprocess
                subprocess.run(["amixer", "-q", "sset", "Master",
                                f"{int(pct)}%"], capture_output=True)
        except Exception:
            pass   # graceful fallback — still renders visually

    # ──────────────────────────────────────────────────────────
    def process(self, frame, lm, fingers, h, w):
        tx, ty = lm[4][0], lm[4][1]   # thumb tip
        ix, iy = lm[8][0], lm[8][1]   # index tip

        # Draw connection line
        cv2.line(frame, (tx, ty), (ix, iy), (255, 100, 0), 3)
        cv2.circle(frame, (tx, ty), 10, (255, 180, 0), -1)
        cv2.circle(frame, (ix, iy), 10, (255, 180, 0), -1)

        # Distance → volume
        dist = math.hypot(ix - tx, iy - ty)
        hand_scale = math.hypot(lm[0][0] - lm[9][0],
                                lm[0][1] - lm[9][1]) or 1
        # Normalize distance relative to hand size
        norm = np.interp(dist, [0.1 * hand_scale, 1.2 * hand_scale], [0, 100])
        self._volume_pct = norm
        self._set_volume(norm)

        # Midpoint dot
        mx, my = (tx + ix) // 2, (ty + iy) // 2
        color = (0, 255, 100) if dist < 30 else (255, 100, 0)
        cv2.circle(frame, (mx, my), 8, color, -1)

        self._draw_volume_bar(frame, norm, h, w)
        self._draw_volume_label(frame, norm, mx, my)

    # ──────────────────────────────────────────────────────────
    def _draw_volume_bar(self, frame, pct, h, w):
        bar_x  = w - 80
        bar_top = 100
        bar_bot = h - 100
        bar_h   = bar_bot - bar_top

        # Background
        cv2.rectangle(frame, (bar_x, bar_top),
                       (bar_x + 40, bar_bot), (30, 30, 30), -1)
        cv2.rectangle(frame, (bar_x, bar_top),
                       (bar_x + 40, bar_bot), (80, 80, 80), 2)

        # Fill
        fill_h = int(bar_h * pct / 100)
        fill_y = bar_bot - fill_h
        # Gradient color: green → yellow → red
        g = int(np.interp(pct, [0, 50, 100], [255, 255, 0]))
        r = int(np.interp(pct, [0, 50, 100], [0,   255, 255]))
        cv2.rectangle(frame, (bar_x + 4, fill_y),
                       (bar_x + 36, bar_bot - 2), (0, g, r), -1)

        # Percentage text
        cv2.putText(frame, f"{int(pct)}%",
                    (bar_x - 5, bar_bot + 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 180, 0), 2)
        cv2.putText(frame, "VOL",
                    (bar_x + 2, bar_top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    def _draw_volume_label(self, frame, pct, mx, my):
        label = f"Volume: {int(pct)}%"
        cv2.putText(frame, label, (mx - 50, my - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 200, 50), 2)
