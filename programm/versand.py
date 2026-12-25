"""Дорога тикета на телефон IT: сама через интернет или QR-кодом с экрана.

Через интернет: тикет едет в конверте, который может открыть только связанный телефон.
Почтовая служба телефона (у iPhone это Apple) видит закрытый конверт и больше ничего.
Нет интернета: тот же пакет стоит в QR-коде, и его забирает камера телефона.
"""
import base64
import json
import logging
import os
import re
import threading
import time
import zlib
from datetime import datetime

import krypto
import tickets
import windows
from einstellungen import TELEFON_APP

DATEI = tickets.ORDNER / "telefon.json"          # с каким телефоном мы связаны

# Только эти почтовые службы: Apple для iPhone, Google для Android. По другому адресу бот не отправит ничего.
ADRESSE = re.compile(r"https://([\w-]+\.push\.apple\.com|fcm\.googleapis\.com)(/[\w:/.-]{10,1000})", re.ASCII)

QR_PLATZ = 850                                   # знаков: такой код телефон ещё легко читает с экрана
wecker = threading.Event()                       # появился новый тикет, отправить сразу


# ------------------------------------------------------------ Telefon verbinden

def verbinden(code):
    """Код из приложения «Tickets». Сразу проверяем его первым сообщением. Вернуть итог и ответ службы.

    ja         телефон принял, связь запомнена
    offline    не дозвонились, прежняя связь осталась
    falsch     это не код, или телефон его больше не принимает. Прежняя связь осталась
    """
    try:
        ziel = _entziffern(code)
    except ValueError:
        return "falsch", 0
    ergebnis, antwort = _begruessen(ziel)
    if ergebnis == "ja":
        _speichern({**ziel, "seit": datetime.now().isoformat(timespec="seconds")})
    return ergebnis, antwort


def probe():
    """Послать связанному телефону пробное сообщение."""
    ziel = telefon()
    return _begruessen(ziel) if ziel else ("falsch", 0)


def _begruessen(ziel):
    antwort = _senden(ziel, packen({"art": "hallo"}))
    return "ja" if 200 <= antwort < 300 else "offline" if antwort <= 0 or antwort == 429 or antwort >= 500 else "falsch", antwort


def _entziffern(code):
    """Разобрать код. Он мог приехать письмом: с переносами строк и с подписью внизу."""
    _, marke, rest = code.rpartition("TICKETS1:")
    roh = re.sub(r"[^A-Za-z0-9+/]", "", rest.partition("=")[0])
    roh = roh[:-1] if len(roh) % 4 == 1 else roh
    text = base64.b64decode(roh + "=" * (-len(roh) % 4)).decode(errors="replace")
    teile, _ = json.JSONDecoder().raw_decode(text)                               # что после скобки, не важно
    if not marke or not isinstance(teile, list):
        raise ValueError("kein Code")
    return _pruefen(dict(zip(TEILE, teile)))


TEILE = {"adresse": 0, "schloss": 65, "siegel": 16, "privat": 32, "oeffentlich": 65}         # и сколько в них байтов


def _pruefen(ziel):
    """Адрес из списка и ключи нужной длины, иначе ValueError."""
    if not all(isinstance(ziel.get(teil), str) for teil in TEILE) or not ADRESSE.fullmatch(ziel["adresse"]) \
            or any(len(krypto.aus_b64(ziel[teil])) != laenge for teil, laenge in TEILE.items() if laenge):
        raise ValueError("kein Code")
    return ziel


def telefon():
    """Связанный телефон или None."""
    try:
        ziel = _pruefen(json.loads(DATEI.read_text(encoding="utf-8")))
        return ziel if ziel.get("seit") else None
    except (OSError, ValueError, AttributeError):
        return None


def _speichern(ziel):
    entwurf = DATEI.with_suffix(".neu")          # сначала записать целиком, потом одним действием подменить
    entwurf.write_text(json.dumps(ziel), encoding="utf-8")
    os.replace(entwurf, DATEI)


def trennen():
    DATEI.unlink(missing_ok=True)


def _noch_verbunden(ziel):
    """Пока мы отправляли, могли связать другой телефон. Его трогать нельзя."""
    return (telefon() or {}).get("adresse") == ziel["adresse"]


# ------------------------------------------------------------------ Paket packen

def packen(inhalt):
    """Сжатый JSON, записанный буквами и цифрами. Одинаковый в конверте и в QR-коде."""
    roh = json.dumps(inhalt, ensure_ascii=False, separators=(",", ":")).encode()
    presse = zlib.compressobj(9, zlib.DEFLATED, -15)
    return krypto.b64(presse.compress(roh) + presse.flush())


def brief(ticket, platz):
    """Тикет для телефона, не длиннее platz знаков. Если жалобу пришлось обрезать, это видно."""
    felder = {name: ticket[name] for name in ("nummer", "bereich", "kurz", "grund", "vorschlag", "kontakt")}
    felder["erstellt"] = datetime.fromisoformat(ticket["erstellt"]).astimezone().isoformat()    # с часовым поясом
    meldung, geprueft, gekuerzt = ticket["meldung"], list(ticket["geprueft"]), ""
    while True:
        paket = packen({"art": "ticket", **felder, "meldung": meldung + gekuerzt, "geprueft": geprueft})
        if len(paket) <= platz or not meldung:
            return paket
        if len(meldung) > 200 or not geprueft:
            meldung, gekuerzt = meldung[:len(meldung) * 4 // 5], " … (gekürzt)"
        else:
            geprueft.pop(0)                      # старые проверки менее важны


def qr_text(ticket):
    """Что стоит в QR-коде: адрес приложения, а за знаком # сам тикет.

    Приложение «Tickets» читает его без интернета. Любая другая камера откроет ту же страницу,
    и тикет можно передать дальше сообщением. Всё после # браузер никуда не отправляет.
    """
    return TELEFON_APP + "#t=" + brief(ticket, QR_PLATZ)


# --------------------------------------------------------------------- Abschicken

def _senden(ziel, paket, thema=""):
    """Отправить один пакет. Вернуть ответ почтовой службы, например 201 «принято».

    Не дозвонились: вернуть номер ошибки Windows с минусом, например -12007 «такого имени в сети нет».
    """
    server, pfad = ADRESSE.fullmatch(ziel["adresse"]).groups()
    try:
        konvert = krypto.verschluesseln(paket.encode(), krypto.aus_b64(ziel["schloss"]), krypto.aus_b64(ziel["siegel"]))
        kopf = {"TTL": str(28 * 24 * 3600), "Urgency": "high", "Content-Type": "application/octet-stream",
                "Content-Encoding": "aes128gcm", "Authorization": _ausweis(ziel, server)}
        if thema:
            kopf["Topic"] = thema                # тот же тикет второй раз заменит первый, а не придёт дважды
        return windows.https_schicken(server, pfad, kopf, konvert)
    except OSError as fehler:
        return -(getattr(fehler, "winerror", None) or 0)


def _ausweis(ziel, server):
    """Подпись отправителя. Apple просит делать новую не чаще раза в час, поэтому она лежит рядом и живёт 12 часов."""
    alt = ziel.get("ausweis") or {"bis": 0}
    if not 600 < alt["bis"] - time.time() <= 12 * 3600:
        bis = int(time.time()) + 12 * 3600
        ziel["ausweis"] = {"bis": bis, "text": krypto.ausweis(krypto.aus_b64(ziel["privat"]), krypto.aus_b64(ziel["oeffentlich"]),
                                                              f"https://{server}", TELEFON_APP, bis)}
        if "seit" in ziel and _noch_verbunden(ziel):
            _speichern(ziel)
    return ziel["ausweis"]["text"]


def briefkasten(melden):
    """Работает, пока открыт бот: отправляет всё, что ждёт. melden(номер, как) говорит разговору, что вышло."""
    while True:
        wecker.clear()
        try:
            pause = _leeren(melden)
        except Exception:                        # что бы ни случилось с одной попыткой, следующая будет
            logging.getLogger(__name__).exception("Fehler beim Versand")
            pause = 60
        wecker.wait(pause)


def _leeren(melden):
    """Один обход. Вернуть, через сколько секунд пробовать снова."""
    for ticket in tickets.wartende():
        ziel, nummer = telefon(), ticket["nummer"]
        antwort = _senden(ziel, brief(ticket, krypto.PLATZ), nummer) if ziel else 410
        if 200 <= antwort < 300:
            wie = "ja"
        elif antwort in (404, 410):              # приложение удалили или связали заново: этого адреса больше нет
            if ziel and _noch_verbunden(ziel):
                trennen()
            wie = ""
        else:
            tickets.versand_merken(nummer, "wartet")
            melden(nummer, "wartet")
            return 600 if antwort > 0 else 15    # служба отказала: не надоедать. Нет сети: скоро снова
        tickets.versand_merken(nummer, wie)
        melden(nummer, wie)
    return None                                  # всё отправлено: спать, пока не разбудят
