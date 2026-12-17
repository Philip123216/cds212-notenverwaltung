# Abnahme der Notenverwaltung

Die folgenden Ergebnisse fassen die damaligen Prüfungen zusammen. Befehle zur Wiederholung stehen in der [lokalen Anleitung](lokal.md) und im [Runbook](../DEPLOYMENT.md).

## CI und Image-Scan

- [PR #4](https://github.com/Philip123216/cds212-notenverwaltung/pull/4) zeigt einen [Formatfehler](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/39927253281) und die [erfolgreiche Korrektur](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/39927688193). Daraus allein lässt sich keine absichtlich ausgelöste Merge-Sperre ableiten.
- In [PR #9](https://github.com/Philip123216/cds212-notenverwaltung/pull/9) stoppte Trivy den [Image-Build](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/43407053825/job/131823972862) wegen zweier HIGH-Befunde in `zlib1g`. Nach dem [Update der Systempakete](https://github.com/Philip123216/cds212-notenverwaltung/commit/88cbdd7e4b7e4e0dcaef638f3adfc1a1f786482f) bestanden [Scan und Smoke-Test](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/43407806083).
- Der [main-Lauf zu b63fbc1](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/48957125361) bestand alle vier Jobs. Die Testmatrix mit Python 3.11 und 3.12 meldete jeweils 16 bestandene Tests und 80,65 % Abdeckung bei einer Mindestanforderung von 80 %.

## Lokale Prüfungen vom 10. Dezember 2026

### Terraform

Unter WSL liefen `init` und `validate` mit dem Docker-Provider 3.9.0 erfolgreich. `apply` legte vier Ressourcen an. Der Container `notenverwaltung-app` antwortete auf Port 8000 unter `/health` mit HTTP 200 und Version `1.0.0-tf`. Der zweite Plan meldete `No changes. Your infrastructure matches the configuration.` Anschliessend meldete `destroy` vier abgebaute Ressourcen.

### Rolling Update im kind-Cluster

Im Kontext `kind-notenverwaltung` waren zwei Pods mit je `1/1 Running` und null Neustarts bereit. Der Service lieferte auf `/health` und `/ready` jeweils HTTP 200.

Ein temporärer Pod rief `http://notenverwaltung/health` 90-mal mit jeweils einer Sekunde Pause und zwei Sekunden Timeout auf. Währenddessen änderte `kubectl set env deployment/notenverwaltung APP_VERSION=1.0.0-rollout-test` die Pod-Vorlage im Namespace `notenverwaltung`. Der Test verwendete dasselbe Image mit verändertem Versionswert.

Die Antworten wechselten von `1.0.0` über beide Versionen zu `1.0.0-rollout-test`. Bei 90 Abfragen gab es 0 Fehler. Das belegt Erreichbarkeit zu den Messzeitpunkten. Nach dem Test wurde die Überschreibung mit `APP_VERSION-` entfernt. Beide Rollouts wurden erfolgreich abgeschlossen.

### Monitoring

Prometheus zeigte das Ziel der Notenverwaltung als UP. Unter Verkehr zeigte Grafana die Request-Rate, eine p95-Latenz von ungefähr 5 ms und 0 % HTTP-5xx-Antworten. Der Versionswert liess sich über `/health` prüfen. Das zusätzliche Versionspanel war bei dieser Kontrolle leer.

## Render und Schnellstart

Am 12. Dezember 2026 zeigte Render für den Merge von [PR #10](https://github.com/Philip123216/cds212-notenverwaltung/pull/10) den Commit `e7fe28d` mit Auslöser Auto-Deploy und Status Live. Der [öffentliche Healthcheck](https://cds212-notenverwaltung.onrender.com/health) lieferte HTTP 200, Status `ok` und Version `1.0.0`. Dieselbe Versionsnummer kann mehrere Deployments bezeichnen.

[PR #11](https://github.com/Philip123216/cds212-notenverwaltung/pull/11) dokumentiert den eigenen Start aus einem frischen HTTPS-Klon mit erfolgreichen Aufrufen von `/health` und `/ready`.
