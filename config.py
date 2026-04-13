from pathlib import Path

GOTHIC_EXE = r"C:\Program Files (x86)\Steam\steamapps\common\Gothic\system\GOTHIC.exe"
WORKING_DIR = str(Path(GOTHIC_EXE).parent)
GOTHIC_ARGS = []

# t
WINDOW_TITLE_HINTS = [
    "Gothic",
]

SAVE_DIR = r"C:\Program Files (x86)\Steam\steamapps\common\Gothic\Saves"
# === STARTER ===
STARTER_TITLE_HINTS = [
    "GothicStarter",
    "Gothic Starter",
]

PLAY_BUTTON_TEMPLATE = "play-screen.png"
TEMPLATE_THRESHOLD = 0.85
STARTER_WAIT_TIME = 1
GAME_WAIT_AFTER_PLAY_CLICK = 5

# === TIMER ===
GAME_BOOT_TIMEOUT = 30
AFTER_LAUNCH_WAIT = 5  # Zwiększone z 3 do 5
MENU_NAV_WAIT = 0.5  # Zwiększone z 0.3
ACTION_DELAY = 0.08
SCREENSHOT_INTERVAL = 0.2

# === TEST ===
FORWARD_TIME = 2.0
TURN_TIME = 0.5
JUMP_TIME = 0.1

USE_FULLSCREEN_CAPTURE = True

# === SKIP / MENU ===
PRESS_ESC_TO_SKIP = True
PRESS_ENTER_TO_CONFIRM = True
PRESS_SPACE_TO_SKIP_DIALOG = True

# === TEST PLAY ===
ENABLE_RANDOM_PLAY = True
ENABLE_SCREEN_DEBUG = True
RUN_DURATION_SECONDS = 120  # Zwiększone do 2 minut

# === SAFE MODE ===
FAILSAFE_MOUSE_CORNER = True