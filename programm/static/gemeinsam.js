"use strict";
// Общее для обеих страниц. Чужой текст попадает на страницу только через
// textContent: браузер покажет его как текст и никогда не выполнит как код.

const $ = (id) => document.getElementById(id);

// Слова на языке человека прислал сервер вместе со страницей
const W = JSON.parse(document.body.dataset.worte);
const mit = (text, werte) => text.replace(/\{(\w+)\}/g, (_, name) => werte[name]);

function el(name, eigenschaften = {}, ...kinder) {
  const element = document.createElement(name);
  Object.assign(element, eigenschaften);
  element.append(...kinder);
  return element;
}

// Поле для текста. Браузер умеет отправлять набранное в облако, чтобы проверить ошибки
// или подсказать слова, и запоминать его на диске. Здесь всё это выключено.
function textfeld(name, eigenschaften) {
  const feld = el(name, { ...eigenschaften, spellcheck: false, autocomplete: "off" });
  feld.setAttribute("writingsuggestions", "false");
  feld.setAttribute("autocorrect", "off");
  return feld;
}

// Пропуск: ключ из адреса (всё после #) один раз меняется на него при открытии окна.
// Он живёт в памяти этой вкладки, другие сайты и программы его не видят.
const anfrage = (daten) => ({
  method: "POST",
  headers: { "Content-Type": "application/json", "X-Darf-Ich": sessionStorage.getItem("pass") || "" },
  body: JSON.stringify(daten),
});

const angemeldet = (async () => {
  const schluessel = location.hash.slice(1);
  if (!schluessel) return;
  history.replaceState(null, "", location.pathname);
  const antwort = await fetch("/api/anmelden", anfrage({ schluessel }));
  if (antwort.ok) sessionStorage.setItem("pass", (await antwort.json()).pass);
})();

async function holen(pfad) {
  await angemeldet;
  return pruefen(await fetch(pfad, { headers: anfrage({}).headers }));
}

async function senden(pfad, daten = {}) {
  await angemeldet;
  return pruefen(await fetch(pfad, anfrage(daten)));
}

function pruefen(antwort) {
  // 409: эта кнопка уже не действует, сервер прислал свежее состояние
  if (antwort.ok || antwort.status === 409) return antwort.json();
  throw new Error("Status " + antwort.status);
}

// Двойной щелчок не должен случайно нажать и следующую кнопку, которая появилась на том же месте
function bedenkzeit(bereich) {
  const knoepfe = bereich.querySelectorAll("button");
  knoepfe.forEach((k) => { k.disabled = true; });
  setTimeout(() => knoepfe.forEach((k) => { k.disabled = false; }), 800);
}

function ticketTeile(ticket) {
  const liste = el("dl");
  const zeile = (name, wert, klasse = "") => {
    if (wert) liste.append(el("dt", { textContent: name }), el("dd", { textContent: wert, className: klasse }));
  };
  zeile(W.kurz, ticket.kurz);
  zeile(W.meldung, ticket.meldung, "zitat");
  zeile(W.geprueft, ticket.geprueft.join("\n"));
  zeile(W.grund, ticket.grund);
  if (ticket.vorschlag) {
    liste.append(el("dt", { textContent: W.vorschlag }), el("dd", {}, el("code", { textContent: ticket.vorschlag })));
  }
  zeile(W.kontakt, ticket.kontakt);
  return liste;
}

function wann(iso) {
  return new Date(iso).toLocaleString(document.documentElement.lang, { dateStyle: "medium", timeStyle: "short" });
}

// Окно сообщает серверу, что оно открыто. Закрыли последнее: программа заканчивается.
// keepalive: браузер отправит это сообщение, даже если окно уже исчезает.
const fensterNummer = String(Math.random()).slice(2);
const melden = (zustand) => fetch("/api/fenster/" + zustand,
  { ...anfrage({ fenster: fensterNummer }), keepalive: true }).catch(() => {});
angemeldet.then(() => melden("offen"));
addEventListener("pagehide", () => melden("zu"));
addEventListener("pageshow", (e) => { if (e.persisted) melden("offen"); });
document.addEventListener("freeze", () => melden("schlaeft"));
document.addEventListener("resume", () => melden("offen"));
setInterval(() => melden("offen"), 20000);

// ------------------------------------------------------------------ QR-Code

// Рисуем QR-код сами, клетка за клеткой. seite: сколько места на экране можно занять
function qrBild(text, seite) {
  const zeilen = QRZeigen.encodeQR(text, "raw", { ecc: "low", border: 4 });
  const klein = devicePixelRatio || 1, k = Math.max(1, Math.floor(seite * klein / zeilen.length));
  const bild = el("canvas", { className: "qr", width: zeilen.length * k, height: zeilen.length * k });
  bild.style.width = bild.width / klein + "px";          // клетка ровно из целых точек экрана: так телефон читает лучше
  const stift = bild.getContext("2d");
  stift.fillStyle = "#fff";
  stift.fillRect(0, 0, bild.width, bild.height);
  stift.fillStyle = "#000";
  zeilen.forEach((zeile, y) => zeile.forEach((dunkel, x) => { if (dunkel) stift.fillRect(x * k, y * k, k, k); }));
  bild.setAttribute("role", "img");
  bild.setAttribute("aria-label", "QR-Code");
  return bild;
}

// Тикет для камеры телефона. Код стоит только на экране, в файл он не попадает
async function codeZeigen(nummer) {
  const { text } = await holen("/api/code/" + nummer);
  const fenster = el("dialog", { className: "code" });
  const zu = el("button", { type: "button", className: "knopf", textContent: W.schliessen });
  zu.addEventListener("click", () => fenster.close());
  fenster.addEventListener("close", () => fenster.remove());
  fenster.append(
    el("div", {}, el("h2", { textContent: mit(W.codeTitel, { nummer }), tabIndex: -1, autofocus: true }),
      el("p", { textContent: W.codeApp }), el("p", { textContent: W.codeKamera }), el("p", { className: "klein", textContent: W.codeWarnung }), zu),
    qrBild(text, Math.min(innerHeight - 90, innerWidth * 0.55, 620)));
  document.body.append(fenster);
  fenster.showModal();
  return fenster;
}
