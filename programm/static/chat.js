"use strict";
// Окно ничего не решает: оно рисует то, что прислал сервер, и говорит ему, какую кнопку нажали.

let gezeigt = 0;          // сколько строк разговора уже на экране
let gespraech = "";       // номер разговора: в другом окне могли начать новый
let letzteFrage = null;   // чтобы «постучать» только один раз на каждый вопрос
let nachfrage = 0;        // номер последнего нажатия
let entwurf = {};         // что человек уже вписал в поля под вопросом
let gezeigterCode = "";   // для какого тикета QR-код уже открылся сам
let codeFenster = null;

function zeichnen(stand) {
  if (stand.sprache !== document.documentElement.lang) return location.reload();   // попросили другой язык
  $("ki-stand").textContent = W[stand.ki] || "";
  verlaufZeigen(stand);

  $("keine-erlaubnisse").hidden = stand.erlaubnisse.length > 0;
  $("erlaubnisse").replaceChildren(...stand.erlaubnisse.map((e) => el("li", {},
    el("span", { textContent: e.was }),
    el("time", { textContent: mit(W.uhr, e) }),
    el("span", { className: "marke" + (e.ja ? " ja" : ""), textContent: e.ja ? W.ja : W.nein }))));

  if (stand.beschaeftigt) {
    warten(W.nochDabei);
    setTimeout(laden, 1000);
  } else if (stand.frage) {
    frageZeigen(stand.frage);
  } else {
    schreibenZeigen(stand.themen);
  }
  postZeigen(stand.post);
  nachUnten();
}

function nachUnten() {
  const blatt = document.querySelector(".blatt");
  blatt.scrollTop = blatt.scrollHeight;
}

function verlaufZeigen(stand) {
  const verlauf = $("verlauf");
  if (stand.gespraech !== gespraech) { verlauf.replaceChildren(); gezeigt = 0; gespraech = stand.gespraech; }
  for (const zeile of stand.verlauf.slice(gezeigt)) {
    verlauf.append(el("li", { className: zeile.wer },
      el("span", { className: "wer", textContent: W[zeile.wer] }),
      el("span", { className: "was", textContent: zeile.text })));
  }
  gezeigt = stand.verlauf.length;
}

// ------------------------------------------------------- Ticket unterwegs

// Полоска над полем: что с последним тикетом. Отправлен: полоска исчезает
function postZeigen(post) {
  const streifen = $("post");
  streifen.hidden = !post || post.wie === "ja";
  if (post && post.wie === "ja" && codeFenster) codeFenster.close();       // уже дошло само, код больше не нужен
  if (streifen.hidden) return;
  const text = { neu: W.postNeu, wartet: W.postWartet, hier: W.postHier }[post.wie];
  const knopf = el("button", { type: "button", className: "verweis", textContent: W.codeKnopf });
  const oeffnen = async () => {
    codeFenster = await codeZeigen(post.nummer);
    codeFenster.addEventListener("close", () => { codeFenster = null; });
  };
  knopf.addEventListener("click", () => oeffnen().catch(getrennt));
  streifen.replaceChildren(el("p", { textContent: mit(text, post) }), knopf);
  if (post.wie === "wartet" && gezeigterCode !== post.nummer) {            // интернета нет: код открывается сам, один раз
    gezeigterCode = post.nummer;
    oeffnen().catch(getrennt);
  }
  if (post.wie !== "hier") setTimeout(postBeobachten, post.wie === "neu" ? 700 : 4000, nachfrage);
}

// Тикет отправляется отдельно от разговора. Поэтому обновляем только разговор и полоску:
// то, что человек сейчас печатает, остаётся на месте
async function postBeobachten(nummer) {
  if (nummer !== nachfrage) return;                                         // с тех пор нажали что-то ещё, там и обновится
  const stand = await holen("/api/stand").catch(() => null);
  if (!stand || nummer !== nachfrage || stand.gespraech !== gespraech) return;
  const neues = stand.verlauf.length > gezeigt;
  verlaufZeigen(stand);
  postZeigen(stand.post);
  if (neues) nachUnten();
}

// ---------------------------------------------------------------- das Pult

function pultLeeren(art) {
  const pult = $("pult");
  pult.className = "pult " + art;
  pult.replaceChildren();
  return pult;
}

function warten(text) {
  pultLeeren("").append(el("p", { className: "warten", role: "status", textContent: text }));
}

// Писать можно всегда: жалобу, ответ на вопрос, просьбу. Что это было, решает сервер
function schreibfeld(mehr = () => ({}), frage = null) {
  const feld = textfeld("textarea", { id: "meldung", rows: frage ? 1 : 2, maxLength: 1000,
    placeholder: frage ? W.oderSchreib : W.schreib });
  const knopf = el("button", { type: "submit", className: "knopf", textContent: frage ? W.senden : W.abschicken });
  const formular = el("form", { className: frage ? "schreiben schmal" : "schreiben" },
    ...(frage ? [] : [el("label", { htmlFor: "meldung", textContent: W.wasIstLos })]), feld, knopf);
  if (frage) { feld.setAttribute("aria-label", W.oderSchreib); feld.setAttribute("aria-describedby", "frage"); }
  const abschicken = () => {
    const text = feld.value.trim();
    if (text) handeln("/api/melden", { ...mehr(), text, frage: frage ? frage.nummer : "" }, W.denke);
    else feld.focus();
  };
  formular.addEventListener("submit", (e) => { e.preventDefault(); abschicken(); });
  feld.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); abschicken(); }
  });
  return formular;
}

function schreibenZeigen(themen) {
  letzteFrage = null;
  const formular = schreibfeld();
  pultLeeren("").append(formular);
  if (themen.length) {
    $("pult").append(el("p", { className: "oder", textContent: W.oder }),
      kacheln(themen.map((t) => [t.punkt, t.text]), (punkt) => handeln("/api/melden", { punkt }, W.moment)));
  }
  formular.querySelector("textarea").focus();
}

// Große Knöpfe mit Bild: wer nicht schreiben möchte, drückt
function kacheln(themen, tun) {
  return el("div", { className: "kacheln" }, ...themen.map(([name, text]) => {
    const svg = "http://www.w3.org/2000/svg";
    const bild = document.createElementNS(svg, "svg");
    bild.setAttribute("aria-hidden", "true");
    bild.append(document.createElementNS(svg, "use"));
    bild.firstChild.setAttribute("href", "#bild-" + name);
    const k = el("button", { type: "button", className: "kachel" }, bild, el("span", { textContent: text }));
    k.addEventListener("click", () => tun(name));
    return k;
  }));
}

const FELDER = {
  meldung: [W.feldMeldung, "textarea"],
  kurz: [W.feldKurz, "input"],
  kontakt: [W.feldKontakt, "input"],
  adresse: [W.feldAdresse, "input"],
};

function frageZeigen(frage) {
  const pult = pultLeeren(frage.art);
  if (frage.nummer !== letzteFrage) entwurf = {};
  pult.append(el("h2", { id: "frage", textContent: frage.titel }));
  if (frage.punkte.length) {
    pult.append(el("ul", { className: "punkte" }, ...frage.punkte.map((p) => el("li", { textContent: p }))));
  }

  const eingaben = {}, felder = el("div", { className: "felder" });
  for (const [name, wert] of Object.entries(frage.felder)) {
    const [text, art] = FELDER[name];
    const feld = textfeld(art, { id: "feld-" + name, value: entwurf[name] ?? wert,
      maxLength: { meldung: 1000, kurz: 200 }[name] || 100 });
    if (art === "input") feld.type = "text"; else feld.rows = 2;
    if (name === "adresse") {
      feld.addEventListener("keydown", (e) => { if (e.key === "Enter") antworten("weiter"); });
    }
    eingaben[name] = feld;
    felder.append(el("div", { className: art === "textarea" ? "feld breit" : "feld" },
      el("label", { htmlFor: feld.id, textContent: text }), feld));
  }
  if (felder.children.length) pult.append(felder);

  const istThema = frage.wege.every((w) => document.getElementById("bild-" + w.wahl));
  const ausgefuellt = () => {
    entwurf = Object.fromEntries(Object.entries(eingaben).map(([name, feld]) => [name, feld.value]));
    return entwurf;
  };
  const antworten = (wahl) => handeln("/api/antworten", { ...ausgefuellt(), frage: frage.nummer, wahl },
    wahl === "ja" && frage.art === "erlaubnis" ? W.dabei : W.moment);
  // Главные ответы кнопками, остальное ссылками под ними
  const klein = ["andere", "thema", "zurueck"];
  const knoepfe = (wege, klasse) => el("div", { className: "wege" }, ...wege.map(({ wahl, text }) => {
    const k = el("button", { type: "button", className: klasse, textContent: text });
    k.addEventListener("click", () => antworten(wahl));
    return k;
  }));
  pult.append(istThema ? kacheln(frage.wege.map((w) => [w.wahl, w.text]), antworten)
    : knoepfe(frage.wege.filter((w) => !klein.includes(w.wahl)), "knopf"));
  const neben = frage.wege.filter((w) => klein.includes(w.wahl));
  if (neben.length) pult.append(knoepfe(neben, "verweis"));
  const formular = schreibfeld(ausgefuellt, frage);
  pult.append(formular);

  if (frage.nummer !== letzteFrage) {
    letzteFrage = frage.nummer;
    if (frage.art === "erlaubnis" || frage.art === "ticket") klopfen(pult);
    bedenkzeit(pult);
  }
  // Фокус в пустом поле, а не на «Ja»: случайный Enter ничего не разрешит
  (eingaben.adresse || formular.querySelector("textarea")).focus();
}

function klopfen(pult) {
  pult.classList.add("klopft");
  pult.addEventListener("animationend", () => pult.classList.remove("klopft"), { once: true });
}

// --------------------------------------------------------------- Gespräch

// Ответы могут прийти не по порядку, например если нажать «Neu beginnen» посреди проверки.
// Поэтому рисуем только ответ на самое последнее нажатие.
async function handeln(pfad, daten, text) {
  const nummer = ++nachfrage;
  warten(text);
  try {
    const stand = await senden(pfad, daten);
    if (nummer === nachfrage) zeichnen(stand);
  } catch {
    if (nummer === nachfrage) getrennt();
  }
}

async function laden() {
  const nummer = nachfrage;
  try {
    const stand = await holen("/api/stand");
    if (nummer === nachfrage) zeichnen(stand);
  } catch {
    if (nummer === nachfrage) getrennt();
  }
}

function getrennt() {
  pultLeeren("").append(
    el("h2", { textContent: W.getrennt }),
    el("p", { textContent: W.neuOeffnen }));
}

// KI laden dauert ein paar Sekunden: solange nur die Zeile oben auffrischen
async function kiBeobachten() {
  try {
    const { ki } = await holen("/api/stand");
    $("ki-stand").textContent = W[ki] || "";
    if (ki === "laedt") setTimeout(kiBeobachten, 1500);
  } catch { /* das Fenster meldet sich beim nächsten Klick */ }
}

// ---------------------------------------------------------------- Dialoge

$("knopf-regeln").addEventListener("click", () => $("regeln").showModal());
$("knopf-neu").addEventListener("click", () => handeln("/api/neu", {}, W.moment));
// Новый язык: сервер запомнит его и пришлёт страницу и весь разговор заново
$("sprache").addEventListener("change", (e) => senden("/api/sprache", { sprache: e.target.value }).finally(() => location.reload()));
$("knopf-daten").addEventListener("click", async () => {
  await datenLaden(() => holen("/api/tickets"));
  $("daten").showModal();
});

async function datenLaden(anfrage) {
  try {
    datenZeigen(await anfrage().catch(() => holen("/api/tickets")));   // уже удалён в IT-Ansicht: просто перечитать
  } catch {
    $("daten-text").textContent = W.fehler;
    $("daten-liste").replaceChildren();
  }
}

function datenZeigen(tickets) {
  $("daten-text").textContent = tickets.length ? W.wortFuerWort : W.nichts;
  $("daten-liste").replaceChildren(...tickets.map((t) => {
    const knopf = el("button", { type: "button", className: "knopf", textContent: W.loeschen });
    knopf.addEventListener("click", () => datenLaden(() => senden("/api/tickets/" + t.nummer + "/loeschen")));
    const code = el("button", { type: "button", className: "knopf", textContent: W.codeKnopf });
    code.addEventListener("click", () => codeZeigen(t.nummer).catch(getrennt));
    return el("article", { className: "zettel" },
      el("div", { className: "zettel-kopf" }, el("h3", { textContent: mit(W.ticket, t) }),
        el("span", { className: "klein", textContent: t.erledigt ? mit(W.erledigt, { zeit: wann(t.erstellt) }) : wann(t.erstellt) })),
      ticketTeile(t), ...(t.versand === "ja" ? [el("p", { className: "klein", textContent: W.aufTelefon })] : []),
      el("div", { className: "wege" }, knopf, code));
  }));
  bedenkzeit($("daten-liste"));
}

laden();
kiBeobachten();
