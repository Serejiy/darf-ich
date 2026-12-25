"""Сам бот: включает сервер, открывает окно и убирает за собой. Запускает его start.pyw.

Меняешь код и хочешь видеть все ошибки: открой cmd в этой папке и набери  py bot.py
"""
import contextlib
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import traceback
import webbrowser
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER), str(HIER / "bibliothek")]     # библиотеки лежат рядом, ставить ничего не нужно

PULT = HIER / "vorfuehrung" / "vorfuehrung.pyw"


def main():
    import ki                                # здесь, а не наверху: опечатку в них тоже покажет окошко
    import server
    import tickets
    import versand
    import windows

    tickets.vorbereiten()                    # сначала удалить просроченные тикеты
    alte_profile_loeschen(tickets.ORDNER)
    if PULT.exists():                        # пульт для показа отдельный: в самом боте ломающего кода нет
        server.vorfuehrung_oeffnen = lambda: subprocess.Popen([sys.executable, str(PULT)], cwd=HIER)
    dienst = server.starten()
    fenster = None
    try:
        threading.Thread(target=ki.aufwaermen, daemon=True).start()
        threading.Thread(target=versand.briefkasten, args=(server.gespraech.zugestellt,), daemon=True).start()
        adresse = server.neuer_schluessel()
        browser = None if "--browser" in sys.argv else windows.app_browser()
        if browser:
            fenster = eigenes_fenster(browser, adresse, tickets.ORDNER, windows.arbeitsflaeche())
        else:
            webbrowser.open(adresse)
        if not server.erstes_fenster.wait(120):
            raise RuntimeError("Das Fenster im Browser ist nicht aufgegangen.")
        melden("offen")
        server.warten_bis_zu()               # закрыто последнее окно: заканчиваем и мы
    finally:
        dienst.close()
        ki.beenden()
        if fenster:
            aufraeumen(fenster)


def melden(zeile):
    """Одна строка для маленького окошка. Если его уже закрыли, слушать некому, и это не беда."""
    with contextlib.suppress(OSError, ValueError, AttributeError):
        sys.stdout.write(zeile + "\n")
        sys.stdout.close()


def eigenes_fenster(browser, adresse, ordner, bildschirm):
    """Окно получает свой одноразовый профиль браузера.

    В нём нет расширений: проверялки грамматики и переводчики читают всё, что
    человек печатает, и отправляют в облако. После закрытия профиль удаляется.
    """
    links, oben, breite, hoehe = bildschirm
    b, h = min(1100, breite), min(820, hoehe)                # целиком на экране, даже на маленьком
    profil = tempfile.mkdtemp(prefix=f"Fenster-{os.getpid()}-", dir=ordner)
    fenster = subprocess.Popen([
        browser, f"--app={adresse}", f"--user-data-dir={profil}", f"--window-size={b},{h}",
        f"--window-position={links + (breite - b) // 2},{oben + (hoehe - h) // 2}",
        "--disable-extensions", "--disable-sync", "--no-first-run", "--no-default-browser-check",
        "--disable-background-networking", "--disable-component-update",
        "--disable-features=AutofillServerCommunication,Translate"])
    fenster.profil = profil
    return fenster


def aufraeumen(fenster):
    with contextlib.suppress(subprocess.TimeoutExpired):
        fenster.wait(10)                     # браузер дописывает свои файлы, подождать его
    shutil.rmtree(fenster.profil, ignore_errors=True)


def alte_profile_loeschen(ordner):
    """Убрать профили, оставшиеся после сбоя. Профиль открытого окна не трогать."""
    import psutil
    for profil in ordner.glob("Fenster-*-*"):
        nummer = profil.name.split("-")[1]
        if nummer.isdigit() and not psutil.pid_exists(int(nummer)):
            shutil.rmtree(profil, ignore_errors=True)


if __name__ == "__main__":
    if sys.stdout:
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except Exception as fehler:              # чёрного окна нет, поэтому ошибку покажет маленькое окошко
        ort = traceback.extract_tb(fehler.__traceback__)[-1]
        wo = "" if isinstance(fehler, SyntaxError) else f" ({Path(ort.filename).name}, Zeile {ort.lineno})"
        melden(f"{type(fehler).__name__}: {fehler}{wo}".replace("\n", " "))
        raise
