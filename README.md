![CI](https://github.com/Philip123216/cds212-notenverwaltung/actions/workflows/ci.yml/badge.svg)

# Notenverwaltung (Grades Tracker)

REST-API zur Erfassung von Studienleistungen, Noten und ECTS-Punkten mit automatisierter Berechnung des Notendurchschnitts (GPA). Entwickelt als Semesterprojekt im Modul **CDS212 (DevOps)** an der FHGR.

Das Projekt zeigt, wie eine Änderung vom Pull Request über die CI bis zum überwachten Betrieb gelangt. Die API hat keine Benutzertrennung. Bitte ausschliesslich fiktive Noten verwenden.

[Öffentliche Demo auf Render prüfen](https://cds212-notenverwaltung.onrender.com/health) · [Abnahmeprotokoll](docs/abnahme.md)

## Schnellstart unter Linux oder WSL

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

## Betrieb und Dokumentation

Die folgenden Anleitungen starten jeweils im Projektverzeichnis. Flask, beide Compose-Varianten und Terraform belegen standardmässig denselben Host-Port 8000. Jeweils nur eine davon starten.

- [Docker Compose mit PostgreSQL, Terraform und kind](docs/lokal.md)
- [Render, Konfiguration, Rollback und Störungen](DEPLOYMENT.md)
- [Prometheus, Grafana, Alarme und Trivy](MONITORING.md)
- [GitHub Flow und Selbstprüfung](CONTRIBUTING.md)
- [Architekturübersicht](docs/architektur.md)
- [Architekturentscheidungen](docs/adr/)
- [Selbsteinschätzung](BEWERTUNG.md)
- [Render-Konfiguration](render.yaml)
