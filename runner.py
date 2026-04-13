import time

from launcher import launch_game, focus_game_window, click_play_in_starter
from screen_state import ScreenReader
from bot_logic import TestBot
from save_reader import SaveReader
from config import AFTER_LAUNCH_WAIT


class GameRunner:
    def __init__(self):
        self.screen = ScreenReader()
        self.bot = TestBot()
        self.save_reader = SaveReader()

    def boot(self):
        print("[runner] Boot start")
        launch_game()

        print("[runner] Czekam chwilę na starter...")
        time.sleep(1)

        if not click_play_in_starter():
            print("[runner] Nie udało się kliknąć Play The Game.")
            return False

        print(f"[runner] Czekam {AFTER_LAUNCH_WAIT}s aż Gothic się odpali...")
        time.sleep(AFTER_LAUNCH_WAIT)

        # Czekamy dłużej na załadowanie Gothica po intro video
        print("[runner] Czekam na pełne załadowanie Gothica (intro video)...")
        time.sleep(10)  # Dodatkowy czas na intro video

        if not focus_game_window():
            print("[runner] Nie udało się ustawić focusa na grze.")
            return False

        print("[runner] Boot OK")
        return True

    def prepare(self):
        print("[runner] Prepare start")

        try:
            self.screen.save_debug_frame("boot")
        except Exception as e:
            print(f"[runner] save_debug_frame boot failed: {e}")

        # Zwiększamy czas skipowania intro
        try:
            print("[runner] Skipuję intro video...")
            self.bot.do_intro_skip()
            time.sleep(2)
            # Drugi pass skipowania - na wszelki wypadek
            self.bot.do_intro_skip()
        except Exception as e:
            print(f"[runner] do_intro_skip failed: {e}")

        try:
            self.screen.save_debug_frame("after_intro_skip")
        except Exception as e:
            print(f"[runner] save_debug_frame after_intro_skip failed: {e}")

        # Czekamy aż menu się załaduje
        print("[runner] Czekam na menu główne...")
        time.sleep(3)

        try:
            # Próbujemy wejść do gry - New Game
            print("[runner] Próbuję uruchomić New Game...")
            self.bot.start_new_game()
        except Exception as e:
            print(f"[runner] start_new_game failed: {e}")

        try:
            self.screen.save_debug_frame("after_start_game")
        except Exception as e:
            print(f"[runner] save_debug_frame after_start_game failed: {e}")

        # Czekamy na załadowanie gry
        print("[runner] Czekam na załadowanie świata...")
        time.sleep(5)

        try:
            save_info = self.save_reader.inspect_latest_save()
            print("[runner] Save info:", save_info)
        except Exception as e:
            print(f"[runner] save_reader failed: {e}")

        print("[runner] Prepare done")

    def loop(self):
        self.bot.start()
        print("[runner] Start pętli testowej.")

        while not self.bot.should_stop():
            try:
                self.bot.do_gameplay_step()
            except Exception as e:
                print(f"[runner] gameplay step failed: {e}")
                time.sleep(0.5)

            # Rzadziej skipujemy - co 10 sekund zamiast co 5
            try:
                if int(time.time()) % 10 == 0:
                    tap("space", delay=0.05)  # Skip dialogów
            except Exception as e:
                print(f"[runner] dialog skip in loop failed: {e}")

        print("[runner] Koniec testu.")

    def run(self):
        if not self.boot():
            return
        self.prepare()
        self.loop()