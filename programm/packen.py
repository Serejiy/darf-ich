"""Собрать из этой папки один файл, например после своих изменений.

Какая выйдет версия, решает MIT_KI в einstellungen.py: Darf-ich.pyzw или Darf-ich-Buero.pyzw.

Запуск:  py packen.py
"""
import sys
import zipfile
from pathlib import Path

from einstellungen import ORDNERNAME

HIER = Path(__file__).resolve().parent
ZIEL = HIER.parent / f"{ORDNERNAME}.pyzw"

ANFANG = '''\
import sys
from pathlib import Path

ARCHIV = Path(__file__).parent
sys.path.insert(0, str(ARCHIV / "programm"))

try:
    import einrichten
    einrichten.main(ARCHIV)
except Exception as fehler:      # чёрного окна нет, без этого ошибку никто бы не увидел
    import ctypes
    ctypes.WinDLL("user32").MessageBoxW(None, f"{type(fehler).__name__}: {fehler}", "Darf ich?", 0x10)
'''


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not (HIER / "bibliothek").is_dir():
        sys.exit("СТОП: нет папки bibliothek, без библиотек файл работать не будет.")
    with zipfile.ZipFile(ZIEL, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archiv:
        archiv.writestr("__main__.py", ANFANG)
        for datei in sorted(HIER.rglob("*")):
            if datei.is_file() and "__pycache__" not in datei.parts:
                archiv.write(datei, "programm/" + datei.relative_to(HIER).as_posix())
    print(f"Готово: {ZIEL} ({ZIEL.stat().st_size // 1024} КБ)")


if __name__ == "__main__":
    main()
