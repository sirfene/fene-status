-- Datenbank-Last prüfen (gemeinsame Teile, Fassung 15). Nur lesend, nur Statistik und Katalog, keine Inhalte.
-- Aufruf: gemeinsam/db/last.sh (lokal nach den Migrationen und auf dem Server gegen die echte Datenbank).
-- Anlass: Pultnachbar 12.12.2026 – der Worker las alle paar Sekunden die ganze Job-Tabelle
-- (672 000 Seq-Scans, 2,4 Mrd. gelesene Zeilen bei 6 714 Zeilen); behoben mit einem Teil-Index.
\set QUIET on
\set ON_ERROR_STOP on
\pset footer off
\pset null '-'
BEGIN READ ONLY;
\echo '== Statistik seit'
SELECT coalesce(to_char(stats_reset, 'YYYY-MM-DD HH24:MI'), 'Start der Datenbank') AS seit
FROM pg_stat_database WHERE datname = current_database();

\echo '== BEFUND Fremdschlüssel ohne Index in Tabellen ab 1 000 Zeilen (Löschen der Elterzeile oder Suche danach liest die ganze Tabelle)'
SELECT c.conrelid::regclass AS tabelle, c.conname AS fremdschluessel, t.n_live_tup AS zeilen,
       (SELECT string_agg(a.attname, ', ' ORDER BY k.n) FROM unnest(c.conkey) WITH ORDINALITY k(attnum, n)
          JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.attnum) AS spalten
FROM pg_constraint c
JOIN pg_stat_user_tables t ON t.relid = c.conrelid
WHERE c.contype = 'f' AND t.n_live_tup >= 1000
  AND NOT EXISTS (
    SELECT 1 FROM pg_index i
    WHERE i.indrelid = c.conrelid
      AND (string_to_array(i.indkey::text, ' ')::int2[])[1:cardinality(c.conkey)] @> c.conkey
      AND (string_to_array(i.indkey::text, ' ')::int2[])[1:cardinality(c.conkey)] <@ c.conkey)
ORDER BY 1, 2;

\echo '== BEFUND Tabellen, die oft ganz gelesen werden (ab 1 000 Zeilen, 1 000 Durchläufe, im Mittel 500 Zeilen je Durchlauf)'
SELECT relid::regclass AS tabelle, n_live_tup AS zeilen, seq_scan AS ganz_gelesen, seq_tup_read AS gelesene_zeilen,
       coalesce(idx_scan, 0) AS ueber_index
FROM pg_stat_user_tables
WHERE n_live_tup >= 1000 AND seq_scan >= 1000
  AND seq_tup_read / greatest(seq_scan, 1) >= 500
ORDER BY seq_tup_read DESC;

\echo '== Hinweis: meist geschriebene Tabellen (Schreibvorgänge je Zeile; hoch = ständiges Aktualisieren derselben Zeilen)'
SELECT relid::regclass AS tabelle, n_live_tup AS zeilen, n_tup_ins AS eingefuegt, n_tup_upd AS geaendert,
       n_tup_del AS geloescht, n_dead_tup AS tot,
       round((n_tup_ins + n_tup_upd + n_tup_del)::numeric / greatest(n_live_tup, 1), 1) AS je_zeile
FROM pg_stat_user_tables
WHERE n_tup_ins + n_tup_upd + n_tup_del > 0
ORDER BY n_tup_ins + n_tup_upd + n_tup_del DESC LIMIT 5;

\echo '== Hinweis: Indizes ohne Nutzung (über 1 MB, keine Eindeutigkeit)'
SELECT s.relname AS tabelle, s.indexrelname AS index_name, pg_size_pretty(pg_relation_size(s.indexrelid)) AS groesse
FROM pg_stat_user_indexes s JOIN pg_index i ON i.indexrelid = s.indexrelid
WHERE s.idx_scan = 0 AND NOT i.indisunique
  AND pg_relation_size(s.indexrelid) > 1024 * 1024
ORDER BY pg_relation_size(s.indexrelid) DESC;
ROLLBACK;
