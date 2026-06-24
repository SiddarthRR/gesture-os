# 🔥 GestureOS — AI-Powered Gesture Control System

> Control your computer with just your hands. No mouse. No keyboard. Pure AI.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-green)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10%2B-orange)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

---

## 🚀 What Is GestureOS?

GestureOS is a real-time AI gesture control system that turns your webcam into a
full human-computer interaction interface. Using MediaPipe hand tracking + OpenCV,
it maps hand gestures to OS-level controls — mouse, volume, drawing, media, and
presentation control — all rendered through a cinematic HUD.

---

## ✨ Features

| Module | What It Does | Key Gestures |
|---|---|---|
| 🖱 **Virtual Mouse** | Move cursor, click, scroll, drag | ☝ Move · Pinch Click · ✌ Scroll · ✊ Drag |
| 🔊 **Volume Control** | Adjust system volume | Thumb↔Index distance |
| 🎨 **Air Canvas** | Draw in the air | ☝ Draw · ✌ Erase · 👍 Clear · 3-fingers Color |
| 🎵 **Media Controller** | Control music/video playback | ✋ Pause · Swipe Skip · ✊ Mute |
| 📊 **Presentation** | Navigate slides, laser pointer | ✌ Swipe · ✊ Laser · ✋ Start/Stop |

---

## 🛠 Requirements

- **Python 3.8 or above**
- **Webcam** (built-in or USB)
- **OS**: Windows 10/11, macOS 12+, Ubuntu 20.04+

---

## ⚡ Quick Start

### Step 1 — Clone / unzip the project

```bash
cd GestureOS
```

### Step 2 — Install dependencies

```bash
python setup.py
```

Or manually:

```bash
pip install -r requirements.txt
```

On Windows, if `pycaw` or `comtypes` are missing, install them separately:
```bash
pip install pycaw comtypes
```

### Step 3 — Launch

```bash
python main.py
```

---

## 🎮 Controls

### Mode Switching

| Method | Action |
|---|---|
| Press **1** | Switch to Mouse Mode |
| Press **2** | Switch to Volume Mode |
| Press **3** | Switch to Canvas Mode |
| Press **4** | Switch to Media Mode |
| Press **5** | Switch to Slides Mode |
| **Open Palm** (hold 1.5s) | Cycle to next mode |
| **Q** or **ESC** | Quit |

---

### 🖱 Mode 1: Virtual Mouse

| Gesture | Action |
|---|---|
| ☝ Index finger only | Move cursor |
| Pinch (thumb + index close) | Left click |
| ✌ Two fingers | Scroll up/down |
| ✊ Closed fist | Click and drag |

> **Tip:** Stay within the green rectangle zone for best tracking accuracy.

---

### 🔊 Mode 2: Volume Control

| Gesture | Action |
|---|---|
| Thumb + Index spread apart | Increase volume |
| Thumb + Index pinched together | Decrease volume |

A real-time volume bar is shown on the right side of the screen.

> Works on: Windows (pycaw), macOS (osascript), Linux (amixer)

---

### 🎨 Mode 3: Air Canvas

| Gesture | Action |
|---|---|
| ☝ Index finger only | Draw |
| ✌ Peace sign | Erase |
| 3 fingers | Cycle paint color |
| 👍 Thumbs up | Clear canvas |
| ✋ Open palm | Lift pen (stop drawing) |

7 colors available: Cyan, Magenta, Green, Yellow, Orange, Blue, White

---

### 🎵 Mode 4: Media Controller

| Gesture | Action |
|---|---|
| ✋ Open palm | Play / Pause |
| ✊ Closed fist | Mute / Unmute |
| 👍 Thumbs up | Volume Up |
| 🤙 Pinky | Volume Down |
| Swipe right | Next track |
| Swipe left | Previous track |

---

### 📊 Mode 5: Presentation Controller

| Gesture | Action |
|---|---|
| ✌ Swipe right | Next slide |
| ✌ Swipe left | Previous slide |
| ✋ Open palm | Start / End slideshow (F5 / Esc) |
| ✊ Closed fist | Toggle laser pointer mode |
| 👍 Thumbs up | Blank screen (B key) |

---

## 🏗 Architecture

```
Webcam Input
     │
     ▼
Hand Landmark Detection (MediaPipe)
     │
     ▼
Gesture Recognition Engine
(Pure geometric logic on 21 landmarks)
     │
     ▼
Action Mapping System
     │
  ┌──┴──────────────────────────────┐
  │                                 │
  ▼                                 ▼
OS Control                    Canvas Overlay
(pyautogui / pycaw /         (OpenCV drawing on
 osascript / amixer)          frame buffer)
```

---

## 📁 Project Structure

```
GestureOS/
├── main.py                  ← Entry point
├── setup.py                 ← Dependency installer
├── requirements.txt
│
├── core/
│   ├── hand_tracker.py      ← MediaPipe hand detection
│   └── gesture_engine.py    ← Gesture classification
│
├── modules/
│   ├── virtual_mouse.py     ← Mouse control
│   ├── volume_control.py    ← Volume control
│   ├── air_canvas.py        ← Air drawing
│   ├── media_controller.py  ← Media keys
│   └── presentation_controller.py ← Slide control
│
├── ui/
│   └── hud.py               ← Futuristic HUD overlay
│
└── utils/
    └── fps_counter.py       ← Rolling FPS tracker
```

---

## 🧠 How It Works (For Interviews)

1. **MediaPipe** detects 21 hand landmarks per frame at ~30fps
2. **GestureEngine** classifies gestures geometrically — no ML training needed
3. **Action Mapper** routes gestures to the correct module
4. **pyautogui / pycaw / osascript** execute OS-level commands
5. **OpenCV** renders the live camera feed + HUD overlay

> Sub-30ms gesture response at 60fps on modern hardware.

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| Camera not found | Change `cv2.VideoCapture(0)` to `(1)` in `main.py` |
| Volume not working on Linux | `sudo apt install alsa-utils` |
| `pycaw` error on Windows | `pip install pycaw comtypes --upgrade` |
| Low FPS | Reduce camera resolution in `main.py` (try 640×480) |
| `pyautogui` fails on Linux | `sudo apt install python3-xlib scrot` |
| Permission denied (macOS) | Enable Accessibility + Screen Recording in System Preferences |

---

## 🏆 Tech Stack

| Technology | Purpose |
|---|---|
| MediaPipe | Real-time hand landmark detection |
| OpenCV | Frame capture, rendering, overlays |
| pyautogui | Cross-platform mouse/keyboard control |
| pycaw | Windows audio volume API |
| NumPy | Coordinate math, interpolation |

---

## 💡 Ideas to Extend

- [ ] Gesture recorder — save custom gestures to JSON
- [ ] Mini gesture game (fruit slicing / pong)
- [ ] Voice assistant integration
- [ ] Face recognition login
- [ ] Multi-hand collaborative drawing
- [ ] Web UI dashboard (Flask + Socket.IO)

---

## 📸 Demo Tips

1. Ensure good lighting (face the light source, don't backlight)
2. Keep hand 40–80cm from camera
3. Start in Mouse Mode to show the most immediate wow factor
4. Canvas Mode is the most visually impressive for audiences
5. Record your demo at 60fps for smooth playback

---

*Built with ❤️ using MediaPipe + OpenCV — GestureOS v1.0*
