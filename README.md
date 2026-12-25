![Darf ich? Ein IT-Helfer für Windows, der immer zuerst fragt. Im Fenster steht: Darf ich nachsehen, warum verdi.de nicht aufgeht? Daneben liegen die Tickets auf dem Telefon.](bilder/kopf.png)

<p align="center">
  <img alt="Windows 10 und 11" src="https://img.shields.io/badge/Windows-10_und_11-10263b">
  <img alt="Python 3.11" src="https://img.shields.io/badge/Python-3.11-10263b">
  <img alt="Die KI läuft lokal mit Ollama" src="https://img.shields.io/badge/KI-lokal_mit_Ollama-10263b">
  <img alt="Vier Sprachen" src="https://img.shields.io/badge/Sprachen-DE_EN_UK_RU-10263b">
  <a href="https://github.com/Serejiy/darf-ich/actions/workflows/pruefung.yml"><img alt="100 von 100 Angriffen abgewehrt" src="https://img.shields.io/badge/Angriffe-100_von_100_abgewehrt-ffcc33"></a>
  <a href="https://github.com/Serejiy/darf-ich/actions/workflows/pruefung.yml"><img alt="Ergebnis der letzten Prüfung auf Windows" src="https://img.shields.io/github/actions/workflow/status/Serejiy/darf-ich/pruefung.yml?branch=main&label=Pr%C3%BCfung"></a>
</p>

Du schreibst, was am Computer nicht geht, auch ungenau oder genervt. „Darf ich?“ versteht, worum es geht, und fragt vor jedem Schritt um Erlaubnis. Was er nicht lösen kann oder darf, bekommt ein Mensch in der IT als fertiges Ticket aufs Telefon.

<p align="center">
  <b><a href="../../releases/latest">Herunterladen</a></b> &nbsp;|&nbsp;
  <a href="#ausprobieren">Ausprobieren</a> &nbsp;|&nbsp;
  <a href="#so-ist-er-gebaut">So ist er gebaut</a> &nbsp;|&nbsp;
  <a href="SICHERHEIT.md">Sicherheit</a> &nbsp;|&nbsp;
  <a href="https://github.com/Serejiy/darf-ich-telefon">Die App fürs Telefon</a>
</p>

![Jemand schreibt, dass verdi.de nicht aufgeht. Der Bot fragt, ob er nachsehen darf, findet einen toten Umweg ins Internet, fragt noch einmal, entfernt ihn, und die Seite ist wieder erreichbar.](bilder/vorfuehrung.gif)

## Was ihn anders macht

- **Er fragt.** Vor jedem Blick und vor jeder Änderung. Nein ist immer in Ordnung. Gelb wird das Fenster nur, wenn er deine Erlaubnis braucht.
- **Die KI redet, der Code handelt.** Die KI versteht, was jemand meint, und antwortet. Nachsehen, reparieren oder selbst Ja sagen kann sie nicht.
- **Keine Cloud.** Die KI läuft auf dem eigenen Computer. Was du schreibst, verlässt ihn nur als Ticket, und erst nach „Ja, abschicken“.
- **Er kann zurück.** Vor einer Änderung merkt er sich die alte Einstellung. Hilft es nicht, steht sie sofort wieder da. Hilft es, macht ein Klick die Änderung rückgängig.

## Was er kann

| Problem | Er sieht nach | Er repariert |
|---|---|---|
| Webseite geht nicht auf | Antwortet die Seite? Führt ein toter Proxy dorthin? | Entfernt den toten Eintrag, wenn er auf den eigenen Computer zeigt. Einen Proxy der Firma fasst er nicht an |
| Computer ist langsam | Welches Programm braucht die meiste Rechenzeit? | Schließt dieses eine Programm |
| Drucker druckt nicht | Läuft der Druckdienst? | Nichts, das darf nur die IT. Es entsteht ein Ticket |
| Alles andere | Nichts | Nichts. Es entsteht ein Ticket |

Schreiben kann man ihm jederzeit, auch mitten in einer Frage: „Was ist ein Proxy?“, „Schau noch mal nach“, „Mach das rückgängig“, „Ich will mit einem Menschen reden“. Er spricht Deutsch, English, Українська und Русский. Die Angaben für die IT bleiben deutsch.

## Tickets aufs Telefon

Vorher zeigt er, was die IT bekommt. Meldung und Kurzfassung kann man noch ändern.

<table>
  <tr>
    <td width="50%"><img src="bilder/ticket.png" alt="Gelbes Feld mit der Frage: Darf ich das an die IT schicken? Darunter stehen die Prüfung, die Meldung, die Kurzfassung und der Kontakt."></td>
    <td width="50%"><img src="bilder/it-ansicht.png" alt="Die IT-Ansicht mit zwei offenen Tickets: Meldung, Prüfung, Grund, Vorschlag und Kontakt."></td>
  </tr>
  <tr>
    <td align="center">Das sieht, wer Hilfe braucht</td>
    <td align="center">Das sieht die IT</td>
  </tr>
</table>

**Mit Internet** schickt der Bot das Ticket verschlüsselt los, und das Telefon der IT meldet sich. Einen kaputten Proxy umgeht er dabei.

![Links der Bot: Verschickt. Rechts dasselbe Ticket in der App auf dem Telefon.](bilder/mit-internet.png)

**Ohne Internet** zeigt er einen QR-Code, in dem das ganze Ticket steckt. Die App liest ihn mit der Kamera, auch wenn beide Geräte offline sind. Kommt das Internet zurück, geht das Ticket zusätzlich von selbst raus.

![Links der Bot mit einem großen QR-Code, rechts das gescannte Ticket in der App.](bilder/ohne-internet.png)

<table>
  <tr>
    <td width="350"><img src="bilder/probe-ticket.png" width="324" height="324" alt="QR-Code mit einem ausgedachten Ticket"></td>
    <td><b>Probier es aus.</b> Scanne diesen Code mit der Kamera deines Handys. Darin steckt ein ausgedachtes Ticket. Dein Handy lädt nur eine leere Seite und zeigt das Ticket darin an, denn alles steht im Code selbst.</td>
  </tr>
</table>

## Ausprobieren

1. [`Darf-ich.exe`](../../releases/latest) herunterladen und doppelt anklicken. Das Programm fragt, ob es sich einrichten darf, und legt ein Symbol auf den Desktop. Administrator-Rechte braucht es nicht.
2. Für die KI [Ollama](https://ollama.com) installieren und in `cmd` das Modell laden: `ollama pull qwen3.5:9b-q4_K_M`. Es braucht eine Grafikkarte mit 8 GB. Ohne KI läuft der Bot auch, dann achtet er auf Stichwörter.
3. Für das Telefon in der IT-Ansicht auf „Telefon verbinden“ drücken und den drei Schritten folgen (iPhone ab iOS 16.4).

Die Datei ist nicht signiert. Zeigt Windows „Der Computer wurde durch Windows geschützt“, hilft „Weitere Informationen“ und dann „Trotzdem ausführen“. Alles liegt im Ordner `Darf-ich` im eigenen Benutzerordner. Wer ihn und das Symbol löscht, hat alles entfernt.

Zum Vorführen gibt es ein Pult: In der IT-Ansicht auf „Vorführung öffnen“ drücken. Es baut drei Störungen ein und nimmt sie wieder zurück. Dort startet man auch die beiden Prüfungen, 100 Angriffe auf den Bot und 58 Aufgaben für die KI.

## So ist er gebaut

```mermaid
%%{init: {"flowchart": {"rankSpacing": 32, "nodeSpacing": 34, "wrappingWidth": 340}}}%%
flowchart TD
    A["Du schreibst, was nicht geht"] --> B["Die KI versteht es und nennt eine Absicht"]
    B --> C{{"Darf ich nachsehen?"}}
    C -- Ja --> D["Fester Code sieht nach"]
    D --> E{{"Darf ich reparieren?"}}
    E -- Ja --> F["Reparieren und nachprüfen"]
    C -- Nein --> T{{"Darf ich das an die IT schicken?"}}
    D -- "darf nur die IT" --> T
    E -- Nein --> T
    F -- "hilft nicht" --> T
    T -- "Ja, Internet geht" --> U["Verschlüsselter Umschlag"]
    T -- "Ja, kein Internet" --> Q["QR-Code"]
    U --> P["App „Tickets“ auf dem Telefon"]
    Q --> P
    classDef frage fill:#ffcc33,stroke:#10263b,color:#10263b
    class C,E,T frage
```

- **Ihr Wort wird höchstens zu einer Frage.** Die KI nennt eine Absicht aus einer festen Liste. Als Ja gilt nur der Knopf oder ein getipptes Ja, das der Code selbst erkennt.
- **Sie sieht keine Namen von Programmen, keine Zahlen und keine Einstellungen.** Dort stehen für sie nur Punkte. So kann ihr niemand über den Namen eines Programms einen Befehl unterschieben.
- **Man sieht immer, wer spricht.** Vor Sätzen der KI steht „KI“, sie kann sich irren. Was geprüft ist, sagt der „Bot“.
- **Den Umschlag kann nur das verbundene Telefon öffnen.** Den Schlüssel macht das Telefon selbst, und er verlässt es nie. Das ist derselbe offene Standard, den Webseiten für Mitteilungen benutzen (Web Push, RFC 8291).

<details>
<summary><b>Welche Datei macht was?</b></summary>

| Ordner oder Datei | Aufgabe |
|---|---|
| `programm/start.pyw` | das Symbol öffnet diese Datei, sie startet den Bot |
| `programm/bot.py` | öffnet das Fenster und beendet alles, wenn es zugeht |
| `programm/server.py` | zeigt die Seiten und lässt nur das eigene Fenster herein |
| `programm/ablauf.py` | das Gespräch: Fragen, Antworten, Erlaubnisse |
| `programm/ki.py` | die Anweisung für die KI, die Frage an sie und die Prüfung ihrer Antwort |
| `programm/werkzeuge.py` | die Liste der drei Prüfungen und zwei Reparaturen |
| `programm/windows.py` | spricht mit Windows: Proxy, Programme, Druckdienst, Abschicken über HTTPS |
| `programm/tickets.py` | speichert und löscht Tickets |
| `programm/versand.py` | bringt Tickets aufs Telefon: verbinden, packen, abschicken, warten, QR-Code |
| `programm/krypto.py` | der verschlüsselte Umschlag |
| `programm/stichwoerter.py` | versteht Meldungen, wenn die KI fehlt |
| `programm/sprachen.py`, `uebersetzungen.py` | die vier Sprachen |
| `programm/einstellungen.py` | was die IT anpassen kann |
| `programm/einrichten.py`, `anfang.py` | die Einrichtung und das kleine Fenster am Anfang |
| `programm/static/`, `templates/` | die Seiten, die man sieht |
| `programm/vorfuehrung/` | das Pult für die Vorführung, vom Bot getrennt |
| `programm/tests/` | die Angriffe auf den Bot, die Aufgaben für die KI und die Prüfung der echten Windows-Funktionen |
| `bauen/` | holt die Bibliotheken und macht aus `programm` die Datei `Darf-ich.exe` |
| `.github/workflows/` | startet die Prüfung nach jeder Änderung |

</details>

## Sicherheit

100 automatische Angriffe versuchen, den Bot ohne Erlaubnis handeln zu lassen, Tickets unterwegs zu lesen oder ein fremdes Telefon unterzuschieben. Er wehrt alle 100 ab. Zur Gegenprobe wurde der Code 96-mal absichtlich kaputt gemacht, und jedes Mal hat mindestens ein Angriff das bemerkt.

Nach jeder Änderung am Code startet GitHub die Angriffe von selbst auf einem frischen Windows. [Hier steht das letzte Ergebnis](https://github.com/Serejiy/darf-ich/actions/workflows/pruefung.yml).

Was geprüft wurde, was dabei herauskam und was noch fehlt, steht in [SICHERHEIT.md](SICHERHEIT.md).

## Aus dem Quellcode starten

Nötig ist Python ab 3.10 für Windows (64 Bit).

```bat
git clone https://github.com/Serejiy/darf-ich.git
cd darf-ich
py bauen\bibliothek_holen.py
py programm\bot.py
```

Die letzte Zeile öffnet den Bot, Fehler stehen dann im selben Fenster. Die Angriffe startet `py programm\tests\test_sicherheit.py`, am Computer ändern sie nichts. Kommentare im Code und die Ausgabe der Prüfungen sind auf Russisch.

## Grenzen

Das ist ein Prototyp mit drei Störungen und einem verbundenen Telefon. Die IT-Ansicht hat noch keine eigene Anmeldung. Eine Firma würde die Tickets in ihr eigenes System schicken und die Telefon-App auf den eigenen Server legen. Vor einem echten Einsatz müssten Betriebsrat, Datenschutz und IT zustimmen.

Die Gespräche und Tickets auf den Bildern sind Beispiele.

## Idee und fremde Teile

Die Idee stammt von Serhii Ponomarenko.

- [Flask](https://flask.palletsprojects.com), [Waitress](https://github.com/Pylons/waitress), [psutil](https://github.com/giampaolo/psutil) und sechs weitere Bibliotheken von pypi.org. Versionen und Prüfsummen stehen in [`requirements.txt`](programm/requirements.txt)
- [qr](https://github.com/paulmillr/qr) von Paul Miller zeichnet die QR-Codes, MIT License
- [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next) ist die Schrift, SIL Open Font License 1.1
