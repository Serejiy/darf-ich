"""Значок «Darf ich» на рабочем столе запускает этот файл. Он сразу показывает окошко и открывает бота.

start.pyw             отдельное окно
start.pyw --browser   вкладка в обычном браузере: так удобнее показывать экран
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER), str(HIER / "bibliothek")]     # библиотеки лежат рядом, ставить ничего не нужно


def main():
    from anfang import OHNE_ADMIN, KleinFenster, mit_admin_rechten, oeffnen
    from tickets import ORDNER

    if "--browser" not in sys.argv and schon_offen(ORDNER):
        return
    fenster = KleinFenster((HIER / "static" / "symbol.png").read_bytes())
    if mit_admin_rechten():
        fenster.fragen(*OHNE_ADMIN)
        return
    fenster.zeigen("Ich öffne mich …")
    oeffnen(fenster, HIER, *sys.argv[1:])


def schon_offen(ordner):
    """Второй щелчок по значку выносит вперёд уже открытое окно, а не открывает ещё одно."""
    for profil in ordner.glob("Fenster-*-*"):
        import windows
        nummer = profil.name.split("-")[1]
        if nummer.isdigit() and windows.fenster_heben(int(nummer), profil.name):
            return True
    return False


if __name__ == "__main__":
    try:
        main()
    except Exception as fehler:      # чёрного окна нет, без этого ошибку никто бы не увидел
        import ctypes
        ctypes.WinDLL("user32").MessageBoxW(None, f"{type(fehler).__name__}: {fehler}", "Darf ich?", 0x10)
