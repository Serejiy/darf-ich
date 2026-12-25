"""Запасной вариант для слабых компьютеров: жалобу понимаем без ИИ, по знакомым словам.

Каждое знакомое слово даёт своей теме очки, встретилось дважды: даёт дважды.
Побеждает тема, у которой их явно больше. Если неясно, бот не гадает, а
показывает четыре кнопки.

Слова записаны кусочками: «druck» найдётся и в «Netzwerkdrucker». Пробел в
начале значит «слово начинается здесь». Список может дополнить IT.
"""

WOERTER = {
    "drucker": {
        "druck": 3, "druk": 3, "print": 3, "papier": 3, "toner": 3, "tinte": 3, "patrone": 3, " blatt": 2,
        "blaetter": 2, "streifen": 1, "warteschlange": 2,
        "друк": 3, "принтер": 3, "печат": 3, "папер": 2, "бумаг": 2,
        " unter druck": -3, "papierkorb": -3, "eindruck": -3,
    },
    "webseite": {
        "internet": 3, "webs": 1, "websit": 2, "homepage": 3, "browser": 3, " www": 3, "://": 3, ".de": 3, ".com": 3, ".org": 3,
        "seite": 2, " page": 2, "wlan": 3, "w-lan": 3, "wifi": 3, "router": 3, "dinosaurier": 3, "chrome": 2,
        "firefox": 2, "google": 2, "verbindung": 2, "neu geladen": 2, " offline": 1, "netzwerk": 1, "surfen": 3,
        "laedt": 1, " laden": 1, " oeffnen": 1, "aufruf": 1, "angezeigt": 1, "erreichbar": 1, "geht nicht auf": 1,
        " load": 1, " open": 1,
        "інтернет": 3, "интернет": 3, "сайт": 3, "браузер": 3, "сторінк": 3, "страниц": 3,
    },
    "langsam": {
        "langsa": 3, "lahm": 3, "traege": 3, "haeng": 3, "friert": 3, "eingefroren": 3, "ruckel": 3, "stockt": 3,
        "schneller": 3, " dauert": 2, " ewig": 2, "sanduhr": 3, "luefter": 3, "foehn": 2, "schnecke": 3, "kriecht": 3,
        "bleibt stehen": 3, "vom fleck": 3, "kaffee holen": 3, "keine rueckmeldung": 3, "reagiert": 2,
        "reagiert nicht": 1, " minute": 1, " slow": 3, "laggt": 3, "freez": 3, "frozen": 3, "anhaeng": -3,
        "гальму": 3, "тормоз": 3, "повільн": 3, "медленн": 3, "завис": 3, "висне": 3, "лага": 3,
    },
    "sonstiges": {
        "passwor": 5, "kennwor": 5, "zugang": 3, "zugriff": 3, "einlogg": 3, " login": 3, "anmeld": 3, "gesperrt": 3,
        " konto": 3, "freigabe": 3, "ordner": 3, "datei": 2, "geloescht": 2, " mail": 3, "e-mail": 3, "outlook": 3,
        "meeting": 3, " teams": 2, " zoom": 2, "mikro": 3, "kamera": 3, "kopfhoerer": 3, "hoert mich": 3, " ton ": 3,
        "tastatur": 3, " maus": 2, "monitor": 3, "bildschirm": 2, "virus": 3, "phishing": 3, "installier": 3,
        "update": 1, " excel": 2, " akku": 3, "ladekabel": 3, " regeln": 2, " loesch": 3, "anhang": 3, "anhaeng": 3,
        "парол": 5, "доступ": 3, "папк": 3, "пошт": 3, "почт": 3, "клавіатур": 3, "клавиатур": 3,
    },
}


def waehle_punkt(meldung):
    """Жалоба -> тема из списка или None, если по словам не ясно."""
    text = " " + " ".join(meldung.lower().split()) + " "
    for alt, neu in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(alt, neu)
    punkte = {thema: sum(zahl * text.count(wort) for wort, zahl in woerter.items()) for thema, woerter in WOERTER.items()}
    erster, zweiter = sorted(punkte, key=punkte.get, reverse=True)[:2]
    klar = punkte[erster] >= 3 and punkte[erster] - max(punkte[zweiter], 0) >= 2
    return erster if klar else None
