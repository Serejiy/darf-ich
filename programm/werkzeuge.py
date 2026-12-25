"""Список всего, что бот умеет: три проверки и две починки. Больше ничего нет.

Проверка только смотрит и возвращает Befund, то есть находку.
Починка меняет ровно то, что было в находке, и только если там всё по-прежнему.
"""
import ipaddress
import re
import socket
import time
from typing import NamedTuple, Optional

import windows
from einstellungen import AB_PROZENT, FIRMEN_UMWEGE, VERGLEICHSSEITE
from sprachen import T


def sauber(text):
    """Убрать невидимые знаки: ими можно подделать вид текста, например написать его задом наперёд."""
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u061c\u200b-\u200f\u2028-\u202e\u2060-\u2069\ufeff"
                  r"\ud800-\udfff\U000e0000-\U000e007f]", "", text)


# ---------------------------------------------------------------- Webseite

class SeitenBefund(NamedTuple):
    lage: str                 # что нашли, одно слово. Что из этого следует, решает ablauf.py
    umweg: Optional[str]      # через кого Windows отправляет страницу
    einstellung: object       # настройка целиком, чтобы вернуть её назад
    fuer_it: tuple            # строки для тикета


# Только привычные окончания, иначе «bericht.docx» тоже сойдёт за адрес.
ENDUNGEN = "de|com|org|net|eu|info|berlin|gov|edu|io|app|at|ch|fr|pl|uk|ua|tv"
IM_TEXT = re.compile(rf"(?<![\w@.-])((?:[a-z0-9äöüß-]+\.)+(?:{ENDUNGEN}))(?![\w-]|\.\w)", re.IGNORECASE)
GUELTIG = re.compile(r"(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{0,61}[a-z0-9]")


def adresse_finden(meldung):
    """Назвал ли человек сайт в своих словах? Если несколько, то последний. Если нет: None."""
    namen = [adresse_pruefen(treffer) for treffer in IM_TEXT.findall(meldung)]
    return next((name for name in reversed(namen) if name), None)


def adresse_pruefen(eingabe):
    """Оставить от введённого только имя сайта. Не похоже на сайт: None."""
    name = re.sub(r"^[a-z]+://", "", eingabe.strip().lower())
    name = re.split(r"[/?#:\s]", name)[0].rstrip(".")
    try:
        name = name.encode("idna").decode("ascii")     # müller.de -> xn--mller-kva.de
    except UnicodeError:
        return None
    return name if GUELTIG.fullmatch(name) else None


def pruefe_webseite(adresse):
    """Отвечает ли сайт напрямую, и не ведёт ли к нему сломанный Umweg (Proxy)?"""
    einstellung = windows.umweg_lesen()
    umweg = windows.umweg_fuer(adresse, einstellung)
    direkt = _antwortet(adresse, 443)
    ohne = T("keiner eingetragen, automatische Suche ist an") if einstellung.automatisch else T("keiner")
    fuer_it = [T("{adresse} direkt erreichbar: ja" if direkt else "{adresse} direkt erreichbar: nein", adresse=adresse),
               T("Proxy für diese Seite: {proxy}", proxy=kurz(umweg) or ohne)]

    def befund(lage, *mehr):
        return SeitenBefund(lage, umweg, einstellung, tuple(fuer_it) + mehr)

    if umweg:
        ziele = {_teile(einzelner) for einzelner in re.split(r"[;\s]+", umweg) if einzelner}
        if any(_antwortet(*ziel) for ziel in ziele):
            return befund("umweg_antwortet", T("Der Proxy antwortet."))
        fuer_it.append(T("Der Proxy antwortet nicht."))
        if not direkt:
            return befund("umweg_und_seite")
        if windows.umweg_vorgegeben() or not windows.umweg_aenderbar() or ziele & {_teile(f) for f in FIRMEN_UMWEGE}:
            return befund("umweg_vorgabe", T("Die Einstellung ist vorgegeben oder gehört zu einem VPN."))
        # Чинить можно только Proxy, который указывает на сам этот компьютер и молчит: это остатки
        # удалённой программы. Всё остальное похоже на Proxy фирмы, его убирать нельзя.
        if not all(_hier(name) for name, _ in ziele):
            return befund("umweg_woanders")
        return befund("umweg_defekt")
    if direkt:
        return befund("geht")
    if not _antwortet(VERGLEICHSSEITE, 443):
        return befund("offline", T("{adresse} erreichbar: nein", adresse=VERGLEICHSSEITE))
    if not _gibt_es(adresse):
        return befund("unbekannt", T("Diese Adresse kennt das Internet nicht (DNS)."))
    return befund("seite_weg", T("{adresse} erreichbar: ja", adresse=VERGLEICHSSEITE))


def repariere_webseite(adresse, befund):
    """Убрать сломанный Umweg. Не помогло: сразу вернуть как было и убедиться, что вернулось.

    geht         сайт снова открывается
    veraendert   на компьютере уже не то, что человек разрешил менять. Ничего не тронуто
    zurueck      не помогло, прежняя настройка на месте
    unklar       не помогло, и вернуть её не получилось
    """
    jetzt = pruefe_webseite(adresse)
    if (jetzt.lage, jetzt.umweg, jetzt.einstellung) != ("umweg_defekt", befund.umweg, befund.einstellung):
        return "veraendert"
    neu = _ohne_umweg(befund.einstellung)
    try:
        if _schreiben(neu) and not windows.umweg_fuer(adresse, neu) and _antwortet(adresse, 443):
            return "geht"
    except Exception:            # что бы ни сломалось посередине, человек не должен остаться с половиной починки
        pass
    try:
        return "zurueck" if _schreiben(befund.einstellung) else "unklar"
    except Exception:
        return "unklar"


def zurueck_webseite(befund):
    """Вернуть прежнюю настройку, но только если после нас её никто не менял."""
    return windows.umweg_lesen() == _ohne_umweg(befund.einstellung) and _schreiben(befund.einstellung)


def _schreiben(umweg):
    """Записать и перечитать. True только тогда, когда в Windows действительно стоит то, что мы хотели."""
    windows.umweg_schreiben(umweg)
    for _ in range(10):
        if windows.umweg_lesen() == umweg:
            return True
        time.sleep(0.2)
    return False


def _ohne_umweg(alt):
    return alt._replace(skript=None) if alt.skript else alt._replace(server=None, ausnahmen=None)


def eintrag(befund):
    """Прежняя запись словами, чтобы человек из IT мог вернуть её руками."""
    alt = befund.einstellung
    return kurz(f"Skript {alt.skript}" if alt.skript else f"Server {alt.server}")


def kurz(text):
    """Для показа: без невидимых знаков и не длиннее строки."""
    return sauber(text or "")[:80]


def _hier(name):
    """Это адрес самого этого компьютера?"""
    try:
        return name == "localhost" or ipaddress.ip_address(name).is_loopback
    except ValueError:
        return False


def _antwortet(name, anschluss):
    """Постучаться и сразу уйти: ничего не отправляем и ничего не читаем."""
    try:
        socket.create_connection((name, anschluss), timeout=4).close()
        return True
    except (OSError, UnicodeError, OverflowError):
        return False


def _gibt_es(adresse):
    try:
        socket.getaddrinfo(adresse, 443)
        return True
    except (OSError, UnicodeError):
        return False


def _teile(umweg):
    """«http://Proxy.Firma.de:8080» -> ("proxy.firma.de", 8080)"""
    ziel = re.sub(r"^\w+://", "", umweg.strip().lower()).rstrip("/")
    name, _, anschluss = ziel.rpartition(":")
    return (name.strip("[]"), int(anschluss)) if name and anschluss.isdigit() else (ziel, 80)


# ------------------------------------------------------- Langsamer Computer

class TempoBefund(NamedTuple):
    lage: str                 # programm | geschuetzt | system | ruhig
    programm: object          # самая прожорливая программа
    gesamt: int               # общая нагрузка в процентах
    fuer_it: tuple
    fenster: int = 0          # сколько окон закроется вместе с ней


def pruefe_tempo():
    """Какая одна программа берёт больше всего процессора?"""
    liste, gesamt = windows.programme_messen()
    fuer_it = (T("Prozessor insgesamt: {prozent} %", prozent=gesamt),)
    if not liste or liste[0].prozent < AB_PROZENT:
        return TempoBefund("ruhig", None, gesamt, fuer_it + (T("Kein Programm fällt auf."),))
    top = liste[0]._replace(name=kurz(liste[0].name)[:40])
    fuer_it += (T("Am meisten braucht: {name} ({prozent} %)", name=top.name, prozent=top.prozent),)
    if windows.darf_zu(top):
        return TempoBefund("programm", top, gesamt, fuer_it, windows.fenster_zahl(top))
    return TempoBefund("geschuetzt" if top.meins else "system", top, gesamt, fuer_it)


def schliesse_programm(befund, zwingen=False):
    """Закрыть программу из находки. True, если она закрылась."""
    if not windows.darf_zu(befund.programm):
        return False
    return (windows.zwingend_schliessen if zwingen else windows.bitte_schliessen)(befund.programm)


# ------------------------------------------------------------------ Drucker

def pruefe_drucker():
    """Работает ли служба печати? Запускать её бот не умеет: это право есть только у IT."""
    return windows.druckdienst_laeuft()


# Сюда добавляется следующая проверка. Например, «Festplatte voll»:
# import shutil, а потом shutil.disk_usage("C:\\") скажет, сколько места осталось.
