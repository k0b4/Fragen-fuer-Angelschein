# Fragen für Angelschein

Webanwendung zur Verwaltung von Angelschein-Fragen mit XLSX-Import, Bearbeitung im Browser und automatischer Testgenerierung.

## Funktionen

- XLSX-Import in die Datenbank
- Fragenliste mit Filter (`fachgebiet`) und Suche
- Bearbeiten einzelner Fragen
- Testgenerierung mit genau 30 Fragen
- Lösungsausgabe zum erzeugten Test

## Testlogik

- 6 Fachgebiete
- genau 5 Fragen pro Fachgebiet
- insgesamt 30 Fragen pro Test

## Voraussetzungen

- Docker Desktop **oder** Python 3.12+
- Port `8080` frei (bei Docker)

## XLSX-Format

Die erste Zeile muss Header enthalten.

Pflichtspalten:

- `Fachgebiet` (Werte 1-6)
- `Frage`
- `Option_A`
- `Option_B`
- `Option_C`
- `Loesung` (z. B. `A`, `B`, `C`, `1`, `2`, `3` oder der genaue Optionstext)

Zusätzlich unterstützte Spalten:

- `ID` (wird ignoriert)
- `Option_D` (optional)
- `Erklaerung` / `Erklärung` (optional)

Hinweis: Der Importer akzeptiert auch alternative Header-Schreibweisen wie `fachgebiet`, `option_a` oder `richtige_option`.

## Start mit Docker (empfohlen)

Im Projektordner ausführen:

```bash
docker compose up --build
```

Dann öffnen:

- http://localhost:8080

Die Datenbank liegt in `data/angelschein.db` und bleibt durch das gemountete Volume erhalten.

## Lokaler Start ohne Docker

Im Projektordner ausführen:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Dann öffnen:

- http://127.0.0.1:8000

## Nutzung Schritt für Schritt

1. **XLSX importieren**
	- Im Bereich **XLSX Import** Datei auswählen
	- Optional **Vorhandene Fragen ersetzen** aktivieren
	- Auf **Import starten** klicken

2. **Fragen anzeigen/filtern**
	- Fachgebiet auswählen und/oder Suchbegriff eingeben
	- Auf **Laden** klicken

3. **Frage bearbeiten**
	- In der Tabelle bei einer Frage auf **Bearbeiten** klicken
	- Felder anpassen und mit **Speichern** übernehmen

4. **Test erzeugen**
	- Auf **Neuen Test erzeugen** klicken
	- Der Test wird direkt darunter angezeigt

5. **Lösungen einsehen**
	- Die zugehörigen richtigen Optionen erscheinen automatisch im Lösungsbereich

## API-Übersicht (optional)

- `POST /api/import/xlsx` – XLSX importieren
- `GET /api/questions` – Fragenliste (optional mit `fachgebiet`, `search`)
- `PUT /api/questions/{question_id}` – Frage aktualisieren
- `POST /api/tests/generate` – neuen Test erzeugen
- `GET /api/tests/{test_id}/solution` – Lösungen zu einem Test

## Häufige Fehler

- **"Bitte eine XLSX-Datei hochladen."**
  - Es wurde keine `.xlsx`-Datei ausgewählt.

- **"Test konnte nicht erstellt werden" / Validierungsfehler**
  - Es sind noch nicht genug Fragen in allen 6 Fachgebieten vorhanden.
