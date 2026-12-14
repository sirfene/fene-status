// Ladezeit aus Sicht der Nutzer (Fassung 33, Grundregel „Leistung“): misst im Browser, wie schnell eine Seite steht
// (LCP), wie schnell sie auf Eingaben reagiert (INP, hier die längste Eingabe) und wie sehr sie springt (CLS), und
// schickt beim Verlassen genau drei Zahlen an die eigene API. Keine Adresse, kein Pfad, keine Kennung.
// Nur für angemeldete Nutzer einschalten (die API nimmt nur mit Sitzung an), ohne Bibliothek. `kopf`: Köpfe, die die
// API für schreibende Anfragen verlangt (Schutz gegen fremde Formulare), z. B. { 'X-Fa': '1' }.
//   import { ladezeitMessen } from '…/ladezeit.js'; ladezeitMessen('/api/v1/ladezeit', { 'X-Fa': '1' })
// Apps übernehmen die Datei unverändert (Kopie in der App-Administration: frontend/src/lib/ladezeit.js).

export function ladezeitMessen(url, kopf = {}) {
  if (typeof PerformanceObserver === 'undefined' || typeof fetch === 'undefined') return
  let lcp = null
  let inp = null
  let cls = 0
  let gesendet = false
  const beobachten = (type, fn, extra) => {
    try {
      new PerformanceObserver((list) => list.getEntries().forEach(fn)).observe({ type, buffered: true, ...extra })
    } catch {
      // Browser kennt die Art nicht (z. B. Safari ohne LCP): diese Zahl bleibt leer
    }
  }
  beobachten('largest-contentful-paint', (e) => { lcp = e.startTime })
  beobachten('event', (e) => { if (e.interactionId) inp = Math.max(inp ?? 0, e.duration) }, { durationThreshold: 40 })
  beobachten('layout-shift', (e) => { if (!e.hadRecentInput) cls += e.value })
  const senden = () => {
    if (gesendet || document.visibilityState !== 'hidden' || lcp === null) return
    gesendet = true
    const daten = { lcp_ms: Math.round(lcp), inp_ms: inp === null ? null : Math.round(inp), cls: Math.round(cls * 1000) / 1000 }
    // keepalive: die Anfrage überlebt das Schließen der Seite (wie sendBeacon, aber mit eigenen Köpfen)
    fetch(url, { method: 'POST', keepalive: true, credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', ...kopf }, body: JSON.stringify(daten) }).catch(() => {})
  }
  document.addEventListener('visibilitychange', senden)
}
