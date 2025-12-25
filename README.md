# Drowsiness detector (simple camera test)

This small script opens a webcam and displays frames in a window. It's a starting point for a drowsiness-detection project.

Requirements
- Python 3.8+
- OpenCV (install from pip):

```powershell
py -m pip install -r requirements.txt
```

Run

```powershell
py drowsiness_detector.py       # use default camera index 0
py drowsiness_detector.py -c 1  # use camera index 1
```

Press `q` in the video window to quit.

Troubleshooting
- If the camera doesn't open, try different camera indices (0, 1, 2).
- On Windows, some webcams work better with the DirectShow backend. The script attempts `cv2.CAP_DSHOW` if the default open fails.
- Ensure no other app is using the camera (Teams/Zoom/etc.).
