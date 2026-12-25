"""Маленький веб-сервер: показывает окно и принимает нажатия кнопок.

Он слушает только этот компьютер. Перед каждым запросом стоит «вышибала»
(tuersteher): чужой сайт, чужая программа или старая вкладка не пройдут.

Пропуск нарочно лежит не в cookie. Cookie для 127.0.0.1 браузер показал бы
и любой другой программе на этом же адресе, а память вкладки видим только мы.
"""
import mimetypes
import secrets
import socket
import threading
import time

from flask import Flask, abort, jsonify, render_template, request

import ki
import tickets
import versand
from ablauf import Gespraech, NichtErlaubt
from einstellungen import TAGE, TELEFON_APP
from sprachen import T, jetzt, merken, zeigen
from uebersetzungen import SPRACHEN, WORTE
from werkzeuge import sauber

# Тип файла Python спрашивает у Windows, а другая программа могла записать туда для .js «обычный текст».
# Тогда браузер не выполнил бы наши скрипты и окно осталось бы пустым. Поэтому называем типы сами.
for typ, endung in (("text/javascript", ".js"), ("text/css", ".css"), ("image/svg+xml", ".svg"), ("font/woff2", ".woff2")):
    mimetypes.add_type(typ, endung)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20_000        # больше ни одна жалоба не занимает
app.json.sort_keys = False                       # поля в окне идут в том порядке, в каком их дал код

ADRESSE = ""                                     # «127.0.0.1:порт», ставит starten()
_sitzung = secrets.token_urlsafe(32)             # пропуск, который есть только у нашего окна
_schluessel = set()                              # одноразовые ключи для открытия окна
_fenster = {}                                    # открытые окна: номер -> до какого времени его ждать
erstes_fenster = threading.Event()              # первое окно открылось и отозвалось
vorfuehrung_oeffnen = None                       # открыть пульт для показа, ставит bot.py
gespraech = Gespraech()


# ------------------------------------------------------------------ Sicherheit

def neuer_schluessel():
    """Адрес, который откроет окно ровно один раз. Всё после # браузер никуда не отправляет."""
    schluessel = secrets.token_urlsafe(32)
    _schluessel.add(schluessel)
    return f"http://{ADRESSE}/#{schluessel}"


@app.before_request
def tuersteher():
    """Вышибала. Данные и команды получает только наше собственное окно."""
    if request.host != ADRESSE:                                            # чужое имя сайта (DNS-Rebinding)
        abort(403)
    if request.headers.get("Sec-Fetch-Site", "none") not in ("none", "same-origin"):   # чужая страница
        abort(403)
    if not request.path.startswith("/api/"):
        return                                                             # пустые страницы, данных в них нет
    if request.method == "POST":
        if request.headers.get("Origin") != f"http://{ADRESSE}":           # кнопку нажал чужой сайт (CSRF)
            abort(403)
        if not request.is_json:
            abort(415)
    if request.endpoint == "api_anmelden":
        return                                                             # здесь ключ меняют на пропуск
    if not secrets.compare_digest(request.headers.get("X-Darf-Ich", "").encode(), _sitzung.encode()):
        abort(403)


@app.after_request
def schutz(antwort):
    """Правила для браузера: только свои файлы, никаких чужих рамок, ничего не хранить."""
    antwort.headers["Content-Security-Policy"] = (
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; "
        "connect-src 'self'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'")
    antwort.headers["X-Content-Type-Options"] = "nosniff"
    antwort.headers["X-Frame-Options"] = "DENY"
    antwort.headers["Referrer-Policy"] = "no-referrer"
    antwort.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    antwort.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    antwort.headers["Cache-Control"] = "no-store"
    return antwort


@app.errorhandler(403)
def gesperrt(_):
    return render_template("gesperrt.html"), 403


def _eingabe():
    """Из присланного взять только известные поля и только обычный текст."""
    daten = request.get_json()
    if not isinstance(daten, dict):
        abort(400)
    return {name: sauber(wert) for name, wert in daten.items()
            if name in ("text", "punkt", "frage", "wahl", "adresse", "meldung", "kurz", "kontakt", "fenster", "schluessel", "sprache", "code")
            and isinstance(wert, str)}


# ---------------------------------------------------------------------- Seiten

@app.get("/")
def chat():
    return render_template("chat.html", tage=TAGE, ordner=tickets.ORDNER, sprachen=SPRACHEN, sprache=jetzt(),
                           mit_ki=ki.MIT_KI, telefon=versand.telefon() is not None, t=lambda text, **werte: zeigen(T(text, **werte)),
                           worte={name: zeigen(T(text)) for name, text in WORTE.items()})


@app.get("/it")
def it():
    """Страница специалиста: всегда немецкая, как и сами тикеты."""
    return render_template("it.html", vorfuehrung=vorfuehrung_oeffnen is not None, worte=WORTE)


@app.post("/api/sprache")
def api_sprache():
    try:
        merken(_eingabe().get("sprache", ""))
    except ValueError:
        abort(400)
    return jsonify({})


@app.post("/api/vorfuehrung")
def api_vorfuehrung():
    if vorfuehrung_oeffnen is None:
        abort(404)
    vorfuehrung_oeffnen()
    return jsonify({})


@app.post("/api/anmelden")
def api_anmelden():
    """Одноразовый ключ меняется на пропуск. Второй раз тот же ключ не подойдёт."""
    try:
        _schluessel.remove(_eingabe().get("schluessel", ""))    # проверить и сжечь одним действием
    except KeyError:
        abort(403)
    return jsonify({"pass": _sitzung})


# ------------------------------------------------------------------- Gespräch

@app.get("/api/stand")
def api_stand():
    return jsonify(gespraech.stand())


@app.post("/api/neu")
def api_neu():
    with gespraech.schloss:
        gespraech.neu()
        return jsonify(gespraech.stand())


@app.post("/api/melden")
def api_melden():
    """Новая жалоба: своими словами или кнопкой с темой."""
    daten = _eingabe()
    text, punkt = daten.get("text", "").strip(), daten.get("punkt")
    if not text and punkt not in ki.PUNKTE:
        abort(400)
    return _arbeiten(lambda: gespraech.melden(text, daten.get("frage", ""), daten) if text else gespraech.waehlen(punkt))


@app.post("/api/antworten")
def api_antworten():
    """Нажата кнопка под вопросом. Что она значит, знает только сервер."""
    daten = _eingabe()
    return _arbeiten(lambda: gespraech.antworten(daten.get("frage", ""), daten.get("wahl", ""), daten))


def _arbeiten(schritt):
    """Сделать один шаг разговора. Одновременно идёт только один."""
    status = 200
    with gespraech.schloss:
        gespraech.beschaeftigt = True
        try:
            schritt()
        except NichtErlaubt:
            status = 409
        except Exception:                       # поломка в самом боте: ничего не делать, отдать человеку
            app.logger.exception("Fehler im Ablauf")
            gespraech.panne()
        finally:
            gespraech.beschaeftigt = False
        return jsonify(gespraech.stand()), status


# -------------------------------------------------------------------- Tickets

@app.get("/api/tickets")
def api_tickets():
    return jsonify(tickets.alle())


@app.post("/api/tickets/<nummer>/<was>")
def api_ticket(nummer, was):
    aktion = {"loeschen": tickets.loeschen, "erledigen": tickets.erledigen}.get(was)
    if aktion is None or not aktion(nummer):
        abort(404)
    return jsonify(tickets.alle())


@app.get("/api/code/<nummer>")
def api_code(nummer):
    """Текст для QR-кода. Рисует его само окно, картинка нигде не сохраняется."""
    ticket = next((t for t in tickets.alle() if t["nummer"] == nummer), None)
    if ticket is None:
        abort(404)
    return jsonify({"text": versand.qr_text(ticket)})


# ----------------------------------------------------------- Telefon der IT

@app.get("/api/telefon")
def api_telefon(**mehr):
    """С каким телефоном мы связаны. Ключи и адрес телефона окно не получает."""
    ziel = versand.telefon()
    return jsonify({"app": TELEFON_APP, "seit": ziel and ziel.get("seit"), **mehr})


@app.post("/api/telefon/<was>")
def api_telefon_aendern(was):
    if was == "trennen":
        versand.trennen()
        return api_telefon()
    if was not in ("verbinden", "probe"):
        abort(404)
    ergebnis, antwort = versand.verbinden(_eingabe().get("code", "")) if was == "verbinden" else versand.probe()
    return api_telefon(ergebnis=ergebnis, antwort=antwort)


# -------------------------------------------------------------------- Fenster

@app.post("/api/fenster/<zustand>")
def api_fenster(zustand):
    """Окно говорит: «я открыто», «браузер меня усыпил» или «меня закрывают»."""
    nummer = _eingabe().get("fenster", "")[:40]
    geduld = GEDULD.get(zustand)
    if geduld and nummer and len(_fenster) < 50:
        _fenster[nummer] = time.monotonic() + geduld
        erstes_fenster.set()
    else:
        _fenster.pop(nummer, None)
    return "", 204


# Открытое окно отзывается каждые 20 секунд, скрытое раз в минуту. Уснувшее молчит, его ждём дольше.
GEDULD = {"offen": 150, "schlaeft": 3 * 3600}


def warten_bis_zu(nachlauf=10):
    """Ждать, пока человек не закроет последнее окно. Потом программа заканчивается сама."""
    zuletzt = leer_seit = time.monotonic()
    while True:
        time.sleep(1)
        jetzt = time.monotonic()
        pause = jetzt - zuletzt
        zuletzt = jetzt
        for nummer, bis in list(_fenster.items()):
            if pause > 30:                       # спал весь компьютер: дать окну время отозваться
                _fenster[nummer] = jetzt + GEDULD["offen"]
            elif jetzt > bis:
                _fenster.pop(nummer, None)
        if _fenster:
            leer_seit = jetzt
        elif jetzt - leer_seit > nachlauf:
            gespraech.schloss.acquire(timeout=60)    # не бросать починку на полпути, дать ей закончиться
            return


def starten():
    """Включить сервер на свободном порту, только для этого компьютера."""
    global ADRESSE
    from waitress import create_server
    tuer = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):       # Windows: никто другой не подсядет на этот же порт
        tuer.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    tuer.bind(("127.0.0.1", 0))
    dienst = create_server(app, sockets=[tuer], threads=8, ident=None, max_request_body_size=20_000)
    ADRESSE = f"127.0.0.1:{dienst.effective_port}"
    threading.Thread(target=dienst.run, daemon=True).start()
    return dienst
