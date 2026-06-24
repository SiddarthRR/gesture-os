"""
GestureOS - AI-Powered Gesture Control System
Main entry point
"""

import cv2
import sys
import time
import numpy as np
from core.hand_tracker import HandTracker
from core.gesture_engine import GestureEngine
from modules.virtual_mouse import VirtualMouse
from modules.volume_control import VolumeControl
from modules.air_canvas import AirCanvas
from modules.media_controller import MediaController
from modules.presentation_controller import PresentationController
from ui.hud import HUD
from utils.fps_counter import FPSCounter

# ─────────────────────────────────────────
#  MODE DEFINITIONS
# ─────────────────────────────────────────
MODES = {
    0: "MOUSE",
    1: "VOLUME",
    2: "CANVAS",
    3: "MEDIA",
    4: "SLIDES",
}

MODE_COLORS = {
    "MOUSE":  (0, 255, 200),
    "VOLUME": (255, 100, 0),
    "CANVAS": (200, 0, 255),
    "MEDIA":  (0, 180, 255),
    "SLIDES": (50, 255, 50),
}

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("\n⚠ Unable to open webcam. Please check camera connection and permissions.")
        return
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 30)

    tracker   = HandTracker()
    gesture   = GestureEngine()
    mouse     = VirtualMouse()
    volume    = VolumeControl()
    canvas    = AirCanvas()
    media     = MediaController()
    slides    = PresentationController()
    hud       = HUD()
    fps_ctr   = FPSCounter()

    current_mode = 0
    mode_switch_cooldown = 0
    open_palm_start = None

    print("\n╔══════════════════════════════════════╗")
    print("║        GestureOS  v1.0  🔥           ║")
    print("╠══════════════════════════════════════╣")
    print("║  Q / ESC  →  Quit                    ║")
    print("║  1-5      →  Switch mode manually    ║")
    print("║  Modes: Mouse | Volume | Canvas       ║")
    print("║          Media | Slides               ║")
    print("╚══════════════════════════════════════╝\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        # ── Hand detection ──────────────────────
        hands_data = tracker.find_hands(frame, draw=True)
        fps = fps_ctr.update()

        mode_name = MODES[current_mode]
        mode_color = MODE_COLORS[mode_name]

        # ── Keyboard shortcuts ───────────────────
        key = cv2.waitKey(1) & 0xFF
        now = time.time()
        if key in (ord('q'), 27):
            break
        if ord('1') <= key <= ord('5'):
            current_mode = key - ord('1')
            mode_switch_cooldown = now
            open_palm_start = None

        # ── Process gestures per mode ────────────
        if hands_data:
            lm = hands_data[0]["landmarks"]
            hand_side = hands_data[0].get("side", "Right")
            fingers = gesture.fingers_up(lm, hand_side)
            g_name  = gesture.classify(lm, fingers)

            # Auto mode switch via continuous open-palm hold
            if fingers == [1, 1, 1, 1, 1]:
                if open_palm_start is None:
                    open_palm_start = now
                elif now - open_palm_start > 1.5 and now - mode_switch_cooldown > 1.5:
                    current_mode = (current_mode + 1) % len(MODES)
                    mode_switch_cooldown = now
                    open_palm_start = now
            else:
                open_palm_start = None

            if mode_name == "MOUSE":
                mouse.process(frame, lm, fingers, h, w)

            elif mode_name == "VOLUME":
                volume.process(frame, lm, fingers, h, w)

            elif mode_name == "CANVAS":
                canvas.process(frame, lm, fingers, h, w)

            elif mode_name == "MEDIA":
                media.process(frame, lm, fingers, g_name, h, w)

            elif mode_name == "SLIDES":
                slides.process(frame, lm, fingers, g_name, h, w)

        # Canvas overlay
        if mode_name == "CANVAS":
            frame = canvas.overlay(frame)

        # ── HUD ──────────────────────────────────
        hud.draw(frame, mode_name, mode_color, fps, MODES)

        cv2.imshow("GestureOS", frame)

    cap.release()
    cv2.destroyAllWindows()
    print("\n[GestureOS] Session ended. Goodbye! 👋")

if __name__ == "__main__":
    main()
