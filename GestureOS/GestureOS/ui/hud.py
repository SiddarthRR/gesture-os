"""
ui/hud.py
Draws the GestureOS Heads-Up Display (HUD) on each frame.
Jarvis / sci-fi aesthetic: dark overlay, neon lines, mode panel.
"""

import cv2
import numpy as np
import time


class HUD:
    def __init__(self):
        self._start_time = time.time()
        self._boot_done  = False

    # ──────────────────────────────────────────────────────────
    def draw(self, frame, mode_name: str, mode_color: tuple,
             fps: float, modes: dict):
        h, w = frame.shape[:2]

        # ── Top bar ──────────────────────────────
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 55), (0, 0, 0), -1)
        frame[:] = cv2.addWeighted(overlay, 0.55, frame, 0.45, 0)

        # Logo
        cv2.putText(frame, "GESTURE", (15, 35),
                    cv2.FONT_HERSHEY_DUPLEX, 1.0, (0, 255, 200), 2)
        cv2.putText(frame, "OS", (155, 35),
                    cv2.FONT_HERSHEY_DUPLEX, 1.0, mode_color, 2)

        # FPS
        fps_color = (0, 255, 80) if fps > 20 else (0, 180, 255) if fps > 10 else (0, 50, 255)
        cv2.putText(frame, f"FPS: {int(fps)}", (w - 120, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, fps_color, 2)

        # Top separator line
        cv2.line(frame, (0, 56), (w, 56), mode_color, 1)

        # ── Mode panel (right side) ───────────────
        panel_x = w - 175
        panel_y = 75
        panel_h = len(modes) * 36 + 20

        overlay2 = frame.copy()
        cv2.rectangle(overlay2,
                      (panel_x - 10, panel_y - 5),
                      (w - 5, panel_y + panel_h),
                      (0, 0, 0), -1)
        frame[:] = cv2.addWeighted(overlay2, 0.5, frame, 0.5, 0)
        cv2.rectangle(frame,
                      (panel_x - 10, panel_y - 5),
                      (w - 5, panel_y + panel_h),
                      (60, 60, 60), 1)

        cv2.putText(frame, "MODES", (panel_x, panel_y + 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

        icons = {0: "🖱", 1: "🔊", 2: "🎨", 3: "🎵", 4: "📊"}
        for idx, name in modes.items():
            y = panel_y + 32 + idx * 36
            is_active = (name == mode_name)
            color = mode_color if is_active else (80, 80, 80)
            prefix = "▶ " if is_active else "  "
            label = f"{prefix}{idx+1}. {name}"
            thickness = 2 if is_active else 1
            cv2.putText(frame, label, (panel_x, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, thickness)
            if is_active:
                cv2.line(frame,
                         (panel_x - 8, y + 4),
                         (panel_x - 8, y - 14),
                         mode_color, 2)

        # ── Current mode badge (top-center) ───────
        badge_text = f"[ {mode_name} MODE ]"
        tx = w // 2 - len(badge_text) * 7
        cv2.putText(frame, badge_text, (tx, 38),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, mode_color, 2)

        # ── Bottom bar ────────────────────────────
        cv2.line(frame, (0, h - 30), (w, h - 30), (40, 40, 40), 1)
        runtime = int(time.time() - self._start_time)
        rt_str  = f"Runtime: {runtime//60:02d}:{runtime%60:02d}"
        cv2.putText(frame, rt_str, (15, h - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (80, 80, 80), 1)

        switch_hint = "✋ Open Palm (hold) → Switch Mode   |   Keys: 1-5 Switch  Q Quit"
        cv2.putText(frame, switch_hint, (160, h - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (80, 80, 80), 1)

        # ── Corner brackets ───────────────────────
        self._draw_corner_brackets(frame, h, w, mode_color)

    # ──────────────────────────────────────────────────────────
    def _draw_corner_brackets(self, frame, h, w, color, size=30, thickness=2):
        corners = [
            # top-left
            [(0, size), (0, 0), (size, 0)],
            # top-right
            [(w - size, 0), (w, 0), (w, size)],
            # bottom-left
            [(0, h - size), (0, h), (size, h)],
            # bottom-right
            [(w - size, h), (w, h), (w, h - size)],
        ]
        for pts in corners:
            for i in range(len(pts) - 1):
                cv2.line(frame, pts[i], pts[i+1], color, thickness)
