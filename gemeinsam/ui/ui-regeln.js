/* Gemeinsame Regeln der Oberflächen-Prüfung aller Fene-Apps (E36), Teil von gemeinsam/ (Fassung: gemeinsam/FASSUNG).
   Quelle: fene-app-admin gemeinsam/ui/ui-regeln.js – ändern nur dort; die Apps haben gemeinsam/ als wörtliche Kopie.
   Neue Regel oder Fehlalarm: als Vorschlag melden (gemeinsam/LIESMICH.md), nicht in der Kopie ändern.
   Jede Regel hat eine Gegenprobe in gemeinsam/ui/probe.py (gemeinsam/ui/probe.sh).

   Aufruf aus Playwright (Python) über gemeinsam/ui/fene_ui.py:  fene_ui.regeln(page, optionen), Fotos fene_ui.foto
   (oder direkt page.evaluate(Path("gemeinsam/ui/ui-regeln.js").read_text(), optionen))
   Ergebnis: Liste von {regel, kind, text}. Optionen (alle wahlweise):
     handy       true bei Fenstern bis 480 px (Regeln für das Handy)
     touch       true auf Touch-Geräten (Tippziele); nur zusammen mit has_touch=True im Playwright-Kontext, sonst gilt
                 pointer: fine und Korrekturen über @media (pointer: coarse) bleiben unsichtbar (Regel touch-kontext)
                 Chromium verliert die Nachbildung bei jedem ganzseitigen Foto: Fotos über fene_ui.foto machen
     karte       Rahmen für „ragt über den Rahmen“, Vorgabe ".card, dialog, [role=dialog]"
     karte_rand  true: als Rahmen zählt auch der nächste Vorfahr mit sichtbarem Rand links und rechts (Pultnachbar)
     klickbar    Elemente, die per Klick öffnen und eine Hand zeigen müssen (z. B. 'tr[tabindex="0"]')
     oben        Leisten, die oben anliegen dürfen und Abstand zur Statusleiste brauchen (z. B. ".nav, .drawer");
                 (feste Leisten oben findet die Regel auch ohne Angabe)
     suchbereich Bereich, dessen Breite ein Suchfeld auf dem Handy füllt, Vorgabe ".toolbar, .card, dialog, main"
     ignorieren  Bereiche, die keine Regel prüft (z. B. "[data-vorschau]" für absichtlich verkleinerte Vorschauen),
                 oder je Regel {regel: "Selektor", "*": "Selektor für alle"}, z. B. {"abgeschnitten": ".thumbs"}
     ohne        {regel: "Grund"} – Regeln, die die App bewusst nicht anwendet; der Grund steht in der App
     mehrzahl    weitere Wörter, die nach „1“ nicht in der Mehrzahl stehen dürfen
     tippziel    Mindestgröße für Tippziele in px, Vorgabe 44 (Apple HIG)
*/
(o) => {
  o = o || {};
  const out = [];
  const W = document.documentElement.clientWidth;
  const ohne = o.ohne || {};
  const ign = o.ignorieren;
  // ausgenommen: ganze Bereiche (Text) oder je Regel ({regel: Selektor, "*": Selektor}; Vorschlag Pultnachbar 10.12.)
  const skipFor = (el, regel) => {
    if (!el || !ign) return false;
    if (typeof ign === 'string') return !!el.closest(ign);
    const sel = [ign['*'], ign[regel]].filter(Boolean).join(', ');
    return !!(sel && el.closest(sel));
  };
  const ignored = el => skipFor(el, '*');
  const push = (regel, kind, text, el) => {
    if (regel in ohne || skipFor(el, regel)) return;
    out.push({ regel, kind, text: String(text || '').replace(/\s+/g, ' ').trim().slice(0, 60) });
  };
  const name = el => el.getAttribute('aria-label') || el.placeholder || el.alt || (el.innerText || '').trim() || el.tagName.toLowerCase();
  const scrolls = el => { for (let e = el.parentElement; e; e = e.parentElement) { const x = getComputedStyle(e).overflowX; if (x === 'auto' || x === 'scroll') return true; } return false; };
  const visible = el => el.checkVisibility ? el.checkVisibility() : !!el.getClientRects().length;
  const ctx = document.createElement('canvas').getContext('2d');
  const karte = o.karte || '.card, dialog, [role=dialog]';
  const controls = 'input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=hidden]),select,textarea,button,a.btn,label.btn';
  const knoepfe = 'button, .button, .btn';
  const fields = 'input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=hidden]):not([type=range]),select';
  const frame = el => {
    const c = el.parentElement && el.parentElement.closest(karte);
    if (!o.karte_rand) return c;
    for (let e = el.parentElement; e && e !== document.body && e !== c; e = e.parentElement) {
      const x = getComputedStyle(e); if (parseFloat(x.borderLeftWidth) > 0 && parseFloat(x.borderRightWidth) > 0) return e;
    }
    return c;
  };
  const normEl = document.createElement('i'); normEl.style.display = 'none'; document.body.appendChild(normEl);
  const norm = v => { normEl.style.backgroundColor = ''; normEl.style.backgroundColor = v; return getComputedStyle(normEl).backgroundColor; };

  // breite – Seite breiter als das Fenster; genannt wird das äußerste Element, das übersteht
  if (document.documentElement.scrollWidth > W + 1) {
    const wide = [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > W + 1 && !scrolls(e)
      && !(e.parentElement && e.parentElement !== document.body && e.parentElement.getBoundingClientRect().right > W + 1));
    push('breite', 'Seite breiter als Fenster', document.documentElement.scrollWidth + 'px: '
      + wide.slice(0, 3).map(e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).join('.') : '')).join(', '));
  }

  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect(); if (r.width <= 1 || r.height <= 1) continue;
    if (ignored(el) || el.closest('.sr-only')) continue;
    const pad = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight) + parseFloat(cs.borderLeftWidth) + parseFloat(cs.borderRightWidth);
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());

    // platzhalter – Platzhalter passt nicht ins Feld (mehrzeilig: längste Zeile)
    if ((el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') && el.placeholder && !el.value) {
      ctx.font = cs.font; const tw = Math.max(...el.placeholder.split('\n').map(l => ctx.measureText(l).width));
      if (tw > r.width - pad + 2) push('platzhalter', 'Platzhalter abgeschnitten', el.placeholder, el);
    }
    // auswahl – gewählter Text passt nicht ins Auswahlfeld; auswahl-leer – nichts gewählt und kein Hinweis
    if (el.tagName === 'SELECT' && !el.multiple) {
      const t = el.options[el.selectedIndex]?.text || ''; ctx.font = cs.font;
      if (ctx.measureText(t).width > r.width - pad - 18 + 2) push('auswahl', 'Auswahl abgeschnitten', t, el);
      if (!t.trim()) push('auswahl-leer', 'Auswahl leer (nichts gewählt, kein Hinweis)', name(el), el);
    }
    // abgeschnitten – Text wird von overflow oder Auslassungspunkten abgeschnitten
    const clips = ['hidden', 'clip'].includes(cs.overflowX) || cs.textOverflow === 'ellipsis';
    if (clips && (el.innerText || '').trim() && el.scrollWidth > el.clientWidth + 2) push('abgeschnitten', 'Text abgeschnitten', name(el), el);
    // wort – langes Wort ragt aus seiner Spalte, ohne abgeschnitten zu sein (Pultnachbar 09.12.)
    // (Beschriftungen prüft „beschriftung“ genauer; nicht in SVG: dort sind scrollWidth/clientWidth keine Spalte –
    // Fehlalarm an Achsenbeschriftungen, Verwaltung 10.12.)
    // Ausnahme (Fassung 49): die 44-px-Trefferfläche eines „?“ (data-hilfe) mit negativem Rand ragt bis 12 px über
    const hilfe = el.querySelector(':scope > [data-hilfe]') ? 12 : 0;
    if (!clips && own && !(el instanceof SVGElement) && cs.display !== 'inline' && !el.matches('input,select,textarea,button,[role=radio],[role=tab],label,legend') && el.scrollWidth > el.clientWidth + 2 + hilfe && !scrolls(el))
      push('wort', 'Wort ragt aus der Spalte', name(el), el);
    // karte – Eingabe, Knopf oder Bild steht über den Rand seiner Karte (Bilder und Rahmen mit Rand: Pultnachbar)
    if (el.matches(controls + ',img') && !scrolls(el)) {
      const c = frame(el);
      if (c) { const cr = c.getBoundingClientRect(); if (r.right > cr.right + 1 || r.left < cr.left - 1) push('karte', 'Ragt über den Rahmen', name(el), el); }
    }
    // farbe – eigene Farbe (style="background: …") von einer Regel überdeckt (Pultnachbar 02.12.: Stiftfarbe war weiß)
    const own_bg = el.style && el.style.backgroundColor;
    if (own_bg && !/^(initial|inherit|unset|transparent|currentcolor)$/i.test(own_bg) && !own_bg.includes('var(')
        && norm(own_bg) !== cs.backgroundColor && cs.transitionDuration.split(',').every(d => parseFloat(d) === 0))
      push('farbe', 'Farbe überdeckt', name(el) + ': ' + own_bg + ' → ' + cs.backgroundColor, el);
    // dialog – Inhalt eines Dialogs ragt aus dem Fenster (Pultnachbar)
    if (el.closest('dialog,[role=dialog]') && r.right > W + 1 && !scrolls(el)) push('dialog', 'Dialog ragt aus dem Fenster', name(el), el);
    // flex-shrink – Kasten in einer Flex-Spalte zusammengedrückt statt gescrollt (Verwaltung 09.12.)
    const pcs = el.parentElement && getComputedStyle(el.parentElement);
    if (pcs && !el.matches('input,select,textarea') && pcs.display === 'flex' && pcs.flexDirection === 'column'
        && ['hidden', 'clip'].includes(cs.overflowY) && el.scrollHeight > el.clientHeight + 2 && parseFloat(cs.flexShrink) > 0)
      push('flex-shrink', 'Kasten zusammengedrückt (flex-shrink)', name(el), el);
    // wortspalte – Knöpfe drücken den Text daneben zu einer schmalen Spalte mit einem Wort je Zeile (Verwaltung 10.12.,
    // „Zu tun“ auf dem Handy mit zwei Knöpfen): Text ab 40 Zeichen, schmaler als 45 % der Reihe und über vier Zeilen
    if ((cs.display === 'flex' || cs.display === 'inline-flex') && !cs.flexDirection.startsWith('column') && el.children.length > 1
        && [...el.children].some(c => visible(c) && (c.matches(knoepfe) || c.querySelector(knoepfe)))) {
      for (const t of el.children) {
        if (!visible(t) || t.matches(controls) || t.querySelector(controls)) continue;
        const txt = (t.innerText || '').trim(); if (txt.length < 40) continue;
        const tb = t.getBoundingClientRect(), tcs = getComputedStyle(t), lh = parseFloat(tcs.lineHeight) || parseFloat(tcs.fontSize) * 1.4;
        if (tb.width < el.clientWidth * 0.45 && tb.height > lh * 4.5) push('wortspalte', 'Text neben Knöpfen zur Wortspalte gequetscht', txt, t);
      }
    }
    // rollbalken – Rollbalken wegen weniger Pixel Überhang (Gschafft 05.12.); nicht bei Bereichen über die ganze
    // Fensterhöhe (Bereich von rechts, Seite): dort hängt es nur davon ab, wie lang der Inhalt gerade ist
    if (['auto', 'scroll'].includes(cs.overflowY) && el.clientHeight > 0 && el.clientHeight < innerHeight * 0.9) {
      const extra = el.scrollHeight - el.clientHeight;
      if (extra > 0 && extra < 12) push('rollbalken', 'Rollbalken durch ' + extra + ' px Überhang', name(el), el);
    }
    // felder-versetzt – Felder oder Knöpfe nebeneinander in einer Reihe, die nicht bündig stehen: Eingaben enden nicht
    // auf einer Höhe (Beschriftung bricht um; Pultnachbar, Verwaltung, Gschafft), oder gleich hohe Felder bzw. Knöpfe
    // beginnen versetzt, auch wenn ihr Kasten selbst versetzt beginnt (Rand; Vorschlag Gschafft 10.12.)
    if ((cs.display === 'flex' || cs.display === 'grid') && !cs.flexDirection.startsWith('column') && el.children.length > 1) {
      const items = [];
      for (const ch of el.children) {
        const cr = ch.getBoundingClientRect(); if (!cr.height || !visible(ch)) continue;
        if (ch.matches(knoepfe)) { items.push({ k: 'Knöpfe', top: cr.top, f: ch, b: cr }); continue; }
        const f = ch.matches(fields) ? [ch] : [...ch.querySelectorAll(fields)];
        if (f.length === 1 && visible(f[0])) items.push({ k: 'Felder', top: cr.top, f: f[0], b: f[0].getBoundingClientRect() });
      }
      for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
        const a = items[i], b = items[j]; if (a.k !== b.k || !a.b.height || !b.b.height) continue;
        const box = Math.abs(a.top - b.top) < 2;
        if (!box && Math.min(a.b.bottom, b.b.bottom) - Math.max(a.b.top, b.b.top) <= Math.min(a.b.height, b.b.height) / 2) continue;
        if ((box && a.k === 'Felder' && Math.abs(a.b.bottom - b.b.bottom) > 3)
            || (Math.abs(a.b.height - b.b.height) <= 4 && Math.abs(a.b.top - b.b.top) > 2))
          push('felder-versetzt', a.k + ' versetzt', name(a.f) + ' / ' + name(b.f), el);
      }
    }
    // ios-16px – iOS zoomt beim Antippen von Eingaben unter 16 px hinein (Verwaltung 07.12.)
    if (o.handy && el.matches('input:not([type=checkbox]):not([type=radio]):not([type=range]), select, textarea') && parseFloat(cs.fontSize) < 16)
      push('ios-16px', 'Eingabe unter 16 px (iOS zoomt)', name(el), el);
  }

  // beschriftung – Textstück ragt über sein Element, obwohl der Kasten passt (Gschafft 10.12.: langes Wort im label).
  // Gemessen wird das Textstück selbst (Range), nicht der Kasten.
  for (const el of document.querySelectorAll('button, [role=radio], [role=tab], label, legend')) {
    const r = el.getBoundingClientRect(); if (!r.width || !visible(el) || scrolls(el) || ignored(el)) continue;
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let t = tw.nextNode(); t; t = tw.nextNode()) {
      if (!t.textContent.trim() || t.parentElement.closest('.sr-only')) continue;
      const rg = document.createRange(); rg.selectNodeContents(t); const tr = rg.getBoundingClientRect();
      if (tr.width && (tr.right > r.right + 1 || tr.left < r.left - 1)) { push('beschriftung', 'Beschriftung ragt über den Rahmen', t.textContent, el); break; }
    }
  }

  // ohne-text – Knopf oder Verweis ohne Namen für Vorleseprogramme (Gschafft); tippziel – zu klein auf Touch-Geräten
  for (const el of document.querySelectorAll('a[href], button')) {
    if (!visible(el) || ignored(el)) continue; const r = el.getBoundingClientRect(); if (!r.width) continue;
    if (!(el.innerText || '').trim() && !el.getAttribute('aria-label') && !el.getAttribute('title') && !el.getAttribute('aria-labelledby')
        && !el.querySelector('img[alt]:not([alt=""]), svg[aria-label], .sr-only'))
      push('ohne-text', el.tagName.toLowerCase() + ' ohne Text', el.outerHTML.slice(0, 60), el);
    const min = (o.tippziel || 44) - 0.5;
    if (o.touch && el.tagName === 'BUTTON' && (r.height < min || r.width < min))
      push('tippziel', 'Tippziel zu klein (' + Math.round(r.width) + '×' + Math.round(r.height) + ')', name(el), el);
  }

  // touch-kontext – touch ohne Touch-Kontext: dann gilt pointer: fine, Korrekturen für Touch bleiben unsichtbar
  // (Vorschlag Pultnachbar 10.12.: Tippziele trotz Korrektur gemeldet)
  if (o.touch && !matchMedia('(pointer: coarse)').matches)
    push('touch-kontext', 'Option touch ohne Touch-Kontext (Playwright: has_touch=True)', '');

  // schliessen – Schließen/Beenden einer Leiste über die ganze Breite steht am rechten Rand (Pultnachbar 02.12.)
  for (const x of document.querySelectorAll('button[aria-label*="beenden" i], button[aria-label*="schließen" i]')) {
    const p = x.parentElement; if (!p || !visible(x)) continue;
    const pr = p.getBoundingClientRect(), xr = x.getBoundingClientRect(), pc = getComputedStyle(p);
    if (pc.display === 'flex' && !pc.flexDirection.startsWith('column') && pr.width > W * 0.9 && p.lastElementChild === x && xr.right < pr.right - 60)
      push('schliessen', 'Schließen nicht rechts', x.getAttribute('aria-label'), x);
  }

  // hand – klickbares Element ohne Hand-Zeiger (Verwaltung 10.12.)
  if (o.klickbar) for (const el of document.querySelectorAll(o.klickbar)) {
    if (visible(el) && !ignored(el) && getComputedStyle(el).cursor !== 'pointer') push('hand', 'Klickbar ohne Hand-Zeiger', name(el), el);
  }

  // suchfeld – Suchfeld auf dem Handy nicht über die ganze Breite seines Bereichs
  if (o.handy) for (const el of document.querySelectorAll('input[type=search]')) {
    if (!visible(el) || ignored(el)) continue;
    const box = el.closest(o.suchbereich || '.toolbar, .card, dialog, main') || document.body;
    // Innenabstand und Rand des Bereichs und aller Vorfahren dazwischen abziehen (Vorschlag Pultnachbar 13.12.:
    // Dialoge mit dem Abstand auf dem Inhalt statt auf dem dialog)
    let inner = box.getBoundingClientRect().width;
    for (let a = el.parentElement; a; a = a === box ? null : a.parentElement) {
      const s = getComputedStyle(a);
      inner -= parseFloat(s.paddingLeft) + parseFloat(s.paddingRight) + parseFloat(s.borderLeftWidth) + parseFloat(s.borderRightWidth);
    }
    if (el.getBoundingClientRect().width < inner - 2) push('suchfeld', 'Suchfeld auf dem Handy nicht ganz breit', name(el), el);
  }

  // statusleiste – als App (viewport-fit=cover) beginnt Oben-Anliegendes unter der Statusleiste (Verwaltung 08.12.).
  // Playwright kennt keine Statusleiste: geprüft wird, ob eine passende Regel mit env(safe-area-inset-top) existiert –
  // für die Leisten aus „oben“ und für jede feste (fixed/sticky) Leiste, die oben anliegt (Vorschlag Pultnachbar 10.12.).
  // Feste Leisten brauchen den Abstand selbst (oder in ihrem Inhalt), andere auch über einen Vorfahren.
  if (/viewport-fit=cover/.test(document.querySelector('meta[name=viewport]')?.content || '')) {
    const safe = []; const walk = rules => { for (const r of rules) { if (r.cssRules) walk(r.cssRules); if (/safe-area-inset-top/.test(r.cssText)) safe.push(r.selectorText || ''); } };
    for (const sh of document.styleSheets) { try { walk(sh.cssRules); } catch (e) { /* fremde Stilvorlage */ } }
    if (!safe.length) push('statusleiste', 'Kein Abstand zur Statusleiste (safe-area-inset-top) bei viewport-fit=cover', '');
    else {
      const bars = new Set(o.oben ? document.querySelectorAll(o.oben) : []);
      for (const el of document.querySelectorAll('body *')) if (/^(fixed|sticky)$/.test(getComputedStyle(el).position)) bars.add(el);
      for (const el of bars) {
        if (!visible(el) || ignored(el)) continue;
        const r = el.getBoundingClientRect(), fest = /^(fixed|sticky)$/.test(getComputedStyle(el).position);
        if (r.top > 1 || r.height < 1) continue;
        if (!(o.oben && el.matches(o.oben)) && (r.height > innerHeight / 2 || r.width < W / 2)) continue;  // nur Leisten
        const ok = safe.some(sel => { try { return sel && (fest ? el.matches(sel) || !!el.querySelector(sel) : !!el.closest(sel)); } catch (e) { return false; } });
        if (!ok) push('statusleiste', 'Leiste oben ohne Abstand zur Statusleiste', name(el), el);
      }
    }
  }
  // statusleiste-stil – als App undurchsichtige Statusleiste wie in der Verwaltung (Entscheidung 10.12.2026, Vorschlag
  // Gschafft): nie black-translucent (iOS 26 verwischt dann auch unter der Leiste, CSS hilft nicht), dazu theme-color
  // im Ton der Seite. Gilt für Seiten, die sich als App installieren lassen (apple-mobile-web-app-capable / manifest).
  if (document.querySelector('meta[name=apple-mobile-web-app-capable], meta[name=mobile-web-app-capable], link[rel=manifest]')) {
    const st = document.querySelector('meta[name=apple-mobile-web-app-status-bar-style]')?.content || 'default';
    if (st === 'black-translucent') push('statusleiste-stil', 'Statusleiste durchscheinend (black-translucent) – iOS verwischt den Kopf', st);
    const metas = [...document.querySelectorAll('meta[name=theme-color]')];
    const tc = metas.find(m => !m.media || matchMedia(m.media).matches);
    if (!metas.length) push('statusleiste-stil', 'theme-color fehlt (Statusleiste im Ton der Seite)', '');
    else if (tc) {
      // theme-color (passend zu media) gegen den Hintergrund oben in der Mitte, wo die Statusleiste anschließt
      // (Vorschlag Pultnachbar 10.12.: eigenes Hell/Dunkel ohne nachgezogenes theme-color). Halbdurchsichtige Ebenen
      // nach ihrem Alphawert mit dem Darunterliegenden mischen (Vorschlag Pultnachbar 10.12., Fassung 5); ganz unten Weiß.
      const rgba = c => { const v = (c.match(/[\d.]+/g) || []).map(Number); return v.length >= 3 ? [v[0], v[1], v[2], v.length > 3 ? v[3] : 1] : null; };
      const layers = []; let base = null;
      for (let e = document.elementFromPoint(W / 2, 1); e && !base; e = e.parentElement) {
        const c = rgba(getComputedStyle(e).backgroundColor);
        if (c && c[3] >= 1) base = c; else if (c && c[3] > 0) layers.push(c);
      }
      let b = base || [255, 255, 255, 1];
      for (const l of layers.reverse()) b = [0, 1, 2].map(i => l[3] * l[i] + (1 - l[3]) * b[i]);
      const a = rgba(norm(tc.content)), bg = 'rgb(' + b.slice(0, 3).map(Math.round).join(', ') + ')';
      if (a && Math.max(...[0, 1, 2].map(i => Math.abs(a[i] - b[i]))) > 40)
        push('statusleiste-stil', 'theme-color weicht vom Kopf ab', tc.content + ' / ' + bg);
    }
  }

  // fokus – Fokusrahmen um eine große Fläche liegt als Strich über dem Inhalt (Pultnachbar 02.12.)
  { const a = document.activeElement; if (a && a !== document.body && !ignored(a)) { const ac = getComputedStyle(a);
    if (ac.outlineStyle !== 'none' && parseFloat(ac.outlineWidth) > 0 && a.getBoundingClientRect().height > innerHeight * 0.4) push('fokus', 'Fokusrahmen über großer Fläche', name(a)); } }

  // datei – Dateiauswahl des Browsers sichtbar („Datei auswählen / Keine ausgewählt“) statt als Knopf (Gschafft)
  for (const f of document.querySelectorAll('input[type=file]')) {
    const r = f.getBoundingClientRect(); if (r.width > 2 && r.height > 2 && getComputedStyle(f).visibility !== 'hidden' && !ignored(f)) push('datei', 'Dateiauswahl ungestaltet (Browser-Knopf sichtbar)', '');
  }

  // text-neben – Erklärtext (p) in einer Reihe (flex in Zeilenrichtung oder grid) teilt sich die Zeile mit einem
  // Bedienelement daneben; oft erst am großen Bildschirm (Vorschlag Gschafft 15.12.: Einrichtungsassistent)
  for (const p of document.querySelectorAll('p')) {
    const par = p.parentElement, ps = par && getComputedStyle(par);
    if (!visible(p) || ignored(p) || !ps || !/flex|grid/.test(ps.display) || ps.flexDirection.startsWith('column')) continue;
    // Statusmeldung (Ladeanzeige, Fehler) ist Rückmeldung, kein Erklärtext (Vorschlag Pultnachbar 20.12.)
    if (p.closest('[role=status], [role=alert]')) continue;
    const r = p.getBoundingClientRect();
    for (const sib of par.children) {
      const ctl = 'input:not([type=hidden]), select, textarea, button, [role=radio], [role=switch], [role=combobox]';
      if (sib === p || !visible(sib) || sib.matches('legend') || !(sib.matches(ctl) || sib.querySelector(ctl))) continue;
      // offener Dialog oder fixierte Leiste liegt über der Seite, nicht in der Zeile (Vorschlag Pultnachbar 17.12.)
      if (sib.matches('dialog[open]') || sib.querySelector('dialog[open]') || getComputedStyle(sib).position === 'fixed') continue;
      const q = sib.getBoundingClientRect();
      if (q.width && q.height && q.top < r.bottom - 2 && q.bottom > r.top + 2) { push('text-neben', 'Erklärtext neben Bedienelement', name(p), p); break; }
    }
  }

  // erklaerabsatz – Erklärung in kleiner Schrift mit mehr als zwei Zeilen (am Handy drei) in einer Karte oder Leiste:
  // gehört hinter „?“ (Grundregeln 3.10, Fassung 49; Regel der Verwaltung seit 10.12.). Nicht: Statusmeldungen,
  // Fehler, die Erklärung hinter „?“ selbst; nur in Karten und Leisten mit Bedienelementen (Feld, Knopf; Verweise
  // zählen nicht), sonst meldet sie Merkmalskarten einer Startseite (Vorschlag Gschafft 21.12.)
  const bedien = 'input:not([type=hidden]), select, textarea, button, [role=button]';
  const basis = parseFloat(getComputedStyle(document.body).fontSize) || 16;
  for (const p of document.querySelectorAll('p')) {
    const k = p.closest(o.karte || '.card, dialog, [role=dialog]');
    if (!visible(p) || ignored(p) || !k || ![...k.querySelectorAll(bedien)].some(visible)) continue;
    if (p.closest('[role=status], [role=alert], [data-hilfe-text]')) continue;
    const pc = getComputedStyle(p), fs = parseFloat(pc.fontSize), lh = parseFloat(pc.lineHeight) || fs * 1.45;
    if (fs >= basis - 0.5) continue;
    if (p.getBoundingClientRect().height > lh * (o.handy ? 3.5 : 2.5)) push('erklaerabsatz', 'Erklärabsatz zu lang (gehört hinter „?“)', name(p), p);
  }

  // reiter-aktiv – in einer Reiterleiste höchstens ein Reiter aktiv (Vorschlag Gschafft 15.12.: gleicher Pfad mit
  // anderer Abfrage, Vue Router markiert alle als exact-active)
  for (const bar of document.querySelectorAll('nav, [role=tablist], .tabs')) {
    const on = [...bar.querySelectorAll('a.router-link-exact-active, [aria-current=page], [role=tab][aria-selected=true]')]
      .filter(a => visible(a) && a.parentElement.closest('nav, [role=tablist], .tabs') === bar);
    if (on.length > 1) push('reiter-aktiv', 'Mehrere Reiter aktiv', on.map(name).join(', '), bar);
  }

  // versetzt – Texte nebeneinander in einer Flex-Zeile mit versetzter Grundlinie, z. B. gestreckter Knopf neben Link
  // (Vorschlag Pultnachbar 17.12.: Fußzeile „Fehler melden“ / „Kaffee spendieren“); nur einzeiliger eigener Text
  // gleicher Schriftgröße, sonst Fehlalarm bei zweizeiligen Namen neben einer einzeiligen Angabe
  for (const el of document.querySelectorAll('*')) {
    const cs = getComputedStyle(el);
    if (!/flex/.test(cs.display) || cs.flexDirection !== 'row' || !visible(el) || ignored(el)) continue;
    const lines = [...el.children].map(c => {
      const t = [...c.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
      if (!t || !visible(c)) return null;
      const g = document.createRange(); g.selectNodeContents(t); const qs = g.getClientRects();
      return qs.length === 1 && qs[0].height ? [c, qs[0], getComputedStyle(c).fontSize] : null;
    }).filter(Boolean);
    let hit = null;
    for (let i = 0; i < lines.length && !hit; i++) for (let j = i + 1; j < lines.length && !hit; j++) {
      const [a, qa, fa] = lines[i], [b, qb, fb] = lines[j];
      const beide = s => (a.matches(s) || a.querySelector(s)) && (b.matches(s) || b.querySelector(s));
      if (beide(knoepfe) || beide(fields)) continue;  // Knöpfe bzw. Felder unter sich: Regel felder-versetzt
      if (fa === fb && qa.top < qb.bottom && qb.top < qa.bottom && Math.abs(qa.bottom - qb.bottom) > 1.5) hit = [a, b];
    }
    if (hit) push('versetzt', 'Text in einer Zeile versetzt', `${name(hit[0])} / ${name(hit[1])}`, el);
  }

  // mehrzahl – „1 Tage“, „1 Einträge“ … (Gschafft)
  const words = ['Monate', 'Wochen', 'Tage', 'Stunden', 'Minuten', 'Jahre', 'Einträge', 'Personen', 'Dateien', 'Instanzen', 'Kunden',
    'Aufträge', 'Rechnungen', 'Nachrichten', 'Seiten', 'Stücke', 'Fahrten', 'Befunde', 'Mitglieder', 'Konten'].concat(o.mehrzahl || []);
  const m = (document.body.innerText || '').match(new RegExp('(^|[^\\d,.])1 (' + words.join('|') + ')\\b'));
  if (m) push('mehrzahl', 'Mehrzahl nach 1', m[0]);

  normEl.remove();
  const seen = new Set();
  return out.filter(f => { const k = f.regel + f.text; if (seen.has(k)) return false; seen.add(k); return true; });
}
