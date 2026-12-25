"""Проверка на настоящей Windows: работают ли на этом компьютере функции из windows.py и krypto.py.

Она только смотрит и ничего не меняет. В test_sicherheit.py Windows ненастоящая, здесь настоящая.
Серверу Apple уходит пустой конверт для выдуманного телефона. Ответ «такого телефона нет» и есть успех:
значит, шифрование, подпись, сертификат и дорога до Apple в порядке.

Запуск:  py test_windows.py
"""
import sys
from pathlib import Path

PROGRAMM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PROGRAMM), str(PROGRAMM / "bibliothek")]

import krypto
import versand
import windows

_, SCHLOSS, SIEGEL, _, (OEFFENTLICH, PRIVAT) = krypto.BEISPIEL      # ключи из RFC 8291, их знают все


def konvert():
    """Windows шифрует точно как в примере из RFC 8291"""
    return krypto._konvert(*krypto.BEISPIEL) == krypto.ERGEBNIS


def umweg():
    """видна настройка Proxy, и понятно, какой дорогой открывается сайт"""
    einstellung = windows.umweg_lesen()
    return isinstance(einstellung, windows.Umweg) and isinstance(windows.umweg_fuer("www.verdi.de", einstellung), (str, type(None)))


def programme():
    """видны программы и нагрузка на процессор"""
    liste, gesamt = windows.programme_messen()
    seltsam = [(p.name, p.prozent, p.prozesse[0].pid) for p in liste if not p.name or p.prozent < 0]
    if seltsam:
        print(f"             странные программы: {seltsam}")
    return 0 <= gesamt <= 100 and not seltsam


def druckdienst():
    """видно, работает ли служба печати"""
    return windows.druckdienst_laeuft() in (True, False)


def browser():
    """нашёлся Edge или Chrome для окна бота"""
    return bool(windows.app_browser())


def apple():
    """почтовая служба Apple отвечает на конверт"""
    ziel = {"adresse": "https://web.push.apple.com/Q" + "A" * 100,
            **{name: krypto.b64(wert) for name, wert in (("schloss", SCHLOSS), ("siegel", SIEGEL),
                                                         ("privat", PRIVAT), ("oeffentlich", OEFFENTLICH))}}
    antwort = versand._senden(ziel, versand.packen({"art": "hallo"}))
    print(f"             ответ Apple: {antwort}" if antwort > 0 else f"             ошибка Windows: {-antwort}")
    return antwort > 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    schlecht = 0
    for pruefung in (konvert, umweg, programme, druckdienst, browser, apple):
        try:
            gut = pruefung()
        except Exception as fehler:
            gut = print(f"             {type(fehler).__name__}: {fehler}")
        schlecht += not gut
        print(f"  {'работает   ' if gut else 'НЕ РАБОТАЕТ'}  {pruefung.__doc__}")
    print(f"\nНе работает: {schlecht}.")
    sys.exit(1 if schlecht else 0)
