import random
import time

from config import FORWARD_TIME, TURN_TIME, RUN_DURATION_SECONDS
from input_control import hold, random_turn, jump, attack, skip_spam, tap


class TestBot:
    def __init__(self):
        self.start_time = None

    def start(self):
        self.start_time = time.time()

    def should_stop(self) -> bool:
        if self.start_time is None:
            return False
        return (time.time() - self.start_time) >= RUN_DURATION_SECONDS

    def do_intro_skip(self):
        """Agresywnie skipuje intro video i czeka na menu"""
        print("[bot] Skip intro video (agresywny)...")
        
        # Pierwszy pass - spam wszystkich klawiszy przez 15 sekund
        skip_spam(15.0)
        
        print("[bot] Intro powinno być pominięte.")

    def start_new_game(self):
        """Uruchamia nową grę z menu głównego"""
        print("[bot] Nawiguję do New Game...")
        
        # Upewniamy się że jesteśmy w menu (ESC)
        tap("esc", delay=0.5)
        time.sleep(1)
        
        # Gothic - menu główne:
        # Zwykle pierwsze menu to: New Game, Load Game, Options, Exit
        # Klikamy Enter na pierwszej opcji (New Game)
        
        tap("enter", delay=0.5)
        time.sleep(1)
        
        # Jeśli jest wybór trudności - wybieramy pierwszą
        tap("enter", delay=0.5)
        time.sleep(1)
        
        # Możliwe dodatkowe potwierdzenia
        tap("enter", delay=0.5)
        time.sleep(1)
        
        print("[bot] New Game uruchomiony (prawdopodobnie).")

    def try_start_game(self):
        """Stara metoda - zostaje dla kompatybilności"""
        print("[bot] Próba wejścia do gry (legacy)...")
        tap("enter")
        tap("enter")
        tap("enter")
        time.sleep(1.0)

    def do_gameplay_step(self):
        roll = random.random()

        if roll < 0.50:
            print("[bot] Idę do przodu.")
            hold("w", FORWARD_TIME)

        elif roll < 0.70:
            print("[bot] Skręcam.")
            random_turn()
            hold("w", 1.0)

        elif roll < 0.80:
            print("[bot] Skok.")
            jump()

        elif roll < 0.90:
            print("[bot] Atak.")
            attack()

        else:
            print("[bot] Spam skip/dialog.")
            tap("space")
            tap("enter")

        time.sleep(0.2)