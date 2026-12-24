-- Statistiques publiques : un seul relevé, recalculé chaque nuit par la tâche planifiée, jamais
-- en direct (ADR 2026-12-24-registre-durcissement.md). La répartition par registre national a sa
-- propre date : elle ne change qu'avec au moins trente jours et vingt inscriptions d'écart.
CREATE TABLE stats_snapshot (
  id         INTEGER PRIMARY KEY CHECK (id = 1),
  data       TEXT NOT NULL,                   -- JSON : totaux, États, série quotidienne
  peoples    TEXT,                            -- JSON arrondi, NULL sous le seuil de publication
  peoples_at TEXT,                            -- date de la répartition publiée
  updated_at TEXT NOT NULL
);
