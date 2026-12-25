"""Holt die neun Bibliotheken aus requirements.txt von pypi.org und vergleicht ihre Prüfsummen.

Einmal ausführen, dann startet der Bot aus dem Quellcode:  py bauen\\bibliothek_holen.py
"""
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PROGRAMM = Path(__file__).resolve().parent.parent / "programm"

with tempfile.TemporaryDirectory() as ordner:
    subprocess.run([sys.executable, "-m", "pip", "download", "--quiet", "--dest", ordner,
                    "--requirement", str(PROGRAMM / "requirements.txt"), "--require-hashes", "--no-deps",
                    "--only-binary=:all:", "--platform", "win_amd64", "--python-version", "3.11"], check=True)
    for rad in sorted(Path(ordner).glob("*.whl")):
        with zipfile.ZipFile(rad) as archiv:
            archiv.extractall(PROGRAMM / "bibliothek")
        print("geholt:", rad.name)
