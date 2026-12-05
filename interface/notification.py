"""
Notifications for AlertNet (Member 3).

When a new alert arrives:
  * a red warning window shows the alarm type, source device, time and
    confidence
  * sounds/notification.wav is played (a simple beep if that fails)
"""

import os
import subprocess
import sys
import tkinter as tk

SOUND_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sounds",
    "notification.wav"
)


def play_sound(root):
    """Play the warning sound without blocking the window."""
    try:
        if sys.platform.startswith("win"):
            import winsound
            winsound.PlaySound(
                SOUND_FILE,
                winsound.SND_FILENAME | winsound.SND_ASYNC
            )
        elif sys.platform == "darwin":
            subprocess.Popen(["afplay", SOUND_FILE])
        else:
            subprocess.Popen(["aplay", SOUND_FILE])
    except Exception:
        root.bell()  # no sound file / no player: simple system beep


def show_popup(root, alert):
    """Open a small red window with the alert details."""
    window = tk.Toplevel(root)
    window.title("ALERT!")
    window.configure(bg="#cc0000", padx=20, pady=20)
    window.attributes("-topmost", True)

    tk.Label(
        window,
        text="WARNING!",
        font=("Arial", 22, "bold"),
        fg="white",
        bg="#cc0000"
    ).pack()

    confidence = float(alert["confidence"]) * 100
    details = (
        f"Alarm: {alert['alarm_type']}\n"
        f"Source device: {alert['source_device']}\n"
        f"Time: {alert['timestamp']}\n"
        f"Confidence: {confidence:.0f}%"
    )

    tk.Label(
        window,
        text=details,
        font=("Arial", 13),
        fg="white",
        bg="#cc0000",
        justify="left"
    ).pack(pady=10)

    tk.Button(window, text="OK", width=10, command=window.destroy).pack()


def notify(root, alert):
    """Called by the dashboard for every new ACTIVE alert."""
    play_sound(root)
    show_popup(root, alert)
