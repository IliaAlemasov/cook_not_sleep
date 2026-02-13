#!/usr/bin/env python3
"""
🐓 Петушок — антизасыпалка мыши
Версия 3.1 — исправлен глобальный выход
"""

import sys
import time
import math
import random
import threading
import os

import pyautogui
import pyttsx3
from pynput import keyboard

# ============================================================================
# КОНФИГУРАЦИЯ
# ============================================================================
SPEED_RANGE = (200, 800)
DISTANCE_RANGE = (5, 50)
PAUSE_RANGE = (3, 29)
EDGE_MARGIN = 20

# ============================================================================
# ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ
# ============================================================================
SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()
CENTER_X, CENTER_Y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2

_tts_engine = None
_tts_lock = threading.Lock()
exit_event = threading.Event()   # сигнал для завершения

def get_tts_engine():
    global _tts_engine
    with _tts_lock:
        if _tts_engine is None:
            try:
                _tts_engine = pyttsx3.init()
                _tts_engine.setProperty('rate', 200)
                _tts_engine.setProperty('volume', 0.9)
            except Exception as e:
                print(f"❌ Голос не работает: {e}")
                _tts_engine = None
        return _tts_engine

def speak(text: str):
    def _speak():
        engine = get_tts_engine()
        if engine is None:
            print(f"[Голос]: {text}")
            return
        try:
            with _tts_lock:
                engine.say(text)
                engine.runAndWait()
        except Exception as e:
            print(f"❌ Ошибка голоса: {e}")
    threading.Thread(target=_speak, daemon=True).start()

# ============================================================================
# ФУНКЦИИ ДВИЖЕНИЯ
# ============================================================================
def random_speed() -> float:
    return random.uniform(*SPEED_RANGE)

def random_distance() -> int:
    return random.randint(*DISTANCE_RANGE)

def random_angle() -> float:
    return random.uniform(0, 360)

def move_mouse(dx: int, dy: int, speed_px_per_sec: float):
    distance = math.hypot(dx, dy)
    if distance == 0:
        return
    duration = distance / speed_px_per_sec
    duration = max(duration, 0.01)
    pyautogui.moveRel(dx, dy, duration=duration, _pause=False)

def is_near_edge(x: int, y: int) -> bool:
    return (x <= EDGE_MARGIN or x >= SCREEN_WIDTH - EDGE_MARGIN or
            y <= EDGE_MARGIN or y >= SCREEN_HEIGHT - EDGE_MARGIN)

def return_to_center():
    cx, cy = pyautogui.position()
    dx = CENTER_X - cx
    dy = CENTER_Y - cy
    if dx != 0 or dy != 0:
        move_mouse(dx, dy, sum(SPEED_RANGE) / 2)
        print("🎯 Возврат в центр экрана")

# ============================================================================
# ЦИКЛ ДВИЖЕНИЯ (ГЛАВНЫЙ ПОТОК)
# ============================================================================
def run_forever():
    speak("петушок работает")
    print("🐓 Петушок работает. Для остановки нажми Ctrl+C (глобально).")

    while not exit_event.is_set():
        try:
            dist = random_distance()
            angle = random_angle()
            speed = random_speed()
            pause = random.uniform(*PAUSE_RANGE)

            rad = math.radians(angle)
            dx = int(dist * math.cos(rad))
            dy = int(dist * math.sin(rad))

            move_mouse(dx, dy, speed)
            print(f"➡️  Движение: dx={dx}, dy={dy}, speed={speed:.0f} px/сек, пауза={pause:.1f}с")

            x, y = pyautogui.position()
            if is_near_edge(x, y):
                print("⚠️  Мышь у края экрана")
                return_to_center()

            # Ждём паузу, но с проверкой флага каждые 0.5 сек
            for _ in range(int(pause * 2)):
                if exit_event.is_set():
                    break
                time.sleep(0.5)

        except Exception as e:
            print(f"❌ Ошибка: {e}")
            time.sleep(1)

    # Завершение
    print("\n👋 Получен сигнал завершения. Останавливаемся...")
    speak("петушок умер")
    # Дадим время голосу начать
    time.sleep(0.5)
    sys.exit(0)

# ============================================================================
# ГЛОБАЛЬНЫЙ СЛУШАТЕЛЬ CTRL+C
# ============================================================================
def on_press(key):
    try:
        if hasattr(key, 'char') and key.char == '\x03':  # Ctrl+C
            print("\n💀 Глобальный Ctrl+C — сигнал завершения")
            exit_event.set()   # говорим циклу остановиться
            # Не делаем sys.exit здесь, чтобы голос успел из главного потока
    except Exception as e:
        print(f"Ошибка слушателя: {e}")

def start_global_listener():
    listener = keyboard.Listener(on_press=on_press)
    listener.daemon = True
    listener.start()
    return listener

# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================
def main():
    print("=" * 60)
    print("🐓 ПЕТУШОК — антизасыпалка мыши (ультра-лайт)")
    print("=" * 60)
    print(f"🖥️  Экран: {SCREEN_WIDTH}x{SCREEN_HEIGHT}, центр: {CENTER_X},{CENTER_Y}")
    print("\n🚀 Мышь начнёт двигаться автоматически.")
    print("💀 Остановка только по Ctrl+C (глобально, даже из свёрнутого окна).")
    print("=" * 60)

    get_tts_engine()
    start_global_listener()
    run_forever()

if __name__ == "__main__":
    pyautogui.FAILSAFE = False
    pyautogui.PAUSE = 0
    main()