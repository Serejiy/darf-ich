"""Ненастоящая Windows и ненастоящая ИИ, только для проверок.

С ними все проверки идут на любом компьютере и ничего в нём не меняют.
Ненастоящая ИИ нарочно злая: она отвечает тем, что ей велит проверка.
"""
import sys
import types
from collections import namedtuple
from pathlib import Path

PROGRAMM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PROGRAMM), str(PROGRAMM / "bibliothek")]

Umweg = namedtuple("Umweg", "skript server ausnahmen automatisch")
Programm = namedtuple("Programm", "name prozent prozesse meins")

windows = types.ModuleType("windows")
windows.Umweg = Umweg
windows.Programm = Programm
sys.modules["windows"] = windows

GUT = Umweg(None, None, None, True)
KAPUTT = Umweg("http://127.0.0.1:8766/umweg.pac", None, None, True)


def zuruecksetzen():
    """Перед каждой проверкой всё начинается заново."""
    windows.taten = []               # всё, что бот ИЗМЕНИЛ в «Windows»
    windows.blicke = []              # всё, на что бот ПОСМОТРЕЛ
    windows.umweg = GUT
    windows.umweg_schreiben, windows.umweg_fuer, windows.https_schicken = _umweg_schreiben, _umweg_fuer, _https_schicken
    windows.vorgegeben = False
    windows.aenderbar = True         # False: сейчас действует настройка от VPN, а не наша
    windows.fenster = 1
    windows.dienst = True
    windows.programme = []
    windows.gesamt = 5
    windows.stur = False             # программа не закрывается по-хорошему
    windows.gesendet = []            # всё, что бот отправил в интернет: (сервер, путь, заголовки, конверт)
    windows.post = 201               # что отвечает почтовая служба телефона. 0: интернета нет


def _blick(was, wert):
    windows.blicke.append(was)
    return wert


def _umweg_schreiben(umweg):
    windows.taten.append(("umweg", umweg))
    windows.umweg = umweg


ECHT_SCHREIBEN = _umweg_schreiben


def _umweg_fuer(adresse, umweg):
    if umweg.skript and adresse.endswith("verdi.de"):
        return "127.0.0.1:9"
    return umweg.server


def _schliessen(art):
    def tun(programm, *_):
        windows.taten.append((art, programm.name))
        if art == "bitte" and windows.stur:
            return False
        windows.programme = [p for p in windows.programme if p.name != programm.name]
        windows.gesamt = 5
        return True
    return tun


def _https_schicken(server, pfad, kopf, inhalt):
    if not windows.post:
        raise OSError("kein Internet")
    windows.gesendet.append((server, pfad, kopf, inhalt))
    return windows.post


GESCHUETZT = {"explorer", "chrome", "teams", "msmpeng"}
windows.umweg_lesen = lambda: _blick("umweg", windows.umweg)
windows.umweg_vorgegeben = lambda: windows.vorgegeben
windows.umweg_aenderbar = lambda: windows.aenderbar
windows.fenster_zahl = lambda programm: windows.fenster
windows.druckdienst_laeuft = lambda: _blick("druckdienst", windows.dienst)
windows.programme_messen = lambda *_: _blick("programme", (windows.programme, windows.gesamt))
windows.darf_zu = lambda p: p.meins and p.name.lower() not in GESCHUETZT
windows.bitte_schliessen = _schliessen("bitte")
windows.zwingend_schliessen = _schliessen("zwingend")
zuruecksetzen()

if sys.platform != "win32":          # шифрует обычно Windows. Там, где её нет, то же самое считает библиотека cryptography
    import krypto
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec, utils
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    def _privat(zahl):
        return ec.derive_private_key(int.from_bytes(zahl, "big"), ec.SECP256R1())

    def _austausch(schloss, eigener=None):
        ich = _privat(eigener[1]) if eigener else ec.generate_private_key(ec.SECP256R1())
        offen = ich.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        return offen, ich.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), schloss))

    def _unterschreiben(privat, _, summe):
        r, s = utils.decode_dss_signature(_privat(privat).sign(summe, ec.ECDSA(utils.Prehashed(hashes.SHA256()))))
        return r.to_bytes(32, "big") + s.to_bytes(32, "big")

    krypto._austausch, krypto._unterschreiben = _austausch, _unterschreiben
    krypto._aes_gcm = lambda schluessel, nonce, text: AESGCM(schluessel).encrypt(nonce, text, None)
