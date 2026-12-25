"""Программа-пустышка для показа: занимает процессор, больше ничего не делает.

Закрывается крестиком, как любая обычная программа.
"""
import ctypes
import os
import threading
import tkinter as tk
import zlib

ANTEIL = 0.6   # сколько ядер занять. Больше не нужно, иначе задёргается видеозвонок


def rechnen():
    block = bytes(8_000_000)
    while True:
        zlib.compress(block)          # считает мимо замка Python (GIL), поэтому несколько потоков займут несколько ядер


# Низкий приоритет: важные программы, например звонок, получают процессор первыми.
kernel32 = ctypes.WinDLL("kernel32")
kernel32.GetCurrentProcess.restype = ctypes.c_void_p
kernel32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), 0x4000)

for _ in range(max(1, int((os.cpu_count() or 2) * ANTEIL))):
    threading.Thread(target=rechnen, daemon=True).start()

ctypes.WinDLL("shcore").SetProcessDpiAwareness(1)         # чёткие буквы на экранах с увеличением
fenster = tk.Tk()
fenster.title("Stromfresser")
fenster.geometry("360x150+60+60")
fenster.resizable(False, False)
tk.Label(fenster, text="Stromfresser", font=("Segoe UI", 18, "bold")).pack(pady=(26, 4))
tk.Label(fenster, text="Ich rechne und rechne und rechne …", font=("Segoe UI", 11)).pack()
fenster.mainloop()
os._exit(0)
