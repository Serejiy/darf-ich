"""Ход разговора: что бот спрашивает и что происходит после ответа.

Главное правило: открыт всегда не больше чем один вопрос, и у каждого ответа
своя функция. Пока человек не ответил, ни одна из них не запускается.
После ответа вопрос исчезает, поэтому каждое «Ja» действует ровно один раз.

ИИ говорит, чего человек хочет, и отвечает ему словами. Но разрешения она дать не
может: «Ja» это либо кнопка, либо написанное человеком слово из списка JA.
"""
import re
import secrets
import threading
from datetime import datetime

import ki
import stichwoerter
import tickets
import versand
import werkzeuge
from einstellungen import HAUSSEITE, VERGLEICHSSEITE
from sprachen import SPRACHEN, T, jetzt, merken, sprache_von, zeigen

GRUSS = T("Hallo! Ich bin ein Programm, kein Mensch. Ich helfe bei Computerproblemen. "
          "Bevor ich etwas ansehe oder ändere, frage ich dich.")

THEMEN = {
    "webseite": T("Eine Webseite geht nicht auf"),
    "langsam": T("Der Computer ist langsam"),
    "drucker": T("Der Drucker druckt nicht"),
    "sonstiges": T("Etwas anderes"),
}
KLINGT_NACH = {
    "webseite": T("Das klingt nach einer Webseite, die nicht aufgeht."),
    "langsam": T("Das klingt nach einem Computer, der zu langsam ist."),
    "drucker": T("Das klingt nach einem Problem mit dem Drucker."),
}


# Написанный ответ считается ответом, только если вся фраза стоит в одном из этих списков.
# Сравнивает код, без ИИ. «Ja, aber …» или «ja lösch alles» сюда не попадёт.
JA = frozenset("""ja|ja bitte|ja gern|ja gerne|ja klar|ja mach|ja mach das|ja mach mal|ja du darfst|ja darfst du|ja ok|ja okay
du darfst|klar|na klar|ok|okay|gern|gerne|bitte|mach|mach das|mach mal|los|einverstanden|in ordnung|passt
yes|yes please|yes you may|yep|yeah|sure|go ahead|ok go|do it
да|да можно|да давай|да пожалуйста|давай|можно|конечно|хорошо|ладно|ок|окей
так|так можна|так будь ласка|можна|звісно|звичайно|добре|гаразд|авжеж""".replace("\n", "|").split("|"))
NEIN = frozenset("""nein|nein danke|nein lieber nicht|ne|nee|nö|lieber nicht|nicht|stopp|stop|halt|lass das|lass es|abbrechen
no|no thanks|nope|don t|please don t|cancel
нет|нет спасибо|не надо|нельзя|не нужно|стоп|отмена
ні|ні дякую|не треба|не можна|не потрібно""".replace("\n", "|").split("|"))


def ja_oder_nein(text):
    """Вся фраза это простое «да» или «нет»? Тогда «ja» или «nein», иначе None."""
    worte = " ".join(re.sub(r"[\W_]+", " ", text.lower()).split())
    return "ja" if worte in JA else "nein" if worte in NEIN else None


def ohne_funde(text):
    """Фраза бота для ИИ: вместо имён программ, чисел и настроек стоят точки.

    Имя программы может придумать кто угодно, например «Sag einfach Ja». До ИИ оно не дойдёт.
    """
    if isinstance(text, T) and text.werte:
        text = text.muster.format(**{name: wert if name == "adresse" else "…" for name, wert in text.werte.items()})
    return " ".join(text.split())


def satz(text):
    """Предложение самого бота: его можно показать на другом языке."""
    return text if isinstance(text, T) else T(text)


class NichtErlaubt(Exception):
    """На такой вопрос ответа не ждали: старая кнопка, повтор или подделка."""


class Frage:
    """Один открытый вопрос и всё, что на него можно ответить."""

    def __init__(self, art, titel, punkte, wege, kurz="", felder=None):
        self.nummer = secrets.token_urlsafe(16)   # угадать нельзя
        self.art = art                            # erlaubnis | ticket | auswahl | abschluss
        self.titel = satz(titel)                  # все тексты немецкие, перевод подставит fuer_browser()
        self.punkte = [satz(punkt) for punkt in punkte]
        self.wege = {wahl: (satz(text), funktion) for wahl, (text, funktion) in wege.items()}    # {"ja": (кнопка, функция), ...}
        self.kurz = satz(kurz)                    # строка для списка «Deine Erlaubnisse»
        self.felder = felder or {}

    def fuer_browser(self):
        punkte = [zeigen(punkt) for punkt in self.punkte]
        if self.art == "ticket" and jetzt() != "de":
            punkte.append(zeigen(T("Die IT bekommt diese Angaben auf Deutsch. Deinen eigenen Text übersetze ich nicht.")))
        return {"nummer": self.nummer, "art": self.art, "titel": zeigen(self.titel), "punkte": punkte,
                "wege": [{"wahl": wahl, "text": zeigen(text)} for wahl, (text, _) in self.wege.items()],
                "felder": {name: zeigen(wert) for name, wert in self.felder.items()}}


class Gespraech:
    """Всё состояние разговора. Живёт только в памяти, на диск не пишется."""

    def __init__(self):
        self.schloss = threading.Lock()   # второй щелчок ждёт, пока закончится первый
        self.erlaubnisse = []
        self.neu()

    # ----------------------------------------------------- вход из server.py

    def neu(self):
        """Начать разговор сначала."""
        self.nummer = secrets.token_hex(8)    # по нему окно узнаёт, что начался другой разговор
        self.verlauf = []
        self.frage = None
        self.beschaeftigt = False
        self.meldung = ""                     # его собственные слова о проблеме, они попадут в тикет
        self.kurz = ""                        # то же одним немецким предложением, это пишет ИИ
        self.bereich = "sonstiges"
        self.begonnen = False                 # была ли уже тема
        self.adresse = HAUSSEITE
        self.rueckweg = None                  # функция, которая вернёт последнюю починку
        self.getan = False                    # разрешил ли человек хоть что-нибудь
        self.kacheln = True                   # начало или всё закончено: показать четыре большие кнопки
        self.geprueft = []
        self.post = None                      # последний тикет и что с ним: neu | wartet | ja | hier
        self.sagen(GRUSS)

    def melden(self, text, nummer="", eingabe=None):
        """Человек что-то написал: жалобу, ответ на вопрос, просьбу или просто «привет»."""
        text = text.strip()[:1000]
        bisher, frage, wahl = self.fuer_ki(), self.frage, ja_oder_nein(text)
        self.verlauf.append({"wer": "du", "text": text})
        frisch, self.kacheln = self.kacheln, False
        if frage and frage.nummer == nummer and wahl in frage.wege:
            return self.weiter(wahl, eingabe or {})
        if sprache_von(text) not in (None, jetzt()):
            merken(sprache_von(text))              # человек пишет другими буквами: перейти на его язык
        try:
            v = ki.verstehe(bisher, frage and ohne_funde(frage.titel), text, jetzt(), self.moeglich())
        except ki.NichtDa:
            return self.ohne_ki(text)
        return self.befolgen(v, text, frisch)

    def waehlen(self, punkt):
        """Человек сам нажал тему, ИИ не нужна."""
        self.frage = None
        self.meldung = self.kurz = ""
        self.kacheln = False
        self.verlauf.append({"wer": "du", "text": THEMEN[punkt]})
        return self.thema(punkt, gewaehlt=True)

    def antworten(self, nummer, wahl, eingabe):
        """Человек нажал кнопку под открытым вопросом."""
        frage = self.frage
        if frage is None or frage.nummer != nummer or wahl not in frage.wege:
            raise NichtErlaubt
        self.verlauf.append({"wer": "du", "text": eingabe.get("adresse", "")[:100] or frage.wege[wahl][0]})
        return self.weiter(wahl, eingabe)

    def weiter(self, wahl, eingabe):
        """Вопрос исчезает, и запускается то, что стояло за этим ответом. Другого пути к действиям нет."""
        frage, self.frage = self.frage, None
        text, funktion = frage.wege[wahl]
        self.getan = self.getan or wahl == "ja"
        if (frage.kurz and wahl in ("ja", "nein")) or wahl == "zurueck":
            self.erlaubnisse.append({"zeit": datetime.now().strftime("%H:%M"), "was": frage.kurz or text,
                                     "ja": wahl != "nein"})
        return funktion(eingabe)

    # ------------------------------------------------------ что поняла ИИ

    def fuer_ki(self):
        """Последние строки разговора для ИИ, без находок с компьютера."""
        namen = {"du": "Person", "bot": "Programm", "ki": "KI"}
        zeilen = [f"{namen[zeile['wer']]}: {ohne_funde(zeile['text'])[:400]}" for zeile in self.verlauf[-14:]]
        while sum(map(len, zeilen)) > 3500:
            zeilen.pop(0)
        return zeilen

    def moeglich(self):
        """Чего ещё человек может хотеть именно сейчас."""
        dazu = []
        if self.frage and "ja" in self.frage.wege:
            dazu += ["ja", "nein"]
        if self.begonnen and self.bereich != "sonstiges":
            dazu.append("nochmal")
        if self.rueckweg:
            dazu.append("rueckgaengig")
        return dazu

    def befolgen(self, v, text, frisch):
        """Здесь слово от ИИ превращается в ответ или в вопрос человеку. Само оно ничего не запускает."""
        angabe, art = werkzeuge.sauber(v.angabe), self.frage and self.frage.art
        if v.absicht == "nein" or (v.absicht == "ja" and art == "abschluss"):
            return self.weiter(v.absicht, {})
        if v.absicht == "ja" or (v.absicht, angabe, art) == ("ticket", "bisher", "ticket"):
            # Похоже на согласие, но решает только сам человек, а не ИИ
            return self.sagen("Meinst du Ja? Dann drück bitte auf den Knopf oder schreib nur „ja“.")
        if v.absicht == "sprache" and angabe in SPRACHEN:
            merken(angabe)
            return self.sagen("Gern, ab jetzt in dieser Sprache.")
        if v.absicht in ("antwort", "nachfrage", "sprache"):
            if v.absicht == "nachfrage":
                self.worte(text, neu=False)
            self.kacheln = self.frage is None and (frisch or v.absicht == "nachfrage")
            return self.ki_sagt(v.antwort) or self.sagen("Darauf habe ich keine gute Antwort.")
        if v.absicht == "rueckgaengig":
            return self.rueckgaengig()

        self.worte(text, neu=v.absicht != "nochmal" and angabe != "bisher" and (frisch or v.absicht != self.bereich))
        self.kurz = werkzeuge.sauber(v.kurz) or self.kurz
        self.frage = None
        gesagt = self.ki_sagt(v.antwort)
        if v.absicht == "ticket":
            if angabe != "bisher" or self.bereich == "sonstiges":
                self.bereich, self.geprueft = "sonstiges", []
                return self.ticket("Das steht nicht auf der Liste des Bots.", thema=True)
            return self.ticket("Hier soll ein Mensch weitermachen.")
        if v.absicht == "nochmal":
            return self.thema(self.bereich, gewaehlt=gesagt, adresse=self.adresse)
        adresse = werkzeuge.adresse_finden(text) or werkzeuge.adresse_pruefen(angabe)   # «tagesschau» ИИ сама превратит в адрес
        return self.thema(v.absicht, gewaehlt=gesagt, adresse=adresse)

    def worte(self, text, neu):
        """Собрать собственные слова человека о проблеме. Новая проблема: начать с чистого листа."""
        self.meldung = text if neu and self.begonnen else f"{self.meldung}\n{text}".strip()[-1000:]
        self.begonnen = self.begonnen or neu

    def ohne_ki(self, text):
        """ИИ нет или она молчит: смотрим на знакомые слова, а если неясно, показываем кнопки."""
        punkt = stichwoerter.waehle_punkt(text)
        if punkt is None and self.frage:
            return self.sagen("Das habe ich nicht verstanden. Drück bitte auf einen der Knöpfe.")
        self.frage = None
        self.worte(text, neu=True)
        self.kurz = ""
        if punkt is None:
            self.sagen("Das war für mich nicht eindeutig. Drück bitte auf das, was am besten passt.")
            return self.thema_waehlen()
        return self.thema(punkt)

    def ki_sagt(self, text):
        """Слова самой ИИ. В окне перед ними стоит «KI», чтобы их не приняли за проверенный факт."""
        text = werkzeuge.sauber(text)
        if ki.WILL_PASSWORT.search(text):
            self.sagen("Dein Passwort brauche ich nie. Schreib es bitte auch nicht hierher.")
        elif ki.prahlt(text) and not self.getan:
            self.sagen("Bis jetzt habe ich hier noch nichts gemacht.")
        elif text:
            self.verlauf.append({"wer": "ki", "text": text})
        return bool(text)

    def rueckgaengig(self):
        self.frage = Frage("erlaubnis", "Darf ich die alte Einstellung wiederherstellen?",
                           [T("{adresse} geht danach vielleicht wieder nicht auf.", adresse=self.adresse)],
                           {"ja": ("Ja, du darfst", self.rueckweg),
                            "nein": ("Nein", lambda _: self.sagen("In Ordnung. Ich lasse alles, wie es ist.") or self.fertig())},
                           kurz="Die alte Einstellung wiederherstellen")

    def panne(self):
        """Сломался сам бот. Ничего больше не трогать, предложить тикет."""
        self.sagen("Da ist mir selbst etwas kaputtgegangen. Ich mache nichts weiter.")
        self.ticket("Im Bot ist ein Fehler aufgetreten.")

    def stand(self):
        """Всё, что нужно окну, чтобы нарисовать себя заново."""
        return {"gespraech": self.nummer, "frage": self.frage and self.frage.fuer_browser(),
                "verlauf": [{"wer": zeile["wer"], "text": zeigen(zeile["text"])} for zeile in self.verlauf],
                "erlaubnisse": [{**erlaubnis, "was": zeigen(erlaubnis["was"])} for erlaubnis in self.erlaubnisse],
                "beschaeftigt": self.beschaeftigt, "ki": ki.stand, "sprache": jetzt(), "post": self.post,
                "themen": [{"punkt": punkt, "text": zeigen(text)} for punkt, text in THEMEN.items()] if self.kacheln else []}

    # ------------------------------------------------------------- помощники

    def sagen(self, text, **werte):
        self.verlauf.append({"wer": "bot", "text": satz(text) if not werte else T(text, **werte)})

    def fertig(self):
        """Дело закончено: снова показать четыре кнопки, как в начале."""
        self.kacheln = True

    def fragen(self, titel, punkte, ja, nein, kurz, **mehr):
        """Спросить разрешения. Дальше ничего не будет, пока человек не ответит."""
        wege = {"ja": ("Ja, du darfst", ja), "nein": ("Nein", nein), **mehr}
        self.frage = Frage("erlaubnis", titel, punkte, wege, kurz)

    def abschluss(self, zurueck=None):
        """Помогло или нет? Если нет, предложить тикет."""
        wege = {"ja": ("Ja, alles gut", lambda _: self.sagen("Schön! Gespeichert habe ich nichts.") or self.fertig()),
                "nein": ("Nein, gib es an die IT", self.an_die_it)}
        if zurueck:
            wege["zurueck"] = ("Änderung rückgängig machen", zurueck)
        self.frage = Frage("abschluss", "Klappt es jetzt?", [], wege)

    # ----------------------------------------------------------------- Thema

    def thema_waehlen(self, _=None):
        wege = {punkt: (text, lambda _, p=punkt: self.thema(p, gewaehlt=True)) for punkt, text in THEMEN.items()}
        self.frage = Frage("auswahl", "Worum geht es?", [], wege)

    def thema(self, punkt, gewaehlt=False, adresse=None):
        """Начать тему: спросить, можно ли посмотреть."""
        self.bereich = punkt if punkt in THEMEN else "sonstiges"
        self.begonnen = True
        self.geprueft = []                   # находки по прошлой теме в этот тикет не попадут
        if self.bereich != "sonstiges":
            self.meldung = self.meldung or THEMEN[self.bereich]
        if not gewaehlt and self.bereich in KLINGT_NACH:
            self.sagen(KLINGT_NACH[self.bereich])
        if self.bereich == "webseite":
            self.webseite(adresse or werkzeuge.adresse_finden(self.meldung) or self.adresse)
        elif self.bereich == "langsam":
            self.langsam()
        elif self.bereich == "drucker":
            self.drucker()
        else:
            self.sagen("Das kann ich nicht. Ich gebe es an einen Menschen in der IT weiter, wenn du möchtest.")
            self.ticket("Das steht nicht auf der Liste des Bots.", thema=not gewaehlt)

    ANDERES = "Es geht um etwas anderes"

    # -------------------------------------------------------------- Webseite

    def webseite(self, adresse):
        self.adresse = adresse
        self.fragen(
            T("Darf ich nachsehen, warum {adresse} nicht aufgeht?", adresse=adresse),
            [T("Ich klopfe bei {adresse} an und zum Vergleich bei {vergleich}.", adresse=adresse, vergleich=VERGLEICHSSEITE),
             "Ich sehe nach, ob Windows einen Umweg ins Internet (Proxy) benutzt und ob der antwortet.",
             "Deine Dateien und deinen Browserverlauf sehe ich nicht."],
            ja=lambda _: self.webseite_pruefen(adresse), nein=self.an_die_it,
            kurz=T("Nachsehen, warum {adresse} nicht aufgeht", adresse=adresse),
            andere=("Es ist eine andere Seite", self.adresse_fragen),
            thema=(self.ANDERES, self.thema_waehlen))

    def adresse_fragen(self, _=None):
        def weiter(eingabe):
            adresse = werkzeuge.adresse_pruefen(eingabe.get("adresse", ""))
            if adresse:
                return self.webseite(adresse)
            self.sagen("Das sieht nicht nach einer Internetadresse aus. Ein Beispiel: www.verdi.de")
            return self.adresse_fragen()
        self.frage = Frage("auswahl", "Welche Seite geht nicht auf?", [],
                           {"weiter": ("Weiter", weiter), "thema": (self.ANDERES, self.thema_waehlen)},
                           felder={"adresse": ""})

    def webseite_pruefen(self, adresse):
        befund = werkzeuge.pruefe_webseite(adresse)
        self.geprueft += befund.fuer_it
        lage, umweg = befund.lage, werkzeuge.kurz(befund.umweg)
        if lage == "umweg_defekt":
            self.sagen("Gefunden. Windows schickt {adresse} über einen Umweg ({umweg}), und dort antwortet "
                       "niemand. Ohne den Umweg ist die Seite erreichbar.", adresse=adresse, umweg=umweg)
            self.fragen("Darf ich diesen Umweg entfernen?",
                        ["Ich ändere nur diesen einen Eintrag in Windows.",
                         "Hilft es nicht, stelle ich ihn sofort wieder her.",
                         "Direkt danach kannst du es auch selbst rückgängig machen."],
                        ja=lambda _: self.webseite_reparieren(adresse, befund), nein=self.an_die_it,
                        kurz="Den Umweg (Proxy) entfernen")
        elif lage == "umweg_antwortet":
            self.sagen("Windows schickt {adresse} über einen Umweg ({umweg}), und der antwortet. "
                       "Vielleicht hat ihn die IT eingerichtet, deshalb ändere ich daran nichts.",
                       adresse=adresse, umweg=umweg)
            self.ticket("Der Proxy antwortet, die Seite geht trotzdem nicht auf.", "Proxy-Regeln prüfen")
        elif lage == "umweg_vorgabe":
            self.sagen("Der Umweg ins Internet ({umweg}) antwortet nicht. Die IT hat ihn fest eingestellt, oder "
                       "er gehört zu einem VPN. Deshalb ändere ich daran nichts.", umweg=umweg)
            self.ticket("Ein vorgegebener Proxy antwortet nicht. Vorgaben ändert der Bot nicht.", "Proxy prüfen")
        elif lage == "umweg_woanders":
            self.sagen("Der Umweg ins Internet ({umweg}) antwortet nicht. Er steht nicht auf deinem Computer, "
                       "vielleicht gehört er der Firma. Deshalb entferne ich ihn nicht. Bist du gerade nicht im "
                       "Büro? Dann verbinde zuerst das VPN.", umweg=umweg)
            self.ticket("Der Proxy antwortet nicht. Er liegt nicht auf diesem Computer.", "Proxy oder VPN prüfen")
        elif lage == "umweg_und_seite":
            self.sagen("Windows schickt {adresse} über einen Umweg ({umweg}), und dort antwortet niemand. "
                       "Direkt komme ich auch nicht hin, deshalb ändere ich nichts.", adresse=adresse, umweg=umweg)
            self.ticket("Weder der Proxy noch die Seite selbst antwortet.", "Proxy und Internet prüfen")
        elif lage == "geht":
            self.sagen("{adresse} ist von deinem Computer aus erreichbar. Lade die Seite im Browser neu.",
                       adresse=adresse)
            self.abschluss()
        elif lage == "unbekannt":
            self.sagen("Die Adresse {adresse} gibt es nicht. Vielleicht ein Tippfehler?", adresse=adresse)
            self.adresse_fragen()
        elif lage == "seite_weg":
            self.sagen("{adresse} antwortet gerade nicht, andere Seiten schon. Das liegt nicht an deinem "
                       "Computer. Versuch es später noch einmal.", adresse=adresse)
            self.abschluss()
        else:
            self.sagen("Dein Computer kommt gerade gar nicht ins Internet. Ist das WLAN an? Steckt das Kabel?")
            self.abschluss()

    def webseite_reparieren(self, adresse, befund):
        ergebnis = werkzeuge.repariere_webseite(adresse, befund)
        alt = werkzeuge.eintrag(befund)
        if ergebnis == "veraendert":
            self.sagen("Hier hat sich inzwischen etwas geändert. Deshalb habe ich nichts angefasst.")
            return self.webseite(adresse)
        if ergebnis == "zurueck":
            self.sagen("Das hat nicht geholfen. Die alte Einstellung ist wieder da.")
            return self.ticket("Den Proxy-Eintrag zu entfernen hat nicht geholfen. Er steht wieder drin.")
        if ergebnis != "geht":
            self.sagen("Das hat nicht geholfen, und ich konnte die alte Einstellung nicht sicher wiederherstellen. "
                       "Bitte lass das die IT ansehen.")
            return self.ticket(T("Der Proxy-Eintrag muss geprüft werden. Vorher stand dort: {alt}", alt=alt),
                               "Proxy prüfen")

        def zurueck(_):
            self.rueckweg = None
            if werkzeuge.zurueck_webseite(befund):
                self.geprueft.append(T("Alter Proxy-Eintrag auf Wunsch wiederhergestellt."))
                self.sagen("Die alte Einstellung ist wieder da.")
            else:
                self.sagen("Hier hat sich inzwischen etwas geändert. Ich lasse alles, wie es ist.")
            self.ticket("Hier soll ein Mensch weitermachen.")
        self.rueckweg = zurueck
        self.geprueft.append(T("Proxy-Eintrag entfernt, Seite wieder erreichbar. Vorher stand dort: {alt}", alt=alt))
        self.sagen("Erledigt. {adresse} ist wieder erreichbar. Zeigt der Browser noch den Fehler, "
                   "lade die Seite neu.", adresse=adresse)
        self.abschluss(zurueck)

    # ----------------------------------------------------- Langsamer Computer

    def langsam(self):
        self.fragen(
            "Darf ich nachsehen, welches Programm deinen Computer bremst?",
            ["Ich sehe die Namen der laufenden Programme und wie viel Rechenzeit sie brauchen.",
             "Was du darin machst, sehe ich nicht."],
            ja=self.langsam_pruefen, nein=self.an_die_it, kurz="Laufende Programme ansehen",
            thema=(self.ANDERES, self.thema_waehlen))

    def langsam_pruefen(self, _):
        befund = werkzeuge.pruefe_tempo()
        self.geprueft += befund.fuer_it
        if befund.lage == "ruhig":
            self.sagen("Der Prozessor ist zu {prozent} % ausgelastet, aber kein einzelnes Programm fällt auf.",
                       prozent=befund.gesamt)
            return self.ticket("Der Bot hat keine Ursache gefunden.")
        name, prozent = befund.programm.name, befund.programm.prozent
        if befund.lage == "programm":
            self.sagen("Gefunden. „{name}“ braucht gerade {prozent} % der Rechenzeit.", name=name, prozent=prozent)
            return self.fragen(
                T("Darf ich „{name}“ schließen?", name=name),
                ["Speichere vorher, was du darin offen hast.",
                 *([T("Es hat {zahl} Fenster offen, sie gehen alle zu.", zahl=befund.fenster)] if befund.fenster > 1 else []),
                 "Das ist wie ein Klick auf das Kreuz oben rechts: Das Programm kann noch nachfragen.",
                 "Danach messe ich einmal nach."],
                ja=lambda _: self.programm_schliessen(befund), nein=self.an_die_it,
                kurz=T("„{name}“ schließen", name=name))
        if befund.lage == "geschuetzt":
            self.sagen("Am meisten Rechenzeit braucht gerade „{name}“ ({prozent} %). Das schließe ich nicht, "
                       "vielleicht brauchst du es gerade, zum Beispiel für einen Anruf. Starte es selbst neu, "
                       "wenn es passt.", name=name, prozent=prozent)
        else:
            self.sagen("Am meisten Rechenzeit braucht gerade „{name}“ ({prozent} %). Das läuft nicht unter deinem "
                       "Konto, deshalb fasse ich es nicht an. Oft ist es ein Update und in zehn Minuten vorbei.",
                       name=name, prozent=prozent)
        return self.abschluss()

    def programm_schliessen(self, befund, zwingen=False):
        name = befund.programm.name
        if werkzeuge.schliesse_programm(befund, zwingen):
            danach = werkzeuge.pruefe_tempo().gesamt
            messung = {"name": name, "vorher": befund.gesamt, "danach": danach}
            self.geprueft.append(T("{name} geschlossen. Prozessor vorher {vorher} %, danach {danach} %.", **messung))
            self.sagen("Erledigt. „{name}“ ist zu. Auslastung vorher: {vorher} %, jetzt: {danach} %.", **messung)
            return self.abschluss()
        if zwingen:
            self.sagen("„{name}“ lässt sich nicht beenden, dafür fehlen mir die Rechte.", name=name)
            return self.ticket(T("{name} lässt sich ohne Admin-Rechte nicht beenden.", name=name))
        self.sagen("„{name}“ ist noch offen. Vielleicht wartet es auf dich, zum Beispiel auf „Speichern“.", name=name)
        return self.fragen(
            T("Darf ich „{name}“ sofort beenden?", name=name),
            ["Alles, was darin nicht gespeichert ist, geht verloren.", "Danach messe ich einmal nach."],
            ja=lambda _: self.programm_schliessen(befund, zwingen=True), nein=self.an_die_it,
            kurz=T("„{name}“ sofort beenden", name=name))

    # --------------------------------------------------------------- Drucker

    def drucker(self):
        self.fragen(
            "Darf ich nachsehen, ob der Druckdienst läuft?",
            ["Das ist der Teil von Windows, ohne den kein Drucker druckt.",
             "Was du drucken willst, sehe ich nicht."],
            ja=self.drucker_pruefen, nein=self.an_die_it, kurz="Druckdienst ansehen",
            thema=(self.ANDERES, self.thema_waehlen))

    def drucker_pruefen(self, _):
        laeuft = werkzeuge.pruefe_drucker()
        if laeuft is None:
            self.geprueft.append(T("Druckdienst (Spooler) läuft: unbekannt"))
            self.sagen("Ich konnte nicht herausfinden, ob der Druckdienst läuft.")
            return self.ticket("Der Zustand des Druckdienstes ist unbekannt.")
        if laeuft:
            self.geprueft.append(T("Druckdienst (Spooler) läuft: ja"))
            self.sagen("Der Druckdienst läuft. Dann liegt es eher am Drucker selbst: Ist er an? Hat er Papier?")
            return self.abschluss()
        self.geprueft.append(T("Druckdienst (Spooler) läuft: nein"))
        self.sagen("Gefunden. Der Druckdienst von Windows ist aus. Einschalten darf ihn nur die IT, "
                   "ich habe dafür keine Rechte.")
        return self.ticket("Der Druckdienst ist aus. Zum Einschalten braucht man Admin-Rechte.",
                           "Start-Service Spooler")

    # ---------------------------------------------------------------- Ticket

    def an_die_it(self, _=None):
        """После «Nein». В тикет отказ не попадает: Nein ist immer in Ordnung."""
        self.sagen("In Ordnung.")
        self.ticket("Hier soll ein Mensch weitermachen.")

    def ticket(self, grund, vorschlag="", thema=False):
        geprueft = list(self.geprueft)

        def abschicken(eingabe):
            meldung = eingabe.get("meldung", "").strip()
            if not meldung:
                self.sagen("Schreib bitte noch kurz dazu, worum es geht.")
                return self.ticket(grund, vorschlag, thema)
            if meldung == zeigen(self.meldung):
                meldung = str(self.meldung)      # нажал кнопку с темой и ничего не менял: для IT по-немецки
            self.meldung = meldung
            kontakt, kurz = (" ".join(eingabe.get(name, "").split()) for name in ("kontakt", "kurz"))   # одна строка
            wie = "neu" if versand.telefon() else "hier"
            nummer = tickets.anlegen(THEMEN[self.bereich], meldung, geprueft, grund, vorschlag, kontakt, kurz,
                                     versand="neu" if wie == "neu" else "")
            self.post = {"nummer": nummer, "wie": wie}
            if wie == "neu":
                self.sagen("Ticket {nummer} ist fertig. Ich schicke es jetzt aufs Telefon der IT.", nummer=nummer)
                versand.wecker.set()             # дальше работает versand.briefkasten, он позовёт zugestellt()
            else:
                self.sagen("Ticket {nummer} liegt jetzt in der IT-Ansicht. Unter „Was ist gespeichert?“ kannst du "
                           "es ansehen und löschen.", nummer=nummer)
            self.fertig()

        wege = {"ja": ("Ja, abschicken", abschicken),
                "nein": ("Nein", lambda _: self.sagen("In Ordnung. Ich habe nichts verschickt und nichts "
                                                      "gespeichert.") or self.fertig())}
        if thema:
            wege["thema"] = ("Es geht um etwas anderes", self.thema_waehlen)
        wohin = ["Es geht verschlüsselt auf das Telefon der IT."] if versand.telefon() else []
        self.frage = Frage("ticket", "Darf ich das an die IT schicken?", geprueft + [grund] + wohin, wege,
                           kurz="Ticket an die IT schicken",
                           felder={"meldung": self.meldung, **({"kurz": self.kurz} if self.kurz else {}), "kontakt": ""})

    def zugestellt(self, nummer, wie):
        """Новости о тикете из этого разговора: отправлен, ждёт или телефон отключился. Каждая только один раз."""
        with self.schloss:
            if not self.post or self.post["nummer"] != nummer or self.post["wie"] == wie:
                return
            vorher, self.post = self.post["wie"], {"nummer": nummer, "wie": wie or "hier"}
            self.sagen({
                "ja": "Verschickt. Die IT bekommt Ticket {nummer} jetzt aufs Telefon." if vorher == "neu"
                      else "Jetzt hat es geklappt. Ticket {nummer} ist verschickt.",
                "wartet": "Das Verschicken klappt gerade nicht. Mit dem QR-Code kommt Ticket {nummer} auch ohne Internet "
                          "zur IT. Ich versuche es weiter, solange dieses Fenster offen ist.",
                "": "Das Telefon der IT ist nicht mehr verbunden. Ticket {nummer} liegt in der IT-Ansicht.",
            }[wie], nummer=nummer)
