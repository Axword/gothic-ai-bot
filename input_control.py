import ctypes
import time
import random

from config import ACTION_DELAY
from launcher import find_game_window, is_window_foreground

SendInput = ctypes.windll.user32.SendInput

PUL = ctypes.POINTER(ctypes.c_ulong)

INPUT_KEYBOARD = 1
KEYEVENTF_SCANCODE = 0x0008
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_EXTENDEDKEY = 0x0001


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT)]


class INPUT(ctypes.Structure):
    _anonymous_ = ("ii",)
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("ii", INPUT_UNION),
    ]


SCANCODES = {
    "esc": 0x01,
    "space": 0x39,
    "enter": 0x1C,
    "ctrl": 0x1D,
    "w": 0x11,
    "a": 0x1E,
    "s": 0x1F,
    "d": 0x20,
    "up": 0x48,
    "down": 0x50,
    "left": 0x4B,
    "right": 0x4D,
}

EXTENDED_KEYS = {"left", "right", "up", "down"}


def can_send_input() -> bool:
    win = find_game_window()
    if not win:
        return False
    return is_window_foreground(win)


def _send_key(scan_code, key_up=False, extended=False):
    extra = ctypes.c_ulong(0)
    flags = KEYEVENTF_SCANCODE

    if extended:
        flags |= KEYEVENTF_EXTENDEDKEY
    if key_up:
        flags |= KEYEVENTF_KEYUP

    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp.ki = KEYBDINPUT(
        wVk=0,
        wScan=scan_code,
        dwFlags=flags,
        time=0,
        dwExtraInfo=ctypes.pointer(extra),
    )
    SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))


def key_down(key: str):
    if not can_send_input():
        print(f"[input] blocked key_down({key}) - Gothic nie jest aktywny")
        return
    key = key.lower()
    _send_key(SCANCODES[key], key_up=False, extended=(key in EXTENDED_KEYS))


def key_up(key: str):
    if not can_send_input():
        print(f"[input] blocked key_up({key}) - Gothic nie jest aktywny")
        return
    key = key.lower()
    _send_key(SCANCODES[key], key_up=True, extended=(key in EXTENDED_KEYS))


def tap(key: str, delay: float = ACTION_DELAY):
    if not can_send_input():
        print(f"[input] blocked tap({key}) - Gothic nie jest aktywny")
        return False

    key = key.lower()
    print(f"[input] tap({key})")
    _send_key(SCANCODES[key], key_up=False, extended=(key in EXTENDED_KEYS))
    time.sleep(0.03)
    _send_key(SCANCODES[key], key_up=True, extended=(key in EXTENDED_KEYS))
    time.sleep(delay)
    return True


def hold(key: str, seconds: float):
    if not can_send_input():
        print(f"[input] blocked hold({key}) - Gothic nie jest aktywny")
        return False

    key = key.lower()
    print(f"[input] hold({key}, {seconds})")
    _send_key(SCANCODES[key], key_up=False, extended=(key in EXTENDED_KEYS))
    time.sleep(seconds)
    _send_key(SCANCODES[key], key_up=True, extended=(key in EXTENDED_KEYS))
    time.sleep(ACTION_DELAY)
    return True


def press_many(keys, delay: float = ACTION_DELAY):
    for key in keys:
        tap(key, delay=delay)


def random_turn():
    direction = random.choice(["left", "right"])
    tap(direction)


def jump():
    tap("space")


def attack():
    tap("ctrl")


def skip_spam(seconds: float = 5.0):
    start = time.time()
    while time.time() - start < seconds:
        if not can_send_input():
            time.sleep(0.1)
            continue

        tap("esc", delay=0.03)
        tap("space", delay=0.03)
        tap("enter", delay=0.03)
        time.sleep(0.08)