![CI](https://github.com/Philip123216/cds212-notenverwaltung/actions/workflows/ci.yml/badge.svg)

# Notenverwaltung (Grades Tracker)

REST-API zur Erfassung von Studienleistungen, Noten und ECTS-Punkten mit automatisierter Berechnung des Notendurchschnitts (GPA). Entwickelt als Semesterprojekt im Modul **CDS212 (DevOps)** an der FHGR.

Das Projekt zeigt, wie eine Änderung vom Pull Request über die CI bis zum überwachten Betrieb gelangt. Die API hat keine Benutzertrennung. Bitte ausschliesslich fiktive Noten verwenden.

[Öffentliche Demo auf Render prüfen](https://cds212-notenverwaltung.onrender.com/health) · [Abnahmeprotokoll](docs/abnahme.md)

## Schnellstart unter Linux oder WSL

Für einen ersten Test ist kein Docker nötig. Wer die Noten über Neustarts hinweg behalten möchte, kann direkt [mit Docker Compose starten](#start-mit-postgresql). Beide Varianten brauchen Port 8000.

### Ohne Datenbank

Voraussetzungen sind Git, Python 3.12 mit venv, make, curl und ein freier Port 8000. Ohne `DATABASE_URL` bleiben die Daten nur bis zum Neustart im Arbeitsspeicher.

```bash
git clone https://github.com/Philip123216/cds212-notenverwaltung.git
cd cds212-notenverwaltung
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
DATABASE_URL= DEBUG_METRICS=1 make run
```

In einem zweiten Terminal prüfen. Die ersten beiden Aufrufe liefern HTTP 200 mit `ok` und `ready`. Der dritte zeigt die Versionsmetrik.

```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
curl -fsS http://127.0.0.1:8000/metrics | grep notenverwaltung_info
```

Die leere `DATABASE_URL` gilt nur für diesen Start und verhindert den Zugriff auf eine bereits konfigurierte Datenbank. `DEBUG_METRICS=1` aktiviert die Metriken beim automatischen Neuladen im Flask-Entwicklungsserver. Mit Strg+C stoppen. In der aktivierten Umgebung prüfen `make lint` und `make cov` den Stil und die Testabdeckung (mindestens 80 %).

### Start mit PostgreSQL

Für einen **frischen Klon mit neuen Volumes** werden Git, Bash, OpenSSL, Docker mit Compose ab v2 und curl ab 7.71 benötigt. Bei bestehenden Volumes zuerst die [Hinweise zu den Zugangsdaten](docs/lokal.md) lesen. Falls das Repository bereits geklont ist, im Projektverzeichnis mit `bash scripts/init-env.sh` beginnen. Den Entwicklungsserver vorher stoppen.

```bash
git clone https://github.com/Philip123216/cds212-notenverwaltung.git
cd cds212-notenverwaltung
bash scripts/init-env.sh
docker compose config --quiet
docker compose up -d --build
curl --retry 15 --retry-delay 2 --retry-all-errors -fsS http://127.0.0.1:8000/ready
```

Erwartet wird `{"status":"ready"}`. Das Skript legt lokale Passwörter in `.env` an. Diese Datei privat halten. [Eine Testnote anlegen und die Persistenz prüfen](docs/lokal.md#standard-stack-starten). Zum Beenden `docker compose down` ohne `-v` verwenden. So bleibt das Datenvolume erhalten.

## Endpunkte

| Methode | Pfad | Beschreibung |
|---|---|---|
| `GET` | `/health` | Liveness-Probe (ohne Datenbank) |
| `GET` | `/ready` | Readiness-Probe (prüft den konfigurierten Speicher) |
| `GET` | `/metrics` | Prometheus-Metriken |
| `GET` | `/api/grades` | Alle Noteneinträge abrufen |
| `GET` | `/api/grades/<id>` | Einzelne Note abrufen |
| `POST` | `/api/grades` | Neue Note erfassen (`course`, `grade`, `ects`) |
| `GET` | `/api/grades/gpa` | Gewichteten Gesamtschnitt berechnen |
| `DELETE` | `/api/grades/<id>` | Noteneintrag löschen |

## Entwicklung und Betrieb

Änderungen gehen über kurze Branches und Pull Requests nach `main`. Vor dem Merge den Diff prüfen, die Selbstprüfung im PR festhalten und alle vier Pflichtchecks abwarten. [Konfigurationsvariablen](DEPLOYMENT.md#c-konfigurationsvariablen-12-factor-iii) und [lokale Passwörter](docs/lokal.md#zugangsdaten-für-beide-compose-varianten) sind separat dokumentiert.

Die folgenden Anleitungen starten jeweils im Projektverzeichnis. Flask, beide Compose-Varianten und Terraform belegen standardmässig denselben Host-Port 8000. Jeweils nur eine davon starten.

- [Docker Compose mit PostgreSQL, Terraform und kind](docs/lokal.md)
- [Render, Konfiguration, Rollback und Störungen](DEPLOYMENT.md)
- [Prometheus, Grafana, Alarme und Trivy](MONITORING.md)
- [GitHub Flow und Selbstprüfung](CONTRIBUTING.md)
- [Architekturübersicht](docs/architektur.md)
- [Architekturentscheidungen](docs/adr/)
- [Selbsteinschätzung](BEWERTUNG.md)
- [Render-Konfiguration](render.yaml)

## Rückblick

Aufwendig war die Fehlersuche beim ersten Start mit PostgreSQL. Die CI war grün, aber mit einem leeren Volume versuchten beide Gunicorn-Worker gleichzeitig, die Tabelle anzulegen. Beim nächsten Projekt würde ich den Start mit leerer Datenbank und mehreren Workern von Anfang an in der CI testen.
