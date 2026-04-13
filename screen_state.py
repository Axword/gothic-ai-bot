import time
from pathlib import Path

import mss
import numpy as np
from PIL import Image

from config import ENABLE_SCREEN_DEBUG

DEBUG_DIR = Path("debug_frames")
DEBUG_DIR.mkdir(exist_ok=True)


class ScreenReader:
    def __init__(self):
        self.sct = mss.mss()

    def grab(self):
        monitor = self.sct.monitors[1]
        shot = self.sct.grab(monitor)
        img = Image.frombytes("RGB", shot.size, shot.rgb)
        return img

    def grab_np(self):
        img = self.grab()
        return np.array(img)

    def save_debug_frame(self, prefix="frame"):
        if not ENABLE_SCREEN_DEBUG:
            return
        img = self.grab()
        path = DEBUG_DIR / f"{prefix}_{int(time.time() * 1000)}.png"
        img.save(path)

    def mean_brightness(self) -> float:
        arr = self.grab_np()
        return float(arr.mean())

    def is_mostly_black(self, threshold: float = 15.0) -> bool:
        return self.mean_brightness() < threshold