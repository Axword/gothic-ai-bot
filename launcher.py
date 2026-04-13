import subprocess
import time
import psutil
import pygetwindow as gw
import pyautogui
import cv2
import numpy as np
import mss
import win32gui
import win32con
import win32com.client

from config import (
    GOTHIC_EXE,
    WORKING_DIR,
    WINDOW_TITLE_HINTS,
    GAME_BOOT_TIMEOUT,
    STARTER_TITLE_HINTS,
    PLAY_BUTTON_TEMPLATE,
    TEMPLATE_THRESHOLD,
    STARTER_WAIT_TIME,
    GAME_WAIT_AFTER_PLAY_CLICK,
)


def find_gothic_process():
    for proc in psutil.process_iter(["pid", "name", "exe"]):
        try:
            name = (proc.info["name"] or "").lower()
            exe = (proc.info["exe"] or "").lower()
            if "gothic" in name or "gothic" in exe:
                return proc
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return None


def is_gothic_running() -> bool:
    return find_gothic_process() is not None


def launch_game():
    if is_gothic_running():
        print("[launcher] Gothic już działa.")
        return find_gothic_process()

    print("[launcher] Odpalam GOTHIC.EXE...")
    proc = subprocess.Popen(
        [GOTHIC_EXE],
        cwd=WORKING_DIR,
        shell=False
    )
    print(f"[launcher] PID: {proc.pid}")
    return proc


def _find_window_by_hints(hints, timeout=20):
    for _ in range(timeout * 5):
        titles = gw.getAllTitles()
        for title in titles:
            low = title.lower()
            if any(h.lower() in low for h in hints):
                wins = gw.getWindowsWithTitle(title)
                if wins:
                    return wins[0]
        time.sleep(0.2)
    return None


def focus_window(win):
    try:
        hwnd = win._hWnd

        if win.isMinimized:
            win.restore()
            time.sleep(0.5)

        shell = win32com.client.Dispatch("WScript.Shell")
        shell.SendKeys('%')
        time.sleep(0.1)

        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.BringWindowToTop(hwnd)
        win32gui.SetForegroundWindow(hwnd)
        win32gui.SetActiveWindow(hwnd)

        time.sleep(0.7)
        return True
    except Exception as e:
        print(f"[launcher] focus error: {e}")
        return False


def get_foreground_hwnd():
    return win32gui.GetForegroundWindow()


def is_window_foreground(win) -> bool:
    try:
        return win is not None and win._hWnd == get_foreground_hwnd()
    except Exception:
        return False


def find_template_in_window(win, template_path, threshold=0.8):
    with mss.mss() as sct:
        region = {
            "left": win.left,
            "top": win.top,
            "width": win.width,
            "height": win.height,
        }
        shot = sct.grab(region)
        img = np.array(shot)
        img_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
    if template is None:
        print(f"[launcher] Nie mogę wczytać template: {template_path}")
        return None

    res = cv2.matchTemplate(img_gray, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)

    if max_val >= threshold:
        h, w = template.shape
        cx = win.left + max_loc[0] + w // 2
        cy = win.top + max_loc[1] + h // 2
        return cx, cy, max_val

    return None


def click_play_in_starter():
    print("[launcher] Czekam na GothicStarter...")
    time.sleep(STARTER_WAIT_TIME)

    starter = _find_window_by_hints(STARTER_TITLE_HINTS, timeout=20)
    if not starter:
        print("[launcher] Nie znaleziono GothicStarter.")
        return False

    print(f"[launcher] Znaleziono starter: {starter.title}")

    if not focus_window(starter):
        print("[launcher] Nie udało się sfocusować startera.")
        return False

    for attempt in range(30):
        result = find_template_in_window(
            starter,
            PLAY_BUTTON_TEMPLATE,
            TEMPLATE_THRESHOLD
        )
        if result:
            x, y, conf = result
            print(f"[launcher] PLAY znaleziony, conf={conf:.3f}, klikam ({x}, {y})")
            pyautogui.click(x, y)
            time.sleep(GAME_WAIT_AFTER_PLAY_CLICK)
            return True

        print(f"[launcher] PLAY nie znaleziony, próba {attempt + 1}/30")
        time.sleep(0.5)

    print("[launcher] Nie udało się znaleźć PLAY.")
    return False


def find_game_window():
    return _find_window_by_hints(WINDOW_TITLE_HINTS, timeout=GAME_BOOT_TIMEOUT)


def focus_game_window():
    win = find_game_window()
    if not win:
        print("[launcher] Nie znaleziono okna gry.")
        return None

    if focus_window(win):
        print(f"[launcher] Focus na oknie gry: {win.title}")
        return win

    return None