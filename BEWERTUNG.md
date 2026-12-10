# Selbsteinschätzung – CDS212 Notenverwaltung

| Kriterium | max | Selbsteinschätzung | Beleg (Datei, Link, Commit) |
|---|---:|---:|---|
| Git und Arbeitsweise | 12 | 10 | Die Änderungen sind über mehrere Wochen auf Feature-Branches entstanden. Die Commit-Titel kennzeichnen Features und Korrekturen. [Gemergte PRs](https://github.com/Philip123216/cds212-notenverwaltung/pulls?q=is%3Apr+is%3Amerged), [Arbeitsweise](CONTRIBUTING.md). Die Begründung im Beschreibungstext von PR #9 fällt knapp aus. |
| Containerisierung | 12 | 12 | Das [Dockerfile](Dockerfile) baut das Image in mehreren Stufen und startet die App als Non-Root-Benutzer. [Docker Compose](docker-compose.yml) verbindet App und PostgreSQL, prüft die Datenbank per Healthcheck und speichert die Noten in einem benannten Volume. Die Persistenz wurde lokal durch erneutes Abrufen der Noten nach dem Neustart geprüft. |
| CI-Pipeline | 14 | 12 | Der [CI-Workflow](.github/workflows/ci.yml) umfasst Ruff, eine Testmatrix, ein Coverage-Gate von 80 % und den Image-Build. [PR #9](https://github.com/Philip123216/cds212-notenverwaltung/pull/9) zeigt fehlgeschlagene Checks und nach der Korrektur vier bestandene Checks. Ein expliziter Nachweis der Merge-Sperre bei rotem Check steht aus. |
| CD und Deployment | 12 | 9 | [Render-Konfiguration](render.yaml) mit Docker und Healthcheck auf `/health`. Render hat den Merge von [PR #9](https://github.com/Philip123216/cds212-notenverwaltung/pull/9) automatisch deployt. Der Rollback ist im [Runbook](DEPLOYMENT.md) beschrieben. Der Praxistest steht noch aus. |
| Infrastructure as Code | 10 | 7 | Die [Terraform-Konfiguration](terraform/) beschreibt lokale Docker-Infrastruktur mit Variablen und Outputs. Die [Git-Ausschlüsse](.gitignore) schützen den lokalen State vor dem Einchecken. Als zusätzlicher Nachweis fehlt ein zweiter Plan ohne Änderungen für die Notenverwaltung. |
| Kubernetes | 14 | 10 | Die [Manifeste](k8s/) definieren zwei Replikate, getrennte Probes auf `/health` und `/ready` sowie einen Service von Port 80 auf 8000. Ein durchgängiger Erreichbarkeitstest während eines Rolling Updates der Notenverwaltung ist noch zu dokumentieren. |
| Monitoring und Sicherheit | 14 | 12 | Prometheus zeigte `notenverwaltung (1/1 up)`. Grafana zeigte Request-Rate und p95-Latenz. [Monitoring-Konfiguration mit Alert-Regeln](monitoring/), [Monitoring-Dokumentation](MONITORING.md), [Trivy-Lauf und Korrektur in PR #9](https://github.com/Philip123216/cds212-notenverwaltung/pull/9). Die lokale Monitoring-Compose-Datei enthält ein festes Demo-Datenbankpasswort. |
| Dokumentation | 12 | 9 | [README](README.md), [C4-Kontext- und Containerdiagramm](docs/architektur.md), [Deployment-Runbook](DEPLOYMENT.md), [Monitoring-Anleitung](MONITORING.md) und zwei ADRs zu [PostgreSQL](docs/adr/0001-postgresql.md) und [Liveness/Readiness](docs/adr/0002-liveness-readiness.md) liegen vor. Ein Durchlauf der Anleitung durch eine andere Person ist noch offen. |
| **Summe** | **100** | **81** | **Rechnerische Projektnote 5.1** |

## Einsatz von KI-Werkzeugen

Ich habe Gemini (Google AI Studio) und ChatGPT für Erklärungen, Code- und Konfigurationsvorschläge, Fehlersuche sowie zum Formulieren der Projektdokumentation und dieser Selbsteinschätzung genutzt. Die lokalen Befehle, Tests, Deployments und Git-Schritte habe ich selbst ausgeführt.
