#!/bin/bash
# Baut aus dem Ordner „programm“ zwei fertige Dateien im Ordner „fertig“:
#   Darf-ich.exe    mit eigenem Python, läuft auf jedem Windows 10 und 11 (64 Bit)
#   Darf-ich.pyzw   dasselbe für Computer, auf denen Python schon da ist
# Läuft unter Linux. Nötig sind python3.11, curl und makensis (NSIS 3).
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="https://github.com/astral-sh/python-build-standalone/releases/download/20260718/cpython-3.11.15%2B20260718-x86_64-pc-windows-msvc-install_only_stripped.tar.gz"
SUMME="a48c2dbe832319f61aa8557c9900caec70f7fed0cbee391a4c9ff9f98b50222d"
mkdir -p arbeit ../fertig

# 1. Python für Windows holen, Prüfsumme vergleichen und auf das Nötige verkleinern
if [ ! -f arbeit/inhalt/python/darf-ich.txt ]; then
  curl -fsSL -o arbeit/python.tar.gz "$PYTHON"
  echo "$SUMME  arbeit/python.tar.gz" | sha256sum --check --quiet
  rm -rf arbeit/quelle && mkdir -p arbeit/quelle arbeit/inhalt
  tar -xzf arbeit/python.tar.gz -C arbeit/quelle --strip-components=1
  python3.11 python_verkleinern.py arbeit/quelle arbeit/inhalt/python
fi

# 2. Das Programm mit seinen Bibliotheken als eine Datei
[ -d ../programm/bibliothek ] || python3 bibliothek_holen.py
(cd ../programm && python3 -B packen.py)
mv ../Darf-ich.pyzw ../fertig/

# 3. Beides zusammen als .exe
cp ../fertig/Darf-ich.pyzw arbeit/inhalt/programm.pyzw
LC_ALL=C.UTF-8 makensis -V2 -INPUTCHARSET UTF8 "-DINHALT=$PWD/arbeit/inhalt" "-DZIEL=$(realpath ../fertig)/Darf-ich.exe" "-DNAME=Darf ich?" darf-ich.nsi
ls -l ../fertig
