"""Всё, что происходит до самого бота: маленькое окошко, проверка прав, запуск.

Этим пользуются и установка (einrichten.py), и значок на рабочем столе (start.pyw).
"""
import ctypes
import subprocess
import sys
import threading
import time
import tkinter as tk
from ctypes import wintypes as w
from pathlib import Path

import sprachen
from sprachen import T
from tickets import ORDNER

PAPIER, TINTE, GELB, PETROL = "#ffffff", "#10263b", "#ffcc33", "#00667a"


class KleinFenster(tk.Tk):
    """Одно окошко на всё: жёлтое спрашивает разрешение, белое рассказывает, что происходит.

    Тексты сюда приходят немецкие, на язык человека их переводит само окошко.
    """

    def __init__(self, symbol):
        try:
            ctypes.WinDLL("shcore").SetProcessDpiAwareness(1)      # чёткие буквы на экранах с увеличением
            ctypes.WinDLL("shell32").SetCurrentProcessExplicitAppUserModelID("Darf-ich")   # свой значок в панели задач
        except (OSError, AttributeError):
            pass
        super().__init__()
        self.withdraw()                                            # показать только готовым и посередине
        self.title("Darf ich?")
        self.resizable(False, False)
        if symbol:
            self.iconphoto(True, tk.PhotoImage(master=self, data=symbol))
        self.antwort = tk.StringVar(self)
        self.protocol("WM_DELETE_WINDOW", lambda: self.antwort.set("zu"))

    def _px(self, zahl):
        """Пиксели с учётом увеличения экрана."""
        return round(zahl * self.winfo_fpixels("1i") / 96)

    def zeigen(self, titel, punkte=(), wege=(), gelb=False):
        """Нарисовать окошко заново: крупная строка, пояснения, кнопки."""
        farbe, rand = GELB if gelb else PAPIER, self._px(28)
        for altes in self.winfo_children():
            altes.destroy()
        self.configure(bg=farbe)
        inhalt = tk.Frame(self, bg=farbe)
        inhalt.pack(fill="both", expand=True, padx=rand, pady=rand)
        tk.Frame(inhalt, bg=farbe, width=self._px(460)).pack()     # ширина одна и та же, окошко не прыгает
        for text, groesse, dicke, abstand in [(titel, 17, "bold", 0)] + [(p, 11, "normal", 8) for p in punkte]:
            tk.Label(inhalt, text=uebersetzt(text), bg=farbe, fg=TINTE, font=("Segoe UI", groesse, dicke), justify="left",
                     anchor="w", bd=0, padx=0, wraplength=self._px(460)).pack(fill="x", pady=(self._px(abstand), 0))
        if wege:
            reihe = tk.Frame(inhalt, bg=farbe)
            reihe.pack(anchor="w", pady=(self._px(20), 0))
            knoepfe = [self._knopf(reihe, text) for text in wege]
            # Двойной щелчок по файлу не должен заодно нажать «Ja»
            self.after(800, lambda: [k.configure(state="normal") for k in knoepfe if k.winfo_exists()])
        self.update_idletasks()
        breite, hoehe = self.winfo_reqwidth(), self.winfo_reqheight()
        self.geometry(f"+{(self.winfo_screenwidth() - breite) // 2}+{(self.winfo_screenheight() - hoehe) // 3}")
        if self.state() == "withdrawn":
            self.deiconify()
            self.attributes("-topmost", True)                      # появиться поверх остальных, но не висеть там
            self.after(500, lambda: self.attributes("-topmost", False))
        self.update()

    def _knopf(self, reihe, text):
        """«Ja» и «Nein» одинаковые. Нажать можно мышкой, пробелом или Enter, но ни одна не выбрана заранее."""
        knopf = tk.Button(reihe, text=uebersetzt(text), state="disabled", command=lambda: self.antwort.set(text), width=14,
                          font=("Segoe UI", 12, "bold"), bg=PAPIER, fg=TINTE, activebackground=TINTE,
                          activeforeground=PAPIER, relief="solid", bd=1, pady=self._px(6), cursor="hand2",
                          highlightthickness=self._px(3), highlightbackground=reihe["bg"], highlightcolor=PETROL)
        knopf.bind("<Return>", lambda _: knopf.invoke())
        knopf.pack(side="left", padx=(0, self._px(12)))
        return knopf

    def fragen(self, titel, punkte=(), wege=("Schließen",), gelb=False):
        """Показать кнопки и дождаться ответа. Закрыли крестиком: вернётся «zu»."""
        self.antwort.set("")
        self.zeigen(titel, punkte, wege, gelb)
        self.wait_variable(self.antwort)
        return self.antwort.get()


def uebersetzt(text):
    return sprachen.zeigen(text if isinstance(text, T) else T(text))


def pythonw():
    """Python без чёрного окна. Файл .exe приносит свой собственный, тогда берём его."""
    eigener = ORDNER / "python" / "pythonw.exe"
    if eigener.exists():
        return str(eigener)
    leise = Path(sys.executable).with_name("pythonw.exe")
    return str(leise if leise.exists() else sys.executable)


def mit_admin_rechten():
    """Открыли ли нас «от имени администратора»? Боту эти права не нужны, и он с ними не работает.

    В песочнице Windows такие права сразу у всех программ, даже у рабочего стола. Открыть бота по-обычному
    там нельзя, поэтому он отказывается, только если прав у него больше, чем у рабочего стола.
    """
    kernel32, user32 = ctypes.WinDLL("kernel32"), ctypes.WinDLL("user32")
    kernel32.GetCurrentProcess.restype = kernel32.OpenProcess.restype = w.HANDLE
    kernel32.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    kernel32.CloseHandle.argtypes = [w.HANDLE]
    user32.GetShellWindow.restype = w.HWND
    user32.GetWindowThreadProcessId.argtypes = [w.HWND, ctypes.POINTER(w.DWORD)]
    if not _erhoeht(kernel32.GetCurrentProcess()):
        return False
    nummer = w.DWORD()
    user32.GetWindowThreadProcessId(user32.GetShellWindow(), ctypes.byref(nummer))
    tisch = kernel32.OpenProcess(0x1000, False, nummer.value)
    if not tisch:
        return True
    try:
        return not _erhoeht(tisch)
    finally:
        kernel32.CloseHandle(tisch)


def _erhoeht(prozess):
    """Повышены ли права программы нарочно. Если защита UAC выключена, ответ «нет»: выбора тогда и не было."""
    advapi32, kernel32 = ctypes.WinDLL("advapi32"), ctypes.WinDLL("kernel32")
    kernel32.CloseHandle.argtypes = [w.HANDLE]
    advapi32.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
    advapi32.GetTokenInformation.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD)]
    ausweis, art, laenge = w.HANDLE(), w.DWORD(), w.DWORD()
    if not advapi32.OpenProcessToken(prozess, 8, ctypes.byref(ausweis)):
        return False
    advapi32.GetTokenInformation(ausweis, 18, ctypes.byref(art), 4, ctypes.byref(laenge))
    kernel32.CloseHandle(ausweis)
    return art.value == 2


OHNE_ADMIN = ("Bitte ohne Administrator-Rechte.",
              ["Ich brauche diese Rechte nicht, und ich soll sie auch nicht haben.",
               "Öffne mich mit einem normalen Doppelklick."])


def starten(programm):
    """То же самое, что щёлкнуть по значку."""
    subprocess.Popen([pythonw(), str(programm / "start.pyw")], cwd=programm)


def oeffnen(fenster, programm, *argumente):
    """Запустить бота и держать окошко, пока не появится его настоящее окно."""
    bot = subprocess.Popen([pythonw(), str(programm / "bot.py"), *argumente], cwd=programm,
                           stdout=subprocess.PIPE, encoding="utf-8")
    zeilen = []
    leser = threading.Thread(target=lambda: zeilen.append(bot.stdout.readline().strip()), daemon=True)
    leser.start()
    while leser.is_alive():
        if fenster.antwort.get() == "zu":        # человек закрыл окошко: бот откроется и без него
            return
        fenster.update()
        time.sleep(0.05)
    if zeilen != ["offen"]:
        exe = ORDNER / f"{ORDNER.name}.exe"          # запасной экземпляр, его положила сюда установка
        fenster.fragen("Das hat nicht geklappt.", [
            "".join(zeilen) or "Das Programm ist gleich wieder ausgegangen.",
            T("Zum Reparieren öffne einmal diese Datei: {datei}", datei=exe if exe.exists() else exe.with_suffix(".pyzw"))])
