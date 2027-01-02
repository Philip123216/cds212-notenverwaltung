# Selbsteinschätzung – CDS212 Notenverwaltung

Grundlage sind die [CI nach PR #20](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/52941137775) und die [ergänzenden Prüfungen](docs/abnahme.md#betriebscheck). Das [Abnahmeprotokoll](docs/abnahme.md) enthält die Messwerte, die Testbedingungen und die Grenzen der Nachweise.

| Kriterium | max | Selbsteinschätzung | Beleg (Datei, Link, Commit) |
|---|---:|---:|---|
| Git und Arbeitsweise | 12 | 10 | [GitHub Flow und Selbstprüfung](CONTRIBUTING.md), bis PR #20 insgesamt 20 gemergte PRs von September bis Dezember. [Beispiele und Branchschutz](docs/abnahme.md#git-und-merge-sperre). Die ersten drei PRs gingen der CI voraus. PR #10 bündelte mehrere Themen. |
| Containerisierung | 12 | 12 | [Mehrstufiges Image](Dockerfile) mit schlanker Laufzeit und `appuser`. [Compose](docker-compose.yml) startet die App nach dem PostgreSQL-Healthcheck. [Persistenztest](docs/abnahme.md#docker-und-postgresql) mit zwei Gunicorn-Workern, neu erstellten Containern und demselben Volume. |
| CI-Pipeline | 14 | 14 | [Workflow](.github/workflows/ci.yml) mit Ruff, pip-Cache, paralleler Testmatrix, [80-%-Grenze](pyproject.toml), Build und Smoke-Test. [PR #15](https://github.com/Philip123216/cds212-notenverwaltung/pull/15) zeigt einen absichtlich vorangestellten Regressionstest. [Merge gesperrt und Fehler korrigiert](docs/abnahme.md#git-und-merge-sperre). Ergänzter PostgreSQL-Integrationstest für konkurrierende Initialisierung und gemeinsamen Datenbestand. |
| CD und Deployment | 12 | 12 | [Render-Export](render.yaml), [öffentlicher Healthcheck](https://cds212-notenverwaltung.onrender.com/health) und [Runbook](DEPLOYMENT.md). [Praxistest](docs/abnahme.md#render-rollback) mit Auto-Deploy, Rollback und Rückkehr zu `350d9e0`. [Auto-Deploy nach erfolgreicher CI](docs/abnahme.md#cd-gate-und-secret-scan-am-31-dezember-2026). |
| Infrastructure as Code | 10 | 10 | [Terraform](terraform/) verwaltet vier Docker-Ressourcen mit fünf beschriebenen Variablen und zwei Outputs. [Testlauf](docs/abnahme.md#terraform) mit unverändertem zweitem Plan und anschliessendem Abbau. |
| Kubernetes | 14 | 14 | [Deployment](k8s/deployment.yaml) mit zwei Replikaten, getrennten Probes und Ressourcenlimits. [Erststart im leeren Cluster](docs/abnahme.md#erststart-mit-kind) und [Rolling Update](docs/abnahme.md#rolling-update-im-kind-cluster) mit 90 erfolgreichen Abfragen. |
| Monitoring und Sicherheit | 14 | 13,5 | [Vier Grafana-Panels und drei Alarmregeln](MONITORING.md), [Trivy-Bericht](docs/abnahme.md#trivy) und [lokale Zugangsdaten](docs/abnahme.md#zugangsdaten). [Alarmtests und Ausfalltest](docs/abnahme.md#alarmtests-am-31-dezember-2026) erfolgreich. Gitleaks fand am 31.12.2026 keine Secrets und ist als verpflichtender CI-Schritt integriert. Frühere Commits enthalten weiterhin lokale Demo-Passwörter. |
| Dokumentation | 12 | 10 | [Schnellstart](README.md), [C4-Kontext und Container](docs/architektur.md), [Betrieb](docs/lokal.md), [Runbook](DEPLOYMENT.md), [Monitoring](MONITORING.md) und [zwei ADRs](docs/adr/). Der Schnellstart im frischen Klon gelang. Ein unabhängiger Durchlauf durch eine kursfremde Person ist bisher nicht belegt. |
| **Summe** | **100** | **95,5** | **Rechnerische Projektnote 5,8** (5 × 95,5 / 100 + 1 = 5,775) |

## Kursquellen und eigene Anpassungen

Als fachliche Vorlagen dienen die folgenden Stellen im FHGR-Kursrepository `cds-devops` für CDS212 (HS26).

- `beispiel-app/` zeigt die Trennung von Flask-App, Repository und Betriebsendpunkten. In der Notenverwaltung betreffen Datenmodell, Validierung und ECTS-gewichteter Durchschnitt die eigenen Noteneinträge.
- `woche-05-continuous-integration/code/ci-mit-lint-gate.yml` dient als Referenz für Ruff und Tests. Der Projektworkflow prüft das Image der Notenverwaltung mit Trivy und einem HTTP-Smoke-Test.
- `woche-08-kubernetes/code/k8s/deployment.yaml` und `woche-09-monitoring-devsecops/code/docker-compose.observability.yml` sind Vorlagen für Deployment und Monitoring. Namespace, Image, Service, Metrik und Dashboard sind auf die Notenverwaltung abgestimmt.
- Die Gliederung der ADRs und das Bewertungsraster folgen `woche-10-abschlussprojekt/code/projekt-vorlage/` und `woche-10-abschlussprojekt/docs/03-bewertungsschema.md`.

## Einsatz von KI-Werkzeugen

Ich habe Gemini (Google AI Studio) und ChatGPT für Erklärungen, Code- und Konfigurationsvorschläge, Fehlersuche und Formulierungen genutzt. ChatGPT mit Codex hat zusätzlich den Projektstand geprüft, Tests in einer isolierten Kopie ausgeführt und Änderungen an der Konfiguration, den Regressionstest samt Korrektur, Tests für die Betriebsendpunkte, Shell-Skripte, PR-Texte und diese Selbsteinschätzung vorbereitet. Für die abschliessende Dokumentation hat Codex die Messwerte ausgewertet und den Rückblick aus dem dokumentierten Projektverlauf formuliert. Die Skripte habe ich lokal ausgeführt. Die Deployments und den Rollback habe ich im Render-Dashboard kontrolliert.
