"""Пульт для показа: ломает три вещи и чинит их обратно.

К боту пульт отношения не имеет. В самом боте нет ни строчки, которая умеет
что-то сломать. Прежняя настройка записывается в файл до поломки, поэтому
вернуть её можно даже после сбоя. Закрыли окно: всё чинится само. Если на
компьютере уже стоит чей-то Proxy, пульт откажется ломать.
"""
import ctypes
import http.server
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER.parent), str(HIER.parent / "bibliothek")]

import windows  # noqa: E402  (сначала нужна папка выше)
from einstellungen import MIT_KI  # noqa: E402
from tickets import ORDNER  # noqa: E402

MERKZETTEL = ORDNER / "vorfuehrung.json"      # прежняя настройка, пока сайт «сломан»
UNSER = "/umweg.pac?nr="                      # по этому куску адреса пульт узнаёт свою поломку
PAPIER, TINTE, GELB, GRAU = "#ffffff", "#10263b", "#ffcc33", "#4d5d6b"

# Правило для браузера: только verdi.de идёт через Proxy, которого нет. Остальное напрямую.
PAC = b"""function FindProxyForURL(url, host) {
  if (host == "verdi.de" || dnsDomainIs(host, ".verdi.de")) return "PROXY 127.0.0.1:9";
  return "DIRECT";
}
"""


# ------------------------------------------------------------------ 1. Webseite

class PacAusgabe(http.server.BaseHTTPRequestHandler):
    """Отдаёт браузеру правило. Больше ничего не умеет."""

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ns-proxy-autoconfig")
        self.send_header("Content-Length", str(len(PAC)))
        self.end_headers()
        self.wfile.write(PAC)

    def log_message(self, *_):
        pass


pac_server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), PacAusgabe)
threading.Thread(target=pac_server.serve_forever, daemon=True).start()


def webseite_kaputt():
    """Сломать можно только там, где Proxy нет вообще: чужую настройку пульт не трогает."""
    if webseite_ist_kaputt():
        return
    jetzt = windows.umweg_lesen()
    if jetzt.skript or jetzt.server or windows.umweg_vorgegeben() or not windows.umweg_aenderbar():
        raise RuntimeError("Auf diesem Computer ist schon ein Proxy oder ein VPN eingestellt.\n"
                           "Schalte es zuerst aus, sonst ginge die Einstellung verloren.")
    ORDNER.mkdir(parents=True, exist_ok=True)
    entwurf = MERKZETTEL.with_suffix(".neu")          # сначала целиком записать, потом одним действием переименовать
    entwurf.write_text(json.dumps({"automatisch": jetzt.automatisch}), encoding="utf-8")
    os.replace(entwurf, MERKZETTEL)
    # Каждый раз новый адрес: иначе браузер возьмёт правило из памяти
    windows.umweg_schreiben(windows.Umweg(f"http://127.0.0.1:{pac_server.server_port}{UNSER}{secrets.token_hex(4)}",
                                          None, None, False))


def webseite_heil():
    """Вернуть как было, но только поверх собственной поломки или того, что от неё оставил бот."""
    try:
        automatisch = json.loads(MERKZETTEL.read_text(encoding="utf-8"))["automatisch"] is True
    except (OSError, ValueError, KeyError, TypeError):
        automatisch = None                            # записки нет или она испорчена
    nach_dem_bot = automatisch is not None and windows.umweg_lesen() == windows.Umweg(None, None, None, False)
    if webseite_ist_kaputt() or nach_dem_bot:
        windows.umweg_schreiben(windows.Umweg(None, None, None, automatisch is not False))
    MERKZETTEL.unlink(missing_ok=True)


def webseite_ist_kaputt():
    skript = windows.umweg_lesen().skript or ""
    return skript.startswith("http://127.0.0.1:") and UNSER in skript


# ------------------------------------------------------------------- 2. Langsam

fresser = None


def _stromfresser_bauen():
    """Копия pythonw.exe под своим именем, чтобы бот увидел «Stromfresser», а не «pythonw»."""
    ziel, basis = ORDNER / "Vorfuehrung", Path(sys.base_prefix)
    ziel.mkdir(parents=True, exist_ok=True)
    programm = ziel / "Stromfresser.exe"
    shutil.copy2(basis / "pythonw.exe", programm)
    for bibliothek in (*basis.glob("python3*.dll"), *basis.glob("vcruntime*.dll")):
        shutil.copy2(bibliothek, ziel)
    for pfade in basis.glob("python3*._pth"):          # Python из файла .exe: сказать копии, где его библиотеки
        (ziel / pfade.name).write_text("".join(f"{basis / zeile}\n" for zeile in pfade.read_text().split()), encoding="utf-8")
    return programm


def langsam_kaputt():
    global fresser
    if langsam_ist_kaputt():
        return
    try:
        programm = _stromfresser_bauen()
    except OSError:
        programm = Path(sys.base_prefix) / "pythonw.exe"      # без красивого имени, но работает
    fresser = subprocess.Popen([str(programm), str(HIER / "stromfresser.pyw")],
                               env={**os.environ, "PYTHONHOME": sys.base_prefix,
                                    "TCL_LIBRARY": tk.Tcl().eval("info library")})


def langsam_heil():
    if langsam_ist_kaputt():
        fresser.terminate()
        fresser.wait(5)
    shutil.rmtree(ORDNER / "Vorfuehrung", ignore_errors=True)   # копию Python не оставлять


def langsam_ist_kaputt():
    return fresser is not None and fresser.poll() is None


# ------------------------------------------------------------------- 3. Drucker

def systemprogramm(name):
    """Полный путь к программе Windows, чтобы не запустить чужую с тем же именем."""
    ordner = ctypes.create_unicode_buffer(260)
    windows.kernel32.GetSystemDirectoryW(ordner, 260)
    return os.path.join(ordner.value, name)


def _druckdienst(befehl):
    """Включать и выключать службы может только администратор: Windows спросит сама."""
    ctypes.WinDLL("shell32").ShellExecuteW(None, "runas", systemprogramm("net.exe"), befehl, None, 0)


def drucker_kaputt():
    _druckdienst("stop spooler /y")


def drucker_heil():
    if drucker_ist_kaputt():
        _druckdienst("start spooler")


def drucker_ist_kaputt():
    return windows.druckdienst_laeuft() is False


# --------------------------------------------------------------------- Fenster

def starten(*datei, sichtbar=False):
    """Запустить другую часть проекта тем же Python."""
    ordner = Path(sys.executable).parent
    if sichtbar:                                              # проверки: чёрное окно остаётся открытым
        befehl = subprocess.list2cmdline([str(ordner / "python.exe"), *map(str, datei)])
        subprocess.Popen(f'"{systemprogramm("cmd.exe")}" /k "{befehl}"', cwd=HIER.parent,
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        subprocess.Popen([str(ordner / "pythonw.exe"), *map(str, datei)], cwd=HIER.parent)


class Pult(tk.Tk):
    TEILE = [
        ("Webseite", "verdi.de sperren", webseite_kaputt, webseite_ist_kaputt),
        ("Tempo", "Computer bremsen", langsam_kaputt, langsam_ist_kaputt),
        ("Drucker", "Druckdienst ausschalten", drucker_kaputt, drucker_ist_kaputt),
    ]

    def __init__(self):
        super().__init__()
        self.title("Vorführung")
        self.configure(bg=PAPIER, padx=22, pady=18)
        self.resizable(False, False)
        try:
            self.iconbitmap(HIER.parent / "static" / "symbol.ico")
        except tk.TclError:
            pass

        self._text("Was soll ich kaputt machen?", 17, fett=True).grid(columnspan=3, sticky="w", pady=(0, 10))
        self.lampen = []
        for reihe, (name, knopf, tun, _) in enumerate(self.TEILE, start=1):
            self._text(name, 12, fett=True).grid(row=reihe, column=0, sticky="w", pady=5)
            self._knopf(knopf, tun).grid(row=reihe, column=1, sticky="ew", padx=14, pady=5)
            lampe = self._text("", 12)
            lampe.configure(width=8, padx=6, pady=3)
            lampe.grid(row=reihe, column=2, sticky="e")
            self.lampen.append(lampe)
        self._knopf("Alles wieder heil machen", self.alles_heil).grid(columnspan=3, sticky="ew", pady=(12, 4))

        self._text("Öffnen", 12, fett=True).grid(columnspan=3, sticky="w", pady=(16, 4))
        for text, tun in (
            ("Bot als Tab im Browser", lambda: starten("start.pyw", "--browser")),
            ("www.verdi.de im Browser", lambda: webbrowser.open("https://www.verdi.de/")),
        ):
            self._knopf(text, tun).grid(columnspan=3, sticky="ew", pady=3)

        self._text("Prüfen", 12, fett=True).grid(columnspan=3, sticky="w", pady=(16, 4))
        for text, befehl in (
            *([("KI: Versteht sie alles?", ["tests/test_ki.py"])] if MIT_KI else []),
            ("Sicherheit: alle Angriffe", ["tests/test_sicherheit.py"]),
        ):
            self._knopf(text, lambda b=befehl: starten(*b, sichtbar=True)).grid(columnspan=3, sticky="ew", pady=3)

        self.protocol("WM_DELETE_WINDOW", self.schliessen)
        self.attributes("-topmost", True)     # появиться поверх окна бота, но не висеть там
        self.after(500, lambda: self.attributes("-topmost", False))
        self.versuchen(webseite_heil)         # если в прошлый раз программа оборвалась, сначала починить
        self.anzeigen()

    def _text(self, text, groesse, fett=False):
        return tk.Label(self, text=text, bg=PAPIER, fg=TINTE, font=("Segoe UI", groesse, "bold" if fett else "normal"))

    def _knopf(self, text, tun):
        return tk.Button(self, text=text, command=lambda: self.versuchen(tun), font=("Segoe UI", 11), bg=PAPIER,
                         fg=TINTE, activebackground=TINTE, activeforeground=PAPIER, relief="solid", bd=1,
                         padx=12, pady=5, cursor="hand2")

    def versuchen(self, tun):
        try:
            tun()
        except Exception as fehler:
            messagebox.showerror("Vorführung", f"Das hat nicht geklappt:\n{fehler}")
        self.anzeigen(einmal=True)

    def anzeigen(self, einmal=False):
        for lampe, (_, _, _, ist_kaputt) in zip(self.lampen, self.TEILE):
            try:
                kaputt = ist_kaputt()
            except OSError:
                kaputt = False
            lampe.configure(text="kaputt" if kaputt else "heil", bg=GELB if kaputt else PAPIER,
                            fg=TINTE if kaputt else GRAU)
        if not einmal:
            self.after(1500, self.anzeigen)

    def alles_heil(self, auch_drucker=True):
        """Чинить всё по очереди: если одно не вышло, остальное всё равно починится."""
        fehler = []
        for heilen in (webseite_heil, langsam_heil, drucker_heil) if auch_drucker else (webseite_heil, langsam_heil):
            try:
                heilen()
            except Exception as f:
                fehler.append(str(f))
        if fehler:
            raise RuntimeError("\n".join(fehler))

    def schliessen(self):
        einschalten = drucker_ist_kaputt() and messagebox.askyesno(
            "Vorführung", "Der Druckdienst ist noch aus.\nJetzt einschalten?")
        try:
            self.alles_heil(auch_drucker=einschalten)
        except Exception as fehler:
            messagebox.showerror("Vorführung", f"Das hat nicht geklappt:\n{fehler}")
        self.destroy()


if __name__ == "__main__":
    ctypes.WinDLL("shcore").SetProcessDpiAwareness(1)     # чёткие буквы на экранах с увеличением
    schon_da = windows.user32.FindWindowW("TkTopLevel", "Vorführung")
    if schon_da:                                          # второй пульт починил бы поломку первого
        windows.nach_vorn(schon_da)
    else:
        Pult().mainloop()
