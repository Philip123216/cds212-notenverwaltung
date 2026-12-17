# Selbsteinschätzung – CDS212 Notenverwaltung

| Kriterium | max | Selbsteinschätzung | Beleg (Datei, Link, Commit) |
|---|---:|---:|---|
| Git und Arbeitsweise | 12 | 10 | [Mindestens fünf gemergte PRs](https://github.com/Philip123216/cds212-notenverwaltung/pulls?q=is%3Apr+is%3Amerged) mit grüner CI, darunter #4 und #6 bis #9. Branch Protection auf `main` und Dozentenzugriff bestätigt. [Arbeitsweise und Selbstprüfung](CONTRIBUTING.md). PR #4 bis #9 dokumentieren Änderung, Begründung und Selbstprüfung. |
| Containerisierung | 12 | 12 | Das [Dockerfile](Dockerfile) baut das Image in mehreren Stufen und startet die App als Non-Root-Benutzer. [Docker Compose](docker-compose.yml) verbindet App und PostgreSQL, prüft die Datenbank per Healthcheck und speichert die Noten in einem benannten Volume. Die Persistenz wurde lokal durch erneutes Abrufen der Noten nach dem Neustart geprüft. |
| CI-Pipeline | 14 | 12 | [Workflow](.github/workflows/ci.yml) mit Ruff, Testmatrix, 80-%-Coverage-Gate und Image-Build. [Roter Ruff-Lauf](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/39927253281) und [grüner Lauf nach der Korrektur](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/39927688193). Ruff und Python 3.12 sind Pflichtchecks auf `main`. |
| CD und Deployment | 12 | 9 | [Render-Konfiguration](render.yaml), [öffentlicher Healthcheck mit HTTP 200](https://cds212-notenverwaltung.onrender.com/health) und Auto-Deploy nach [PR #9](https://github.com/Philip123216/cds212-notenverwaltung/pull/9). Rollback ist im [Runbook](DEPLOYMENT.md) beschrieben. Der Praxistest steht aus. |
| Infrastructure as Code | 10 | 10 | [Terraform-Konfiguration](terraform/) mit Variablen und Outputs. `init`, `validate`, `apply` und `destroy` erfolgreich. `/health` lieferte HTTP 200 mit `1.0.0-tf`. Der zweite Plan meldete `No changes`. |
| Kubernetes | 14 | 14 | [Manifeste](k8s/) mit zwei Replikaten, Ressourcenlimits und getrennten Probes. Beide Pods `1/1 Ready`, `/health` und `/ready` über den Service mit HTTP 200. Beim Rolling Update gab es 0 fehlgeschlagene Anfragen in 90 Abfragen. |
| Monitoring und Sicherheit | 14 | 12 | Prometheus-Target `UP`. Grafana zeigte Request-Rate, p95-Latenz und 0 % 5xx-Fehlerrate bei laufendem Verkehr. [Metriken, Alarme und Trivy-Schwellwert](MONITORING.md), [grüner Trivy-Lauf](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/43407806083). Die geprüften Treffer in der Git-Historie enthalten Variablenverweise und lokale Demo-Werte. |
| Dokumentation | 12 | 10 | [README](README.md), [C4-Diagramme](docs/architektur.md), [Runbook](DEPLOYMENT.md), [Monitoring-Anleitung](MONITORING.md) und [zwei ADRs nach Kursvorlage](docs/adr/). Schnellstart im frischen Klon erfolgreich. Der Durchlauf durch eine kursfremde Person steht aus. |
| **Summe** | **100** | **89** | **Rechnerische Projektnote 5.5** |

Die [Abnahmeprotokolle](docs/abnahme.md) ergänzen die Belege zu CI, Deployment, Terraform, Kubernetes und Monitoring.

## Einsatz von KI-Werkzeugen

Ich habe Gemini (Google AI Studio) und ChatGPT für Erklärungen, Code- und Konfigurationsvorschläge, Fehlersuche sowie zum Formulieren der Projektdokumentation und dieser Selbsteinschätzung genutzt. Die im Abnahmeprotokoll beschriebenen lokalen Betriebsprüfungen habe ich selbst ausgeführt. ChatGPT (Codex) hat zusätzlich den Projektstand geprüft, Tests in einer isolierten Kopie ausgeführt und die Dokumentationsänderungen samt Skript für den Pull Request vorbereitet.
