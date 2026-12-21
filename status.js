// Statusseite Feneberg IT: liest die Prüfergebnisse von Upptime (history/) und die Meldungen (Issues).
'use strict';

const REPO = 'sirfene/fene-status';
// Lokal (Prüfung) liegen Beispieldaten neben der Seite.
const LOKAL = location.hostname === 'localhost';
const ROH = LOKAL ? '' : `https://raw.githubusercontent.com/${REPO}/main/`;
const API = LOKAL ? 'probe/issues.json' : `https://api.github.com/repos/${REPO}/issues?state=all&per_page=100`;
const TAGE = 90;
const SICHTBAR = 5; // vergangene Meldungen, die ohne Aufklappen zu sehen sind
const TAG_MS = 86400000;

// Anzeige je App; slug wie Upptime ihn aus dem Namen bildet. Geprüft wird je App eine Instanz (Secret).
const DIENSTE = [
  { slug: 'pultnachbar', name: 'Pultnachbar', web: 'https://pultnachbar.de' },
  { slug: 'gschafft', name: 'Gschafft', web: 'https://gschafft-app.de' },
];

const PFADE = {
  ok: 'M12 20.5l5.5 5.5L28 15',
  stoerung: 'M14 14l12 12M26 14L14 26',
  langsam: 'M20 11v11M20 27.5v.5',
  wartung: 'M20 11v9l6 4',
  unbekannt: 'M16 16a4 4 0 1 1 5 4v3M21 28v.5',
};

const $ = (s) => document.querySelector(s);
const zeitFmt = new Intl.DateTimeFormat('de-DE', { timeZone: 'Europe/Berlin', weekday: 'short', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
const uhrFmt = new Intl.DateTimeFormat('de-DE', { timeZone: 'Europe/Berlin', hour: '2-digit', minute: '2-digit' });
const kurzFmt = new Intl.DateTimeFormat('de-DE', { timeZone: 'Europe/Berlin', day: 'numeric', month: 'numeric', year: 'numeric' });
const tagFmt = new Intl.DateTimeFormat('de-DE', { timeZone: 'Europe/Berlin', day: '2-digit', month: '2-digit', year: 'numeric' });

function el(tag, klasse, text) {
  const e = document.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined) e.textContent = text;
  return e;
}

async function holen(url, json) {
  const r = await fetch(url, { cache: 'no-cache' });
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return json ? r.json() : r.text();
}

// history/<slug>.yml: flache „schlüssel: wert“-Zeilen
function yamlFlach(text) {
  const o = {};
  for (const z of text.split('\n')) {
    const m = z.match(/^(\w+):\s*(.*)$/);
    if (m) o[m[1]] = m[2].replace(/^['"]|['"]$/g, '');
  }
  return o;
}

// Wartung: Kommentarblock im Issue-Text (start, end, expectedDown; regelmäßige Fenster dazu „wiederkehrend“)
function wartungsDaten(body) {
  const m = (body || '').match(/<!--([\s\S]*?)-->/);
  if (!m) return null;
  const d = yamlFlach(m[1]);
  const start = Date.parse(d.start), ende = Date.parse(d.end);
  if (Number.isNaN(start) || Number.isNaN(ende)) return null;
  const betrifft = (d.expectedDown || '').split(',').map((s) => s.trim().toLowerCase()).filter(Boolean);
  return { start, ende, betrifft, regel: d.wiederkehrend || '' };
}

function zeitraum(a, b) {
  if (!b) return `seit ${zeitFmt.format(a)} Uhr`;
  const gleicherTag = tagFmt.format(a) === tagFmt.format(b);
  return `${zeitFmt.format(a)} – ${gleicherTag ? uhrFmt.format(b) : zeitFmt.format(b)} Uhr`;
}

function prozent(x) {
  if (x === null) return '–';
  if (x >= 100) return '100 %';
  return `${(Math.floor(x * 100) / 100).toFixed(2).replace('.', ',')} %`;
}

function tagSchluessel(ms) { return new Date(ms).toISOString().slice(0, 10); }

// Verfügbarkeit aus den Ausfallminuten je Tag, ab Beginn der Prüfung
function verfuegbarkeit(minuten, beginn, tage, jetzt) {
  if (!beginn) return null;
  const von = Math.max(beginn, jetzt - tage * TAG_MS);
  const gesamt = (jetzt - von) / 60000;
  if (gesamt <= 0) return null;
  let aus = 0;
  for (let t = von; t <= jetzt + TAG_MS; t += TAG_MS) aus += minuten[tagSchluessel(t)] || 0;
  return Math.max(0, 100 * (1 - Math.min(aus, gesamt) / gesamt));
}

function issueDienst(issue) {
  const namen = issueNamen(issue);
  return DIENSTE.find((d) => namen.includes(d.slug) || (issue.title || '').toLowerCase().includes(d.slug));
}

function issueNamen(issue) { return (issue.labels || []).map((l) => (typeof l === 'string' ? l : l.name)); }

function meldungen(issues, jetzt) {
  const wartungen = [], stoerungen = [], regel = [];
  for (const i of issues) {
    if (i.pull_request) continue;
    const labels = issueNamen(i);
    if (labels.includes('maintenance')) {
      const w = wartungsDaten(i.body);
      // Regelmäßige Fenster: ein Issue je Fenster mit dem nächsten Termin, nicht in Balken und Meldungen
      if (w && w.regel) { if (i.state === 'open') regel.push({ ...w, titel: i.title, offen: true }); }
      else if (w) wartungen.push({ ...w, titel: i.title, offen: i.state === 'open' });
    } else if (labels.includes('status')) {
      const d = issueDienst(i);
      if (!d) continue;
      const langsam = /degraded|slow|langsam/i.test(i.title || '');
      stoerungen.push({ dienst: d, langsam, start: Date.parse(i.created_at), ende: i.closed_at ? Date.parse(i.closed_at) : null });
    }
  }
  const grenze = jetzt - TAGE * TAG_MS;
  return {
    kommend: [...wartungen.filter((w) => w.offen && w.ende > jetzt), ...regel.filter((w) => w.start <= jetzt && w.ende > jetzt)]
      .sort((a, b) => a.start - b.start),
    regel: regel.sort((a, b) => a.start - b.start),
    wartungen: wartungen.filter((w) => w.ende > grenze),
    stoerungen: stoerungen.filter((s) => (s.ende || jetzt) > grenze),
  };
}

function zeigeWartungen(kommend, jetzt) {
  const ziel = $('#wartung-liste');
  ziel.replaceChildren();
  for (const w of kommend) {
    const k = el('article', 'wartung');
    const kopf = el('div', 'zeile');
    kopf.append(el('h3', '', w.start <= jetzt ? 'Wartung läuft' : 'Geplante Wartung'),
      el('span', 'marke-klein m-wartung', w.start <= jetzt ? 'läuft' : 'angekündigt'));
    const namen = w.betrifft.map((s) => (DIENSTE.find((d) => d.slug === s) || { name: s }).name);
    k.append(kopf, el('p', 'titel', w.titel),
      el('p', '', `${zeitraum(w.start, w.ende)}${namen.length ? ` · betrifft: ${namen.join(', ')}` : ''}`),
      el('p', 'klein', 'Während der Wartung kann die Anwendung kurz nicht erreichbar sein. Das gilt nicht als Störung.'));
    ziel.append(k);
  }
  $('#wartung').hidden = kommend.length === 0;
}

function zeigeRegel(regel) {
  const ziel = $('#fenster-liste');
  ziel.replaceChildren();
  for (const w of regel) {
    const namen = w.betrifft.map((s) => (DIENSTE.find((d) => d.slug === s) || { name: s }).name);
    const z = el('div', 'eintrag');
    const links = el('div');
    links.append(el('p', 'titel', w.titel), el('p', 'zeit', `${w.regel}${namen.length ? ` · betrifft: ${namen.join(', ')}` : ''}`));
    z.append(links, el('span', 'marke-klein m-wartung', 'regelmäßig'));
    ziel.append(z);
  }
  $('#fenster').hidden = regel.length === 0;
}

function zeigeMeldungen(m) {
  const liste = [
    ...m.wartungen.filter((w) => !w.offen || w.ende <= Date.now()).map((w) => ({ t: `Wartung: ${w.titel}`, start: w.start, ende: w.ende, k: 'Wartung', c: 'm-wartung' })),
    ...m.stoerungen.map((s) => ({
      t: s.langsam ? `${s.dienst.name} antwortete langsam` : `${s.dienst.name} nicht erreichbar`,
      start: s.start, ende: s.ende, k: s.langsam ? 'langsam' : 'Ausfall', c: s.langsam ? 'm-langsam' : 'm-aus',
    })),
  ].sort((a, b) => b.start - a.start).slice(0, 30);
  if (!liste.length) return;
  const ziel = $('#meldungen-liste');
  ziel.replaceChildren();
  // Die neuesten SICHTBAR offen, ältere eingeklappt
  let mehr = null;
  liste.forEach((e, n) => {
    const z = el('div', 'eintrag');
    const links = el('div');
    links.append(el('p', 'titel', e.t), el('p', 'zeit', zeitraum(e.start, e.ende)));
    z.append(links, el('span', `marke-klein ${e.c}`, e.k));
    if (n === SICHTBAR) {
      mehr = el('details', 'mehr');
      mehr.append(el('summary', '', `Ältere Meldungen (${liste.length - SICHTBAR})`));
      ziel.append(mehr);
    }
    (mehr || ziel).append(z);
  });
}

function zeigeDienst(d, live, zusammen, m, jetzt) {
  const k = $('#t-dienst').content.firstElementChild.cloneNode(true);
  k.querySelector('h3').textContent = d.name;
  const a = k.querySelector('.web');
  a.href = d.web;
  a.textContent = new URL(d.web).host;

  const wartetJetzt = m.kommend.some((w) => w.start <= jetzt && w.betrifft.includes(d.slug));
  let zustand = 'unbekannt', text = 'unbekannt';
  if (live) {
    if (wartetJetzt && live.status !== 'up') { zustand = 'wartung'; text = 'Wartung'; }
    else if (live.status === 'up') { zustand = 'ok'; text = 'In Betrieb'; }
    else if (live.status === 'degraded') { zustand = 'langsam'; text = 'Langsam'; }
    else if (live.status === 'down') { zustand = 'aus'; text = 'Ausfall'; }
  }
  const z = k.querySelector('.zustand');
  z.classList.add(zustand);
  z.querySelector('span').textContent = text;

  // 90 Balken, ältester links
  const beginn = live && Date.parse(live.startTime) || null;
  const minuten = (zusammen && zusammen.dailyMinutesDown) || {};
  const heute = Date.parse(tagSchluessel(jetzt));
  const balken = k.querySelector('.balken');
  const zaehler = { ok: 0, langsam: 0, aus: 0, wartung: 0, leer: 0 };
  for (let i = TAGE - 1; i >= 0; i--) {
    const tag = heute - i * TAG_MS, tagEnde = tag + TAG_MS;
    const ueberlappt = (s, e) => s < tagEnde && (e || jetzt) > tag;
    let art = 'ok';
    if (!beginn || tagEnde <= beginn) art = 'leer';
    else if (m.wartungen.some((w) => w.betrifft.includes(d.slug) && ueberlappt(w.start, w.ende))) art = 'wartung';
    else if ((minuten[tagSchluessel(tag)] || 0) > 0 || m.stoerungen.some((s) => s.dienst === d && !s.langsam && ueberlappt(s.start, s.ende))) art = 'aus';
    else if (m.stoerungen.some((s) => s.dienst === d && s.langsam && ueberlappt(s.start, s.ende))) art = 'langsam';
    zaehler[art]++;
    const b = el('span', `f-${art}`);
    b.title = tagFmt.format(tag);
    balken.append(b);
  }
  const teile = [];
  if (zaehler.aus) teile.push(`${zaehler.aus} Tage mit Ausfall`);
  if (zaehler.langsam) teile.push(`${zaehler.langsam} Tage langsam`);
  if (zaehler.wartung) teile.push(`${zaehler.wartung} Tage mit Wartung`);
  if (zaehler.leer) teile.push(`${zaehler.leer} Tage ohne Daten`);
  balken.setAttribute('aria-label', `${d.name}, letzte 90 Tage: ${teile.length ? teile.join(', ') : 'durchgehend in Betrieb'}`);

  const w = (n, v) => { k.querySelector(`[data-w="${n}"]`).textContent = v; };
  // Messung jünger als ein Zeitraum: kein „100 % in 90 Tagen“ für Tage ohne Messung. Der erste solche Zeitraum
  // heißt „seit <Beginn>“, die längeren entfallen; links unter den Balken steht der Beginn der Messung.
  const seit = beginn ? kurzFmt.format(beginn) : '';
  let gezeigt = false;
  for (const n of [7, 30, 90]) {
    const feld = k.querySelector(`[data-w="u${n}"]`).parentElement;
    const jung = beginn && beginn > jetzt - n * TAG_MS;
    if (jung && gezeigt) { feld.remove(); continue; }
    if (jung) { gezeigt = true; feld.querySelector('dt').textContent = `Verfügbarkeit seit ${seit}`; }
    w(`u${n}`, prozent(verfuegbarkeit(minuten, beginn, n, jetzt)));
  }
  if (beginn && beginn > heute - (TAGE - 1) * TAG_MS) k.querySelector('.von').textContent = `Messung seit ${seit}`;
  const ms = (zusammen && (zusammen.timeWeek || zusammen.time)) || (live && Number(live.responseTime)) || null;
  w('ms', ms ? `${Math.round(ms)} ms` : '–');

  $('#dienste').append(k);
  return zustand;
}

function zeigeGesamt(zustaende) {
  const namen = (art) => DIENSTE.filter((_, i) => zustaende[i] === art).map((d) => d.name).join(', ');
  let art = 'ok', titel = 'Alle Dienste laufen';
  if (zustaende.includes('aus')) { art = 'stoerung'; titel = `Störung: ${namen('aus')}`; }
  else if (zustaende.includes('wartung')) { art = 'wartung'; titel = `Wartung: ${namen('wartung')}`; }
  else if (zustaende.includes('langsam')) { art = 'langsam'; titel = `${namen('langsam')} antwortet langsam`; }
  else if (zustaende.includes('unbekannt')) { art = 'unbekannt'; titel = 'Zustand gerade nicht vollständig abrufbar'; }
  const g = $('#gesamt');
  g.className = `gesamt ${art}`;
  $('#gesamt-pfad').setAttribute('d', PFADE[art]);
  $('#gesamt-titel').textContent = titel;
  // Takt: die App-Administration stößt die Prüfung alle 5 Minuten an. Kein „zuletzt …“: Upptime schreibt history/ nur bei einer Änderung, lastUpdated ist nicht die letzte Prüfung.
  $('#gesamt-text').textContent = 'Von außen geprüft alle 5 Minuten';
}

async function start() {
  const jetzt = Date.now();
  const [zusammen, issues, ...live] = await Promise.all([
    holen(`${ROH}history/summary.json`, true).catch(() => []),
    holen(API, true).catch(() => []),
    ...DIENSTE.map((d) => holen(`${ROH}history/${d.slug}.yml`).then(yamlFlach).catch(() => null)),
  ]);
  const m = meldungen(Array.isArray(issues) ? issues : [], jetzt);
  zeigeWartungen(m.kommend, jetzt);
  zeigeRegel(m.regel);
  const zustaende = DIENSTE.map((d, i) => zeigeDienst(d, live[i], (Array.isArray(zusammen) ? zusammen : []).find((s) => s.slug === d.slug), m, jetzt));
  zeigeGesamt(zustaende);
  zeigeMeldungen(m);
}

// Leerlauf (Grundregel): nur neu laden, solange die Seite sichtbar ist; beim Sichtbarwerden sofort, wenn veraltet.
const TAKT = 5 * 60000;
let geladen = Date.now();
function neu() { geladen = Date.now(); $('#dienste').replaceChildren(); start(); }
start();
setInterval(() => { if (document.visibilityState === 'visible') neu(); }, TAKT);
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible' && Date.now() - geladen >= TAKT) neu();
});
