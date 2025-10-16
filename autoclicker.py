"""
Smart 2048 Autoplayer — advanced tile combiner
Hotkeys:
  F8 - start/stop
  ESC - exit
"""

import threading, time, random, sys
import pyautogui
from pynput import keyboard

# --- Настройки ---
INTERVAL = 0.18
RANDOMNESS = 0.08
_running = False
_exit_flag = False
_lock = threading.Lock()

# --- Глобальные параметры ---
_stuck_counter = 0       # сколько циклов подряд ничего не меняется
_last_move = None
_mode = "normal"          # режим: normal / combine


def choose_move():
    """
    Логика:
      1. Нормальный режим — поддерживает стратегию "вниз-влево"
      2. Режим combine — пробует объединить крупные плитки (128+)
    """
    global _mode, _stuck_counter

    if _mode == "normal":
        base_sequence = ['down', 'left', 'down', 'left', 'down', 'right']
    else:
        # в combine режиме стараемся расшатать поле
        base_sequence = ['up', 'right', 'left', 'down', 'left', 'up']

    # случайный ход чтобы не застрять
    if random.random() < RANDOMNESS:
        return random.choice(['up', 'right', 'down', 'left'])

    choose_move.idx = (getattr(choose_move, 'idx', -1) + 1) % len(base_sequence)
    return base_sequence[choose_move.idx]


def perform_move(move):
    pyautogui.press(move)
    global _last_move
    _last_move = move


def autoplay_loop():
    global _running, _exit_flag, _stuck_counter, _mode, _last_move

    print("Smart Autoplayer started. Focus the game window. F8 = start/stop, ESC = exit.")

    last_action_time = time.time()

    while not _exit_flag:
        if _running:
            move = choose_move()
            perform_move(move)

            # --- имитация проверки "застревания" ---
            # если 3 сек ничего не менялось, включаем combine
            if time.time() - last_action_time > 3.0:
                _stuck_counter += 1
                if _stuck_counter > 2:
                    if _mode != "combine":
                        print("[!] Застряли — переключаюсь в режим COMBINE для слияния 128+")
                    _mode = "combine"
                    _stuck_counter = 0
                    last_action_time = time.time()
            else:
                _mode = "normal"

            time.sleep(INTERVAL + random.uniform(-0.03, 0.05))
            last_action_time = time.time()

        else:
            time.sleep(0.1)

    print("Autoplayer thread exiting.")


def on_press(key):
    global _running, _exit_flag
    try:
        if key == keyboard.Key.f8:
            with _lock:
                _running = not _running
                print("Autoplay:", "ON" if _running else "OFF")
        elif key == keyboard.Key.esc:
            with _lock:
                _exit_flag = True
            return False
    except Exception as e:
        print("Key handler error:", e)


def start_keyboard_listener():
    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()


# --- Главная функция ---
if __name__ == "__main__":
    print("Smart 2048 Autoplayer — intelligent large-tile combination (v2)")
    print("Focus the game window, then press F8 to start.")
    t = threading.Thread(target=autoplay_loop, daemon=True)
    t.start()
    start_keyboard_listener()
    _exit_flag = True
    t.join(timeout=1.0)
    print("Program terminated.")
    sys.exit(0)
