# Sistema Spese Personali

Programma da console per registrare le spese personali, organizzarle per
categoria, impostare un budget mensile e vedere dei report riepilogativi.

- Linguaggio: Python
- Database: SQLite

## Requisiti

- Python 3.10 o superiore (il menu usa `match` / `case`)
- Nessuna libreria da installare. Il programma usa solo moduli della libreria
  standard di Python:
  - `sqlite3` per il database
  - `datetime` per controllare date e mesi
  - `pathlib` per i percorsi dei file

## Come avviare il programma

Non serve compilare. Aprire un terminale nella cartella principale del progetto
ed eseguire:

```
python src/main.py
```

Su Linux e macOS il comando è `python3 src/main.py`.

Al primo avvio il programma crea il file `spese.db` eseguendo lo script
`sql/database.sql`, che contiene le tabelle e alcuni dati di esempio.
Per ripartire dai dati iniziali basta cancellare `spese.db` e riavviare.

## Contenuto del repository

```
sistemaspesepersonali/
├── src/
│   └── main.py          programma
├── sql/
│   └── database.sql     tabelle, vincoli e dati di esempio
├── demo/
│   └── demo_video.mp4   video dimostrativo
└── README.md
```

## Funzioni del menu

1. Gestione Categorie: aggiunge una nuova categoria di spesa
2. Inserisci Spesa: registra data, importo, categoria e descrizione facoltativa
3. Definisci Budget Mensile: imposta o aggiorna il limite di una categoria per un mese
4. Visualizza Report:
   - totale delle spese per categoria
   - spese mensili confrontate con il budget
   - elenco completo delle spese ordinate per data
5. Esci

## Demo

Il video che mostra il funzionamento si trova in `demo/demo_video.mp4`.
