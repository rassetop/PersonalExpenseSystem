-- script del database (SQLite) sistema spese personali
PRAGMA foreign_keys = ON;
-- creazione delle tabelle
-- categoria di spesa
CREATE TABLE IF NOT EXISTS categorie (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
    CHECK (length(trim(nome)) > 0)
);
-- spese giornaliere
CREATE TABLE IF NOT EXISTS spese (
    id INTEGER PRIMARY KEY AUTOINCREMENT, 
    data TEXT NOT NULL,
    importo REAL NOT NULL,
    categoria_id INTEGER NOT NULL,
    descrizione TEXT,
    CHECK (importo >0),
    CHECK (data GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
           AND date(data) IS NOT NULL),
           FOREIGN KEY (categoria_id) REFERENCES categorie (id)
           ON UPDATE CASCADE
           ON DELETE RESTRICT
);
-- budget mensile
CREATE TABLE IF NOT EXISTS budget (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mese TEXT NOT NULL,
    categoria_id INTEGER NOT NULL,
    importo REAL NOT NULL,
    CHECK (importo >0),
    CHECK (mese GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'
    AND date(mese || '-01') IS NOT NULL),
    UNIQUE (mese,categoria_id),
    FOREIGN KEY (categoria_id) REFERENCES categorie (id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
);
-- dati di esempio 
INSERT INTO categorie (nome) VALUES
    ('Alimentari'),
    ('Trasporti'),
    ('Svago'),
    ('Bollette');
INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES
    ('2026-01-05',  82.40, (SELECT id FROM categorie WHERE nome = 'Alimentari'), 'Spesa settimanale'),
    ('2026-01-12',  95.10, (SELECT id FROM categorie WHERE nome = 'Alimentari'), 'Spesa settimanale'),
    ('2026-01-15',  25.00, (SELECT id FROM categorie WHERE nome = 'Alimentari'), 'Pranzo'),
    ('2026-01-20', 118.00, (SELECT id FROM categorie WHERE nome = 'Alimentari'), 'Spesa e cena fuori'),
    ('2026-01-03',  50.00, (SELECT id FROM categorie WHERE nome = 'Trasporti'),  'Abbonamento autobus'),
    ('2026-01-18',  70.00, (SELECT id FROM categorie WHERE nome = 'Trasporti'),  'Benzina'),
    ('2026-01-25',  30.00, (SELECT id FROM categorie WHERE nome = 'Svago'),      'Cinema e pizza'),
    ('2026-01-28', 140.00, (SELECT id FROM categorie WHERE nome = 'Bollette'),   'Luce e gas'),
    ('2026-02-02',  76.30, (SELECT id FROM categorie WHERE nome = 'Alimentari'), 'Spesa settimanale'),
    ('2026-02-10',  45.00, (SELECT id FROM categorie WHERE nome = 'Trasporti'),  'Benzina'),
    ('2026-02-14',  60.00, (SELECT id FROM categorie WHERE nome = 'Svago'),      NULL);

INSERT INTO budget (mese, categoria_id, importo) VALUES
    ('2026-01', (SELECT id FROM categorie WHERE nome = 'Alimentari'), 300.00),
    ('2026-01', (SELECT id FROM categorie WHERE nome = 'Trasporti'),  150.00),
    ('2026-01', (SELECT id FROM categorie WHERE nome = 'Svago'),       50.00),
    ('2026-02', (SELECT id FROM categorie WHERE nome = 'Alimentari'), 300.00),
    ('2026-02', (SELECT id FROM categorie WHERE nome = 'Svago'),       50.00);
