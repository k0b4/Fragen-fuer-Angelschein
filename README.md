# Fragen für Angelschein

Eigenständiges Projekt zur Verwaltung von Angelschein-Fragen mit:

- XLSX-Import in eine Datenbank
- Weboberfläche zum Bearbeiten einzelner Fragen
- automatischer Test-Generierung (30 Fragen)
- automatischer Lösungsausgabe
- Docker-basierter Ausführung

## Anforderungen

- 6 Fachgebiete
- Pro Test genau 30 Fragen
- Pro Fachgebiet genau 5 Fragen
- Hohe Abwechslung durch gewichtete Auswahl (weniger genutzte Fragen werden bevorzugt)

## XLSX-Format

Die erste Zeile muss Header enthalten.

Pflichtspalten:

- `fachgebiet` (1-6)
- `frage`
- `option_a`
- `option_b`
- `option_c`
- `option_d`
- `richtige_option` (A/B/C/D)

Optionale Spalte:

- `erklaerung`

## Start mit Docker

```bash
docker compose up --build
```

Danach im Browser öffnen:

- http://localhost:8080

## Nutzung

1. XLSX-Datei hochladen
2. Fragen filtern/suchen
3. Frage auswählen und bearbeiten
4. Test erzeugen (30 Fragen)
5. Lösung direkt darunter einsehen

## Lokaler Start ohne Docker

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Neues GitHub-Repository erstellen

Im Projektordner `angelschein-quiz`:

```bash
git init
git add .
git commit -m "Initial commit: Angelschein Fragenprojekt"
```

Dann Repository auf GitHub anlegen und Remote setzen:

```bash
git remote add origin <DEIN_GITHUB_REPO_URL>
git branch -M main
git push -u origin main
```
