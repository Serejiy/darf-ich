"""Aus dem ganzen Python für Windows nur das nehmen, was der Bot, das Pult und die Prüfungen brauchen.

Aufruf mit Python 3.11 (sonst passt der übersetzte Code nicht):  python3.11 python_verkleinern.py <Quelle> <Ziel>
OpenSSL fehlt mit Absicht: Der Bot spricht nur mit diesem Computer, HTTPS braucht er nicht.
"""
import compileall
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

GRUND = ("python.exe", "pythonw.exe", "python3.dll", "python311.dll", "vcruntime140.dll", "vcruntime140_1.dll", "LICENSE.txt")
DLLS = ("_ctypes.pyd", "libffi-8.dll", "_socket.pyd", "select.pyd", "_sqlite3.pyd", "sqlite3.dll", "_tkinter.pyd", "tcl86t.dll",
        "tk86t.dll", "unicodedata.pyd", "_queue.pyd", "_decimal.pyd", "_bz2.pyd", "_lzma.pyd")
NICHT = {"test", "tests", "idlelib", "lib2to3", "ensurepip", "distutils", "turtledemo", "venv", "site-packages", "pydoc_data",
         "msilib", "__pycache__", "__phello__", "curses", "dbm", "EXTERNALLY-MANAGED"}
TCL_NICHT = {"tzdata", "demos", "images", "msgs"}
SCHRIFTEN = {"cp1250", "cp1251", "cp1252", "cp850", "cp866", "cp437", "ascii", "iso8859-1", "symbol", "dingbats"}


def main(quelle, ziel):
    if sys.version_info[:2] != (3, 11):
        sys.exit("Bitte mit Python 3.11 starten.")
    shutil.rmtree(ziel, ignore_errors=True)
    (ziel / "DLLs").mkdir(parents=True)
    for name in GRUND:
        shutil.copyfile(quelle / name, ziel / name)
    for name in DLLS:
        shutil.copyfile(quelle / "DLLs" / name, ziel / "DLLs" / name)

    # Die Standardbibliothek als ein Archiv: viel weniger Dateien für Festplatte und Virenscanner
    with tempfile.TemporaryDirectory() as ordner:
        lib = Path(ordner) / "Lib"
        shutil.copytree(quelle / "Lib", lib, ignore=lambda _, namen: NICHT & set(namen))
        compileall.compile_dir(lib, quiet=2, legacy=True, optimize=0, workers=2, stripdir=str(lib), prependdir="Lib")
        with zipfile.ZipFile(ziel / "python311.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archiv:
            for datei in sorted(lib.rglob("*")):
                if datei.is_file() and datei.suffix != ".py":
                    archiv.write(datei, datei.relative_to(lib).as_posix())
    (ziel / "python311._pth").write_text("python311.zip\nDLLs\n", encoding="ascii")

    def weg(ordner, namen):
        kodierungen = Path(ordner).name == "encoding"
        return [n for n in namen if n in TCL_NICHT or (kodierungen and n.split(".")[0] not in SCHRIFTEN)]
    for name in ("tcl8.6", "tk8.6", "tcl8"):
        shutil.copytree(quelle / "tcl" / name, ziel / "tcl" / name, ignore=weg)
    # An dieser Datei erkennt einrichten.py, dass das Python aus der .exe kommt
    (ziel / "darf-ich.txt").write_text("Python 3.11.15, python-build-standalone, nur die Teile, die der Bot braucht\n", encoding="ascii")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
