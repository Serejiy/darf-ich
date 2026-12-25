"use strict";
// Страница специалиста: готовые тикеты, самый новый сверху.

let vorher = "";

function zeichnen(tickets) {
  const neu = JSON.stringify(tickets);
  if (neu === vorher) return;
  vorher = neu;
  const offen = tickets.filter((t) => !t.erledigt).length;
  $("anzahl").textContent = offen === 0 ? "Keine offenen Tickets" : offen === 1 ? "1 offenes Ticket" : offen + " offene Tickets";
  $("tickets").replaceChildren(...(tickets.length ? tickets.map(karte)
    : [el("p", { className: "leer", textContent: "Gerade braucht niemand Hilfe." })]));
  bedenkzeit($("tickets"));
}

function karte(ticket) {
  const knopf = (text, tun) => {
    const k = el("button", { type: "button", className: "knopf", textContent: text });
    k.addEventListener("click", () => tun(k));
    return k;
  };
  const aktion = (was) => async () => {
    try { zeichnen(await senden("/api/tickets/" + ticket.nummer + "/" + was)); } catch { vorher = ""; laden(); }
  };
  return el("article", { className: "zettel" + (ticket.erledigt ? " erledigt" : "") },
    el("div", { className: "zettel-kopf" },
      el("h2", { textContent: ticket.bereich }),
      el("span", { textContent: "Ticket " + ticket.nummer }),
      el("span", { className: "klein", textContent: wann(ticket.erstellt) + (ticket.erledigt ? ", erledigt" : "")
        + ({ ja: ", ans Telefon geschickt", neu: ", noch nicht verschickt", wartet: ", noch nicht verschickt" }[ticket.versand] || "") })),
    ticketTeile(ticket),
    el("div", { className: "wege" },
      ...(ticket.erledigt ? [] : [knopf("Erledigt", aktion("erledigen"))]),
      knopf("Text kopieren", async (k) => { await navigator.clipboard.writeText(alsText(ticket)); k.textContent = "Kopiert"; }),
      knopf("QR-Code", () => codeZeigen(ticket.nummer).catch(laden)),
      knopf("Löschen", aktion("loeschen"))));
}

// Обычный текст: его можно вставить в любую систему тикетов или в письмо.
// Слова человека помечены знаком >, иначе в жалобу можно вписать поддельный «Vorschlag: …»
function alsText(t) {
  return [
    "Ticket " + t.nummer + ": " + t.bereich,
    "Gemeldet: " + wann(t.erstellt),
    ...(t.kurz ? ["Kurzfassung der KI: " + t.kurz] : []),
    "", "Meldung:", ...t.meldung.split("\n").map((z) => "> " + z),
    "", "Geprüft:", ...(t.geprueft.length ? t.geprueft.map((z) => "- " + z) : ["- nichts"]),
    "", "Grund: " + t.grund,
    ...(t.vorschlag ? ["Vorschlag: " + t.vorschlag] : []),
    ...(t.kontakt ? ["Kontakt: " + t.kontakt] : []),
  ].join("\n");
}

async function laden() {
  try { zeichnen(await holen("/api/tickets")); } catch { $("anzahl").textContent = "Keine Verbindung. Bitte neu öffnen."; }
}

if ($("knopf-vorfuehrung")) $("knopf-vorfuehrung").addEventListener("click", () => senden("/api/vorfuehrung").catch(laden));

// --------------------------------------------------------- Telefon verbinden

const ERGEBNIS = {
  ja: "Das hat geklappt. Auf dem Telefon steht jetzt eine Mitteilung.",
  offline: "Ich komme gerade nicht durch. Prüf das Internet und versuch es noch einmal.",
  falsch: "Das Telefon nimmt das nicht an. Tippe in der App auf „Neu verbinden“ und füge den neuen Code ein.",
};

function telefonZeigen({ app, seit, ergebnis, antwort }) {
  $("telefon-da").hidden = !seit;
  $("telefon-neu").hidden = Boolean(seit);
  $("telefon-seit").textContent = seit ? wann(seit) : "";
  $("telefon-app").textContent = app.replace("https://", "");
  if (!$("telefon-qr").firstChild) $("telefon-qr").append(qrBild(app, 170));
  const genauer = ergebnis === "ja" || !antwort ? "" : antwort > 0 ? " (Antwort " + antwort + ")" : " (Windows-Fehler " + -antwort + ")";
  $("telefon-meldung").textContent = (ERGEBNIS[ergebnis] || "") + genauer;
  $("knopf-telefon").textContent = $("titel-telefon").textContent = seit ? "Telefon verbunden" : "Telefon verbinden";
}

$("telefon-feld").append(textfeld("textarea", { id: "telefon-code", rows: 3, maxLength: 5000 }));

// Пока ждём ответа, кнопки в этом окне не нажимаются
async function telefon(anfrage) {
  const knoepfe = $("telefon").querySelectorAll("button");
  knoepfe.forEach((k) => { k.disabled = true; });
  try {
    telefonZeigen(await anfrage());
  } catch {
    $("telefon-meldung").textContent = "Keine Verbindung. Bitte neu öffnen.";
  }
  knoepfe.forEach((k) => { k.disabled = false; });
}

$("knopf-telefon").addEventListener("click", () => { $("telefon-meldung").textContent = ""; $("telefon").showModal(); });
$("telefon-probe").addEventListener("click", () => telefon(() => senden("/api/telefon/probe")));
$("telefon-trennen").addEventListener("click", () => telefon(() => senden("/api/telefon/trennen")));
$("telefon-verbinden").addEventListener("click", () => {
  const code = $("telefon-code").value;
  $("telefon-meldung").textContent = "Einen Moment …";
  $("telefon-code").value = "";
  telefon(() => senden("/api/telefon/verbinden", { code }));
});
telefon(() => holen("/api/telefon"));

laden();
setInterval(laden, 3000);
