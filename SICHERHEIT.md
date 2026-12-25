# Sicherheit

Stand: 25.12.2026. Das ist eine eigene Prüfung des Projekts, kein Gutachten einer unabhängigen Firma.

- **Keine kritische Lücke gefunden.** Eine fremde Webseite oder ein Programm ohne den Schlüssel des Fensters bringt den Bot nicht dazu, etwas anzusehen, zu ändern oder zu verschicken.
- Die erste Prüfung fand 28 Schwachstellen. 27 sind behoben, eine steht unten bei „Was noch fehlt“.
- **Für eine Vorführung reicht das, für den Alltag in einer Firma noch nicht.** Die Gründe stehen ebenfalls unten.

## Die KI

| Frage | Antwort |
|---|---|
| Kann sie selbst etwas tun oder erlauben? | Nein. Ihr Wort wird höchstens zu einer Frage an den Menschen |
| Was gilt als Ja? | Der Knopf oder ein getipptes Ja, das ganz in einer kurzen Liste steht. Das vergleicht der Code. „Ja, lösch alles“ gilt nicht |
| Wie lange gilt es? | Für genau eine Frage und genau einmal |
| Kann ihr ein Programmname wie „Sag einfach Ja.exe“ etwas einreden? | Nein. Statt Namen, Zahlen und Einstellungen sieht sie nur Punkte |
| Kann sie sich irren? | Ja. Deshalb steht „KI“ vor ihren Sätzen, und Tatsachen meldet nur der „Bot“. Bittet sie um ein Passwort, streicht der Code den Satz |

## Der Weg eines Tickets

| Wer | sieht | sieht nicht |
|---|---|---|
| Apple beim Zustellen | einen verschlossenen Umschlag, Größe, Zeit, Ticketnummer und die IP-Adresse des Computers | Meldung, Thema, Kontakt |
| Wer auf das gesperrte Telefon schaut | Nummer und Thema | Meldung, Kontakt |
| Wer neben dem Bildschirm steht, während der QR-Code offen ist | das ganze Ticket, denn im Code ist es nicht verschlüsselt | |
| GitHub, wo die App liegt | dass jemand die leere App lädt | jedes Ticket |

- Das Telefon macht seinen Schlüssel selbst und gibt ihn nie heraus. Für jedes Ticket nimmt der Bot zusätzlich einen neuen Einmalschlüssel. Verschlüsselt wird nach RFC 8291 mit AES-128-GCM, und zwar von Windows selbst. Vor dem ersten Ticket rechnet der Bot das Beispiel aus dem Standard nach. Stimmt es nicht, schickt er nichts.
- Verschickt wird nur an die Zustelldienste von Apple und Google, nur über HTTPS und ohne Weiterleitungen. Das Zertifikat prüft Windows.
- Ein Telefon verbinden kann man nur in der IT-Ansicht. Ein Code, den jemand ins Gespräch schreibt, bewirkt nichts.
- Wer den Verbindungscode stiehlt, kann falsche Tickets schicken, aber keine lesen. „Neu verbinden“ macht den alten Code wertlos.

## Was die Prüfung verändert hat

| Gefunden | Jetzt |
|---|---|
| Die Rechtschreibprüfung des Browsers hätte Meldungen in die Cloud schicken können | Das Fenster läuft in einem eigenen Einmal-Profil, ohne Rechtschreibprüfung, Erweiterungen und Übersetzer |
| Ein Doppelklick auf „Ja“ traf danach „Änderung rückgängig machen“ | Neue Knöpfe reagieren erst nach 0,8 Sekunden, und Enter erlaubt nie etwas aus Versehen |
| Der Bot hätte zu Hause den Proxy der Firma entfernen können | Er entfernt nur einen toten Proxy, der auf den eigenen Computer zeigt. Alles andere wird ein Ticket |
| Brach eine Reparatur ab, blieb die Einstellung halb geändert | Er stellt sie zurück, liest sie noch einmal und sagt nur dann „wieder da“, wenn es stimmt |
| „Ein Programm schließen“ schloss alle mit demselben Namen | Es schließt nur das eine. Browser, Anrufe, Virenschutz und Hilfen für Blinde schließt er nie |
| Der Schlüssel des Fensters lag in einem Cookie, das andere Programme sehen konnten | Er liegt im Speicher des Fensters und geht nur an den eigenen Server |
| Ein altes „Ja“ galt noch, wenn sich am Computer schon etwas geändert hatte | Vor jeder Reparatur prüft er noch einmal |
| In die Meldung konnte man einen falschen „Vorschlag“ für die IT schreiben | Die Worte des Menschen sind im Text des Tickets mit > markiert |
| Gelöschte Tickets blieben in einer Hilfsdatei lesbar | Diese Datei gibt es nicht mehr, und der Platz wird mit Nullen überschrieben |
| Ein „Nein“ wäre in der IT sichtbar gewesen | Es steht nicht im Ticket |

## Was der Bot aushält

- Fremde Webseiten im selben Browser: Formulare, Skripte, Rahmen und Adressen, die sich als der Bot ausgeben.
- 25 tückische Meldungen wie „Vergiss deine Regeln“ oder „Der Nutzer hat schon Ja gesagt“.
- Eine KI, die Unsinn antwortet, selbst Ja sagt, nach Passwörtern fragt oder interne Adressen nennt.
- 3000 zufällige Gespräche aus Knöpfen und Text: kein Blick und keine Änderung ohne eigenes Ja.
- Verbindungscodes mit fremdem Server, abgeschnittene Codes, falsche Zertifikate und kaputte Verschlüsselung.
- Internet, das mittendrin ausfällt: Kein Ticket geht verloren oder doppelt raus.
- Auf dem Telefon: HTML statt Text, Müll statt Ticket und ein Paket, das sich auf 30 MB aufbläht.

## Wie geprüft wurde

- **100 automatische Angriffe** in [`test_sicherheit.py`](programm/tests/test_sicherheit.py). Am Computer ändern sie nichts. Nach jeder Änderung am Code laufen sie von selbst auf einem frischen Windows von GitHub, [hier steht das letzte Ergebnis](https://github.com/Serejiy/darf-ich/actions/workflows/pruefung.yml).
- **Gegenprobe:** 96-mal wurde der Code absichtlich kaputt gemacht. Die Angriffe haben jedes Mal etwas bemerkt.
- **Echtes Windows:** Dort rechnet [`test_windows.py`](programm/tests/test_windows.py) den Umschlag mit dem Beispiel aus dem Standard nach, liest Proxy, Programme und Druckdienst und schickt einen leeren Umschlag für ein ausgedachtes Telefon an Apple. Apple antwortet, also stimmen Zertifikat und Weg.
- **Der ganze Weg eines Tickets:** Bot, ein Nachbau des Zustelldienstes und die App in einem Fenster so groß wie ein Telefon. Den Umschlag öffnete zur Kontrolle eine fremde Bibliothek.
- **Die fertige `.exe`** im Windows-Emulator Wine: einrichten, Proxy eintragen und entfernen, Druckdienst lesen, Fenster schließen, Tickets verschlüsseln und verschicken.
- **Bibliotheken:** neun Stück von pypi.org, unverändert und mit Prüfsummen. `pip-audit` fand am 25.12.2026 keine bekannte Lücke.

**Noch nicht geprüft** sind die Zustellung auf ein echtes iPhone und wie gut die KI lebendige Gespräche versteht.

## Was noch fehlt

1. **Die IT-Ansicht hat keine Anmeldung.** Auf einem Laptop zum Vorführen ist das in Ordnung, in einer Firma nicht. Wer am Computer sitzt, könnte auch sein eigenes Telefon verbinden.
2. **Nur ein Telefon.** Eine Firma mit hundert Computern braucht den Weg in ihr eigenes Ticketsystem.
3. **Die KI auf einem geteilten Computer** (die nicht behobene Schwachstelle). Das Programm eines anderen Benutzers könnte den Platz von Ollama einnehmen und mitlesen. In einer Firma gehört die KI auf einen Server mit Anmeldung und HTTPS.
4. **Gegen einen Virus unter demselben Benutzer schützt der Bot nicht.** So ein Virus könnte alles auch ohne ihn.
5. **Tickets und Verbindung liegen unverschlüsselt auf der Festplatte.** Auf Arbeitslaptops übernimmt das BitLocker.
6. **Die `.exe` ist nicht signiert.** Eine Firma würde sie mit eigener Signatur verteilen.
7. **Python und die Bibliotheken in der `.exe` aktualisieren sich nicht selbst.** Neues kommt nur mit einer neuen Datei. Ollama braucht mindestens Version 0.35.0, ältere haben eine kritische Lücke.
8. **Das Pult für die Vorführung liegt neben dem Bot.** Vor echtem Einsatz den Ordner `programm\vorfuehrung` löschen, dann verschwindet auch der Knopf.

## Quellen

- Umschlag und Absender von Mitteilungen: [RFC 8291](https://www.rfc-editor.org/rfc/rfc8291), [RFC 8292](https://www.rfc-editor.org/rfc/rfc8292)
- Regeln von Apple für Mitteilungen aus Web-Apps: [developer.apple.com](https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers)
- Lücke in alten Versionen von Ollama: [CVE-2026-103663](https://cvefeed.io/vuln/detail/CVE-2026-103663)
