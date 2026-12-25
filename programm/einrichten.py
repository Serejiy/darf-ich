"""Установка. Двойной щелчок по Darf-ich.pyzw или Darf-ich-Buero.exe приводит сюда.

В этом одном файле лежит вся программа вместе с библиотеками. В первый раз она
спрашивает разрешение, кладёт себя в одну папку, ставит один значок на рабочий
стол и открывается. Интернет и права администратора ей не нужны.

В файле .exe вдобавок лежит свой Python: для компьютеров, где Python нет.
Он распаковывает всё во временную папку и запускает этот файл.
"""
import contextlib
import ctypes
import os
import shutil
import sys
import sysconfig
import time
import zipfile
from pathlib import Path

from anfang import OHNE_ADMIN, KleinFenster, mit_admin_rechten, oeffnen, pythonw, starten
from einstellungen import MIT_KI, NAME
from sprachen import T
from tickets import ORDNER

PROGRAMM = ORDNER / "programm"
PYTHON = ORDNER / "python"
MITGEBRACHT = Path(sys.base_prefix) / "darf-ich.txt"                       # такая метка есть только у Python из файла .exe
ALTER_ORDNER = Path(os.environ.get("LOCALAPPDATA", ORDNER)) / "Darf-ich"      # здесь хранила тикеты самая первая версия


def main(archivdatei):
    with zipfile.ZipFile(archivdatei) as archiv:
        beschaedigt = archiv.testzip()                         # сверить контрольные суммы всех файлов
        fenster = KleinFenster(None if beschaedigt else archiv.read("programm/static/symbol.png"))
        if beschaedigt:
            fenster.fragen("Diese Datei ist beschädigt.", ["Lade sie bitte noch einmal herunter."])
            return
        try:
            ablauf(archiv, fenster)
        except OSError as fehler:
            fenster.fragen("Das hat nicht geklappt.", [str(fehler)])


def ablauf(archiv, fenster):
    if sysconfig.get_platform() != "win-amd64" or sys.version_info < (3, 10):
        fenster.fragen("Ich brauche ein anderes Python.", [
            T("Hier läuft Python {fassung} für {art}.", art=sysconfig.get_platform(),
              fassung=f"{sys.version_info[0]}.{sys.version_info[1]}"),
            "Nötig ist Python 3.10 oder neuer für Windows, 64 Bit. Du bekommst es auf python.org."])
        return
    if mit_admin_rechten():
        fenster.fragen(*OHNE_ADMIN)
        return

    symbol, altes_pult = desktop() / f"{NAME}.lnk", desktop() / "Vorführung.lnk"
    da, gleich = PROGRAMM.exists(), ist_gleich(archiv) and python_ist_da()
    if gleich and symbol.exists():
        with contextlib.suppress(OSError):
            symbol_anlegen(symbol)                             # значок уже разрешён, но Python мог переехать
        starten(PROGRAMM)
        return

    # Самая первая версия была с ИИ. Офисная её не трогает
    erste = ["Die allererste Fassung räume ich weg, ihre Tickets nehme ich mit."] if (
        MIT_KI and (ALTER_ORDNER.is_dir() or ist_unser_pult(altes_pult))) else []
    if not da:
        titel, punkte = "Darf ich mich einrichten?", [
            T("Ich lege mich in einen eigenen Ordner: {ordner}", ordner=ORDNER),
            T("Auf deinen Desktop kommt ein Symbol: „{name}“.", name=NAME), *erste,
            "Sonst ändere ich nichts. Internet und Administrator-Rechte brauche ich dafür nicht."]
    elif not gleich:
        titel, punkte = "Darf ich mich erneuern?", [
            T("In {ordner} liegt eine andere Fassung von mir. Ich ersetze sie durch diese.", ordner=ORDNER),
            "Deine Tickets bleiben. Die andere Fassung hebe ich auf, im Ordner „programm-alt“ mit dem Datum.", *erste,
            "Bei „Nein“ ändere ich nichts und öffne mich so, wie ich bin."]
    else:
        titel, punkte = "Darf ich mein Symbol auf deinen Desktop legen?", ["Bei „Nein“ öffne ich mich ohne Symbol."]

    wahl = fenster.fragen(titel, punkte, ("Ja", "Nein"), gelb=True)
    if wahl == "Nein" and da:
        starten(PROGRAMM)
    if wahl != "Ja":
        return
    if not gleich:
        if not auspacken_mit_geduld(archiv, fenster):
            return
        if erste:
            erste_fassung_wegraeumen(altes_pult)
    try:
        symbol_anlegen(symbol)
        hinweis = T("Ab jetzt findest du mich auf deinem Desktop: „{name}“.", name=NAME)
    except OSError:
        hinweis = "Ein Symbol auf dem Desktop hat Windows nicht erlaubt. Öffne mich einfach wieder mit dieser Datei."
    fenster.zeigen("Ich öffne mich …", [hinweis])
    oeffnen(fenster, PROGRAMM)


# ------------------------------------------------------------------- Dateien

def namen(archiv):
    return [name.removeprefix("programm/") for name in archiv.namelist() if name.startswith("programm/")]


def ist_gleich(archiv):
    """Стоит ли уже ровно эта версия? Сравниваем каждый файл целиком."""
    try:
        return all((PROGRAMM / name).read_bytes() == archiv.read("programm/" + name) for name in namen(archiv))
    except OSError:
        return False


def auspacken_mit_geduld(archiv, fenster):
    """Папку может держать открытый бот. Тогда подсказать и попробовать ещё раз."""
    geduld = 0
    while True:
        fenster.zeigen("Ich richte mich ein …")
        try:
            auspacken(archiv, fenster, geduld)
            return True
        except PermissionError:
            hinweis = T("Etwas benutzt meinen Ordner noch. Schließ das andere Fenster von „Darf ich“ und alles, was in "
                        "{ordner} offen ist. Dann drück auf „Noch einmal“.", ordner=ORDNER)
            if fenster.fragen("Bin ich noch offen?", [hinweis], ("Noch einmal", "Abbrechen")) != "Noch einmal":
                return False
            geduld = 20                                        # закрытый бот ещё секунд десять убирает за собой


def auspacken(archiv, fenster, geduld):
    """Сначала всё рядом, в programm-neu, и только потом разом на место: половины программы не бывает."""
    ORDNER.mkdir(exist_ok=True)
    neu, alt = ORDNER / "programm-neu", ORDNER / time.strftime("programm-alt-%Y-%m-%d-%H%M%S")
    da = PROGRAMM.exists()
    try:
        if da:                                                 # проба: отпустит ли бот свою папку?
            umbenennen(PROGRAMM, alt, fenster, geduld)
            umbenennen(alt, PROGRAMM, fenster)
        shutil.rmtree(neu, ignore_errors=True)
        for name in namen(archiv):
            ziel = neu / name
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_bytes(archiv.read("programm/" + name))
            fenster.update()
        python_mitnehmen(fenster)
        if da:
            umbenennen(PROGRAMM, alt, fenster)
        umbenennen(neu, PROGRAMM, fenster)
    except OSError:
        if alt.exists() and not PROGRAMM.exists():
            umbenennen(alt, PROGRAMM, fenster)                 # не вышло: прежняя версия снова на месте
        shutil.rmtree(neu, ignore_errors=True)
        raise
    with contextlib.suppress(OSError):                         # запасной экземпляр, чтобы было чем починить
        quelle = Path(sys.argv[1] if MITGEBRACHT.exists() and len(sys.argv) > 1 else archiv.filename)
        kopie = ORDNER / f"{ORDNER.name}{quelle.suffix}"
        if not (kopie.exists() and kopie.samefile(quelle)):
            shutil.copyfile(quelle, kopie)


def python_ist_da():
    """Принёс ли этот файл свой Python, и если да, лежит ли уже такой же рядом с программой?"""
    try:
        return not MITGEBRACHT.exists() or (PYTHON / MITGEBRACHT.name).read_bytes() == MITGEBRACHT.read_bytes()
    except OSError:
        return False


def python_mitnehmen(fenster):
    """Python из файла .exe лежит во временной папке. Скопировать его к программе."""
    if python_ist_da():
        return
    neu, alt = ORDNER / "python-neu", ORDNER / "python-alt"
    for rest in (neu, alt):
        shutil.rmtree(rest, ignore_errors=True)
    shutil.copytree(sys.base_prefix, neu, copy_function=lambda von, nach: (shutil.copyfile(von, nach), fenster.update()))
    if PYTHON.exists():
        umbenennen(PYTHON, alt, fenster)
    umbenennen(neu, PYTHON, fenster)
    shutil.rmtree(alt, ignore_errors=True)


def umbenennen(von, nach, fenster, geduld=10):
    """Только что записанные файлы ещё проверяет антивирус, поэтому пробуем не один раз."""
    ende = time.monotonic() + geduld
    while True:
        try:
            return von.rename(nach)
        except PermissionError:
            if time.monotonic() > ende:
                raise
            fenster.update()
            time.sleep(0.2)


def erste_fassung_wegraeumen(altes_pult):
    """У самой первой версии был второй значок и другая папка. Тикеты и записку пульта забрать, остальное убрать."""
    with contextlib.suppress(OSError):
        if ist_unser_pult(altes_pult):
            altes_pult.unlink()
        for name in ("tickets.db", "vorfuehrung.json"):
            if (ALTER_ORDNER / name).exists() and not (ORDNER / name).exists():
                shutil.move(ALTER_ORDNER / name, ORDNER / name)
        shutil.rmtree(ALTER_ORDNER, ignore_errors=True)


# -------------------------------------------------------------------- Symbol

def desktop():
    """Рабочий стол, даже если он лежит в OneDrive."""
    ordner = ctypes.create_unicode_buffer(260)
    ctypes.OleDLL("shell32").SHGetFolderPathW(None, 0x10, None, 0, ordner)
    return Path(ordner.value)


def ist_unser_pult(datei):
    """Значок «Vorführung» наш, если открывает наш пульт. Чужой ярлык с таким же именем не трогаем."""
    try:
        return "vorfuehrung.pyw".encode("utf-16-le") in datei.read_bytes()
    except OSError:
        return False


def symbol_anlegen(datei):
    """Ярлык делает сама Windows, без PowerShell и других программ. При ошибке: OSError."""
    ctypes.OleDLL("ole32").CoInitialize(None)
    link, speicher = ctypes.c_void_p(), ctypes.c_void_p()
    ctypes.OleDLL("ole32").CoCreateInstance(_kennung("{00021401-0000-0000-C000-000000000046}"), None, 1,      # ShellLink
                                            _kennung("{000214F9-0000-0000-C000-000000000046}"), ctypes.byref(link))
    _rufen(link, 20, pythonw())                                                  # SetPath: какая программа
    _rufen(link, 11, f'"{PROGRAMM / "start.pyw"}"')                              # SetArguments: что ей открыть
    _rufen(link, 9, str(PROGRAMM))                                               # SetWorkingDirectory
    _rufen(link, 17, str(PROGRAMM / "static" / "symbol.ico"), 0)                 # SetIconLocation
    _rufen(link, 7, "IT-Helfer, der immer zuerst fragt")                         # SetDescription
    _rufen(link, 0, _kennung("{0000010B-0000-0000-C000-000000000046}"), ctypes.byref(speicher))   # IPersistFile
    _rufen(speicher, 6, str(datei), 1)                                           # Save
    _rufen(speicher, 2)                                                          # Release
    _rufen(link, 2)


def _kennung(text):
    nummer = (ctypes.c_byte * 16)()
    ctypes.OleDLL("ole32").CLSIDFromString(ctypes.c_wchar_p(text), nummer)
    return nummer


def _rufen(objekt, nummer, *werte):
    """Вызвать функцию объекта Windows (COM) по её месту в таблице."""
    tabelle = ctypes.cast(objekt, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    arten = [{str: ctypes.c_wchar_p, int: ctypes.c_int}.get(type(wert), ctypes.c_void_p) for wert in werte]
    ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, *arten)(tabelle[nummer])(objekt, *werte)
