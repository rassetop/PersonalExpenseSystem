"""
SISTEMA SPESE PERSONALI
Gestione delle spese personali e del budget da console.
"""
import sqlite3
from datetime import datetime
from pathlib import Path

CARTELLA_PROGETTO = Path(__file__).resolve().parent.parent
FILE_SQL = CARTELLA_PROGETTO / "sql" / "database.sql"
FILE_DB = CARTELLA_PROGETTO / "spese.db"


# DATABASE

# apre il database, se il file non esiste lo crea con database.sql
def apri_database():
    da_creare = not FILE_DB.exists()
    conn = sqlite3.connect(FILE_DB)
    conn.execute("PRAGMA foreign_keys = ON")
    if da_creare:
        script = FILE_SQL.read_text(encoding="utf-8")
        conn.executescript(script)
        conn.commit()
    return conn


# restituisce l'id della categoria, oppure None se non esiste
def cerca_categoria(conn, nome):
    risultato = conn.execute("SELECT id FROM categorie WHERE nome = ?", (nome,))
    riga = risultato.fetchone()
    if riga is None:
        return None
    else:
        return riga[0]


# LETTURA E VALIDAZIONE DELL'INPUT

def leggi_testo(messaggio):
    testo = input(messaggio)
    return testo.strip()


# restituisce None se l'utente non scrive un numero
def leggi_importo(messaggio):
    testo = leggi_testo(messaggio)
    testo = testo.replace(",", ".")
    try:
        return float(testo)
    except ValueError:
        return None


def data_valida(testo):
    if len(testo) != 10:
        return False
    try:
        datetime.strptime(testo, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def mese_valido(testo):
    if len(testo) != 7:
        return False
    try:
        datetime.strptime(testo, "%Y-%m")
        return True
    except ValueError:
        return False


# GESTIONE CATEGORIE

def gestione_categorie(conn):
    print()
    print("--- Gestione Categorie ---")
    print("Categorie esistenti:")
    righe = conn.execute("SELECT nome FROM categorie ORDER BY nome").fetchall()
    for riga in righe:
        print(" - " + riga[0])

    nome = leggi_testo("Nome della nuova categoria: ")

    if nome == "":
        print("Errore: il nome della categoria non può essere vuoto.")
        return

    if cerca_categoria(conn, nome) is not None:
        print("La categoria esiste già.")
        return

    conn.execute("INSERT INTO categorie (nome) VALUES (?)", (nome,))
    conn.commit()
    print("Categoria inserita correttamente.")


# INSERIMENTO DI UNA SPESA

def inserisci_spesa(conn):
    print()
    print("--- Inserisci Spesa ---")
    data = leggi_testo("Data (YYYY-MM-DD): ")
    importo = leggi_importo("Importo: ")
    categoria = leggi_testo("Nome della categoria: ")
    descrizione = leggi_testo("Descrizione (facoltativa): ")

    if not data_valida(data):
        print("Errore: la data deve essere nel formato YYYY-MM-DD.")
        return

    if importo is None:
        print("Errore: l'importo deve essere un numero.")
        return

    if importo <= 0:
        print("Errore: l'importo deve essere maggiore di zero.")
        return

    categoria_id = cerca_categoria(conn, categoria)
    if categoria_id is None:
        print("Errore: la categoria non esiste.")
        return

    # descrizione lasciata vuota = NULL nel database
    if descrizione == "":
        descrizione = None

    conn.execute(
        "INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES (?, ?, ?, ?)",
        (data, importo, categoria_id, descrizione),
    )
    conn.commit()
    print("Spesa inserita correttamente.")


# DEFINIZIONE DEL BUDGET MENSILE

def definisci_budget(conn):
    print()
    print("--- Definisci Budget Mensile ---")
    mese = leggi_testo("Mese (YYYY-MM): ")
    categoria = leggi_testo("Nome della categoria: ")
    importo = leggi_importo("Importo del budget: ")

    if not mese_valido(mese):
        print("Errore: il mese deve essere nel formato YYYY-MM.")
        return

    if importo is None:
        print("Errore: il budget deve essere un numero.")
        return

    if importo <= 0:
        print("Errore: il budget deve essere maggiore di zero.")
        return

    categoria_id = cerca_categoria(conn, categoria)
    if categoria_id is None:
        print("Errore: la categoria non esiste.")
        return

    # controllo se per quel mese e quella categoria c'e' gia' un budget
    risultato = conn.execute(
        "SELECT id FROM budget WHERE mese = ? AND categoria_id = ?",
        (mese, categoria_id),
    )
    riga = risultato.fetchone()

    if riga is None:
        conn.execute(
            "INSERT INTO budget (mese, categoria_id, importo) VALUES (?, ?, ?)",
            (mese, categoria_id, importo),
        )
    else:
        conn.execute(
            "UPDATE budget SET importo = ? WHERE id = ?",
            (importo, riga[0]),
        )
    conn.commit()
    print("Budget mensile salvato correttamente.")


# REPORT

def report_totale_per_categoria(conn):
    righe = conn.execute(
        """
        SELECT c.nome, SUM(s.importo) AS totale
        FROM categorie AS c
        JOIN spese AS s ON s.categoria_id = c.id
        GROUP BY c.nome
        ORDER BY totale DESC
        """
    ).fetchall()

    print()
    if len(righe) == 0:
        print("Nessuna spesa registrata.")
        return

    print("Categoria".ljust(20, ".") + "Totale Speso")
    for riga in righe:
        nome = riga[0]
        totale = riga[1]
        print(nome.ljust(20, ".") + f"{totale:.2f}")


def report_spese_vs_budget(conn):
    # LEFT JOIN: il budget compare anche se in quel mese non ci sono spese
    righe = conn.execute(
        """
        SELECT b.mese, c.nome, b.importo, SUM(s.importo) AS speso
        FROM budget AS b
        JOIN categorie AS c ON c.id = b.categoria_id
        LEFT JOIN spese AS s
               ON s.categoria_id = b.categoria_id
              AND strftime('%Y-%m', s.data) = b.mese
        GROUP BY b.id
        ORDER BY b.mese, c.nome
        """
    ).fetchall()

    print()
    if len(righe) == 0:
        print("Nessun budget definito.")
        return

    for riga in righe:
        mese = riga[0]
        categoria = riga[1]
        budget = riga[2]
        speso = riga[3]
        # senza spese la somma e' NULL, quindi la porto a zero
        if speso is None:
            speso = 0

        if speso > budget:
            stato = "SUPERAMENTO BUDGET"
        else:
            stato = "NEI LIMITI"

        print(f"Mese: {mese}")
        print(f"Categoria: {categoria}")
        print(f"Budget: {budget:.2f}")
        print(f"Speso: {speso:.2f}")
        print(f"Stato: {stato}")
        print()


def report_elenco_spese(conn):
    righe = conn.execute(
        """
        SELECT s.data, c.nome, s.importo, s.descrizione
        FROM spese AS s
        JOIN categorie AS c ON c.id = s.categoria_id
        ORDER BY s.data
        """
    ).fetchall()

    print()
    if len(righe) == 0:
        print("Nessuna spesa registrata.")
        return

    print(f"{'Data':<12}{'Categoria':<18}{'Importo':>10}  Descrizione")
    print("-" * 62)
    for riga in righe:
        data = riga[0]
        categoria = riga[1]
        importo = riga[2]
        descrizione = riga[3]
        if descrizione is None:
            descrizione = ""
        print(f"{data:<12}{categoria:<18}{importo:>10.2f}  {descrizione}")


def menu_report(conn):
    while True:
        print()
        print("-------------------------")
        print(" REPORT")
        print("-------------------------")
        print("1. Totale spese per categoria")
        print("2. Spese mensili vs budget")
        print("3. Elenco completo delle spese ordinate per data")
        print("4. Ritorna al menu principale")
        print("-------------------------")
        scelta = leggi_testo("Inserisci la tua scelta: ")

        match scelta:
            case "1":
                report_totale_per_categoria(conn)
            case "2":
                report_spese_vs_budget(conn)
            case "3":
                report_elenco_spese(conn)
            case "4":
                return
            case _:
                print("Scelta non valida. Riprovare.")


# MENU PRINCIPALE

def menu_principale(conn):
    while True:
        print()
        print("-------------------------")
        print(" SISTEMA SPESE PERSONALI")
        print("-------------------------")
        print("1. Gestione Categorie")
        print("2. Inserisci Spesa")
        print("3. Definisci Budget Mensile")
        print("4. Visualizza Report")
        print("5. Esci")
        print("-------------------------")
        scelta = leggi_testo("Inserisci la tua scelta: ")

        try:
            match scelta:
                case "1":
                    gestione_categorie(conn)
                case "2":
                    inserisci_spesa(conn)
                case "3":
                    definisci_budget(conn)
                case "4":
                    menu_report(conn)
                case "5":
                    print("Arrivederci!")
                    return
                case _:
                    print("Scelta non valida. Riprovare.")
        except sqlite3.Error as errore:
            # se il database rifiuta i dati annullo l'operazione
            conn.rollback()
            print(f"Errore del database: {errore}")


print("Benvenuto nel Sistema di Gestione delle Spese Personali!")
conn = apri_database()
menu_principale(conn)
conn.close()
