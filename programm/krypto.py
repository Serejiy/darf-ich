"""Конверт для телефона IT: закрыть так, чтобы открыть мог только этот телефон.

Правила общие для всех браузеров: RFC 8291 описывает конверт, RFC 8292 подпись отправителя.
Сами вычисления делает Windows (bcrypt.dll), своей математики здесь нет.
"""
import base64
import ctypes
import hashlib
import hmac
import json
import secrets
import struct
from ctypes import wintypes as w

PLATZ = 3993                 # больше байтов в один конверт не влезает
_geprueft = False


def b64(daten):
    return base64.urlsafe_b64encode(daten).rstrip(b"=").decode()


def aus_b64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def verschluesseln(klartext, schloss, siegel):
    """Закрыть конверт. Schloss (65 байтов) и Siegel (16 байтов) дал телефон, ключ к ним есть только у него."""
    global _geprueft
    if not _geprueft:                               # один раз сверить Windows с примером из RFC
        if _konvert(*BEISPIEL) != ERGEBNIS:
            raise OSError("Windows verschlüsselt anders als RFC 8291")
        _geprueft = True
    return _konvert(klartext, schloss, siegel, secrets.token_bytes(16))


def _konvert(klartext, schloss, siegel, salz, eigener=None):
    absender, geheimnis = _austausch(schloss, eigener)
    ikm = _hmac(_hmac(siegel, geheimnis), b"WebPush: info\0" + schloss + absender + b"\1")
    prk = _hmac(salz, ikm)
    schluessel = _hmac(prk, b"Content-Encoding: aes128gcm\0\1")[:16]
    nonce = _hmac(prk, b"Content-Encoding: nonce\0\1")[:12]
    return salz + struct.pack(">IB", 4096, len(absender)) + absender + _aes_gcm(schluessel, nonce, klartext + b"\2")


def ausweis(privat, oeffentlich, ziel, kontakt, bis):
    """Подпись отправителя для почтовой службы телефона. Действует только для неё и только до времени bis."""
    kopf = b64(b'{"typ":"JWT","alg":"ES256"}')
    inhalt = b64(json.dumps({"aud": ziel, "exp": bis, "sub": kontakt}).encode())
    unterschrift = _unterschreiben(privat, oeffentlich, hashlib.sha256(f"{kopf}.{inhalt}".encode()).digest())
    return f"vapid t={kopf}.{inhalt}.{b64(unterschrift)}, k={b64(oeffentlich)}"


def _hmac(schluessel, daten):
    return hmac.new(schluessel, daten, hashlib.sha256).digest()


# ------------------------------------------------------------- Windows (bcrypt.dll)

class _Gcm(ctypes.Structure):
    _fields_ = [("groesse", w.ULONG), ("version", w.ULONG), ("nonce", ctypes.c_char_p), ("nonce_laenge", w.ULONG),
                ("zusatz", ctypes.c_void_p), ("zusatz_laenge", w.ULONG), ("marke", ctypes.c_void_p), ("marke_laenge", w.ULONG),
                ("mac", ctypes.c_void_p), ("mac_laenge", w.ULONG), ("aad", w.ULONG), ("daten", ctypes.c_ulonglong), ("flags", w.ULONG)]


class _Windows:
    """Несколько вызовов подряд. В конце все ключи стираются из памяти Windows."""

    def __enter__(self):
        self.dll, self.offen = ctypes.WinDLL("bcrypt.dll", winmode=0x800), []     # только из системной папки
        return self

    def __exit__(self, *_):
        for schliessen, griff in reversed(self.offen):
            self.dll[schliessen](*((griff, 0) if schliessen == "BCryptCloseAlgorithmProvider" else (griff,)))

    def ruf(self, name, *werte):
        fehler = self.dll[name](*werte) & 0xFFFFFFFF
        if fehler:
            raise OSError(f"{name}: 0x{fehler:08X}")

    def griff(self, name, schliessen, *vorne, hinten=()):
        neu = ctypes.c_void_p()
        self.ruf(name, *vorne, ctypes.byref(neu), *hinten)
        self.offen.append((schliessen, neu))
        return neu

    def verfahren(self, name):
        return self.griff("BCryptOpenAlgorithmProvider", "BCryptCloseAlgorithmProvider", hinten=(ctypes.c_wchar_p(name), None, 0))

    def schluessel(self, verfahren, art, kennung, punkt, privat=b""):
        blob = kennung + struct.pack("<I", 32) + punkt[1:] + privat
        return self.griff("BCryptImportKeyPair", "BCryptDestroyKey", verfahren, None, ctypes.c_wchar_p(art), hinten=(blob, len(blob), 0))


def _austausch(schloss, eigener=None):
    """Сделать одноразовый ключ. Вернуть его открытую половину и общий с телефоном секрет."""
    with _Windows() as win:
        ecdh = win.verfahren("ECDH_P256")
        if eigener:                                                     # только для примера из RFC
            ich = win.schluessel(ecdh, "ECCPRIVATEBLOB", b"ECK2", *eigener)
        else:
            ich = win.griff("BCryptGenerateKeyPair", "BCryptDestroyKey", ecdh, hinten=(256, 0))
            win.ruf("BCryptFinalizeKeyPair", ich, 0)
        telefon = win.schluessel(ecdh, "ECCPUBLICBLOB", b"ECK1", schloss)
        blob, laenge = ctypes.create_string_buffer(72), w.ULONG()
        win.ruf("BCryptExportKey", ich, None, ctypes.c_wchar_p("ECCPUBLICBLOB"), blob, 72, ctypes.byref(laenge), 0)
        geheimnis = win.griff("BCryptSecretAgreement", "BCryptDestroySecret", ich, telefon, hinten=(0,))
        aus = ctypes.create_string_buffer(32)
        win.ruf("BCryptDeriveKey", geheimnis, ctypes.c_wchar_p("TRUNCATE"), None, aus, 32, ctypes.byref(laenge), 0)
        return b"\4" + blob.raw[8:72], aus.raw[::-1]                     # Windows отдаёт число задом наперёд


def _aes_gcm(schluessel, nonce, klartext):
    with _Windows() as win:
        aes, art = win.verfahren("AES"), ctypes.create_unicode_buffer("ChainingModeGCM")
        win.ruf("BCryptSetProperty", aes, ctypes.c_wchar_p("ChainingMode"), art, ctypes.sizeof(art), 0)
        griff = win.griff("BCryptGenerateSymmetricKey", "BCryptDestroyKey", aes, hinten=(None, 0, schluessel, 16, 0))
        marke, aus, laenge = ctypes.create_string_buffer(16), ctypes.create_string_buffer(len(klartext)), w.ULONG()
        gcm = _Gcm(ctypes.sizeof(_Gcm), 1, nonce, 12, None, 0, ctypes.addressof(marke), 16)
        win.ruf("BCryptEncrypt", griff, klartext, len(klartext), ctypes.byref(gcm), None, 0, aus, len(klartext), ctypes.byref(laenge), 0)
        return aus.raw + marke.raw


def _unterschreiben(privat, oeffentlich, summe):
    with _Windows() as win:
        griff = win.schluessel(win.verfahren("ECDSA_P256"), "ECCPRIVATEBLOB", b"ECS2", oeffentlich, privat)
        aus, laenge = ctypes.create_string_buffer(64), w.ULONG()
        win.ruf("BCryptSignHash", griff, None, summe, 32, aus, 64, ctypes.byref(laenge), 0)
        return aus.raw


# Пример из RFC 8291, приложение A: те же данные обязаны дать тот же конверт
BEISPIEL = (b"When I grow up, I want to be a watermelon",
            aus_b64("BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4"),
            aus_b64("BTBZMqHH6r4Tts7J_aSIgg"), aus_b64("DGv6ra1nlYgDCS1FRnbzlw"),
            (aus_b64("BP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A8"),
             aus_b64("yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw")))
ERGEBNIS = aus_b64("DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95b"
                   "Qpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN")
