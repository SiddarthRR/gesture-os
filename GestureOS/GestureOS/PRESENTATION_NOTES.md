GestureOS — Presentation Notes

Quick Run (after installing requirements):

Windows:
```
python setup.py
python main.py
```

macOS / Linux:
```
python setup.py
python main.py
```

Demo flow:
- Start the app (`main.py`) with webcam available.
- Switch modes with keys `1`..`5` or use open-palm hold to cycle modes.
- Mode map:
  - 1: Virtual Mouse — index to move, pinch to click, fist to drag
  - 2: Volume — thumb-index distance
  - 3: Air Canvas — index to draw, peace to erase, 3-fingers to change color
  - 4: Media — open palm play/pause, swipe for next/prev
  - 5: Slides — open palm start/stop, peace swipe slides

Presentation tips:
- Use a plain background and good lighting for best hand tracking.
- Use the right hand by default; left-hand works for many gestures but thumb logic may differ.
- If tracking is jittery, step back a little or increase webcam resolution.

Known limitations:
- Left-hand thumb detection uses a simpler heuristic and may misclassify in some poses.
- `mediapipe` and `numpy` versions can be sensitive; use pinned versions in `requirements.txt`.

Files added for the demo:
- `PRESENTATION_NOTES.md` — this file
- `run_demo.bat` — quick Windows launcher

Good luck with the presentation — tell me if you want a short demo GIF or a slide-ready summary.
