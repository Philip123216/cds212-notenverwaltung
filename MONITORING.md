# Monitoring & DevSecOps – Notenverwaltung

Dieses Dokument beschreibt die Überwachung (Metriken, Dashboards, SLOs, Alarmierung) sowie das automatisierte Sicherheits-Scanning (DevSecOps) für die **Notenverwaltung**.

---

## Lokaler Start

Den normalen Compose-Stack und den Flask-Entwicklungsserver vorher stoppen. Docker Compose ab v2 benötigt freie Ports 8000, 9090 und 3000. Die Ports sind an 127.0.0.1 gebunden. Nur fiktive Daten verwenden. Zuerst die [lokalen Zugangsdaten einrichten](docs/lokal.md). Bei bestehenden Volumes vor dem Start die dort beschriebenen Hinweise beachten.

```bash
docker compose --env-file .env -f monitoring/docker-compose.monitoring.yml config --quiet
docker compose --env-file .env -f monitoring/docker-compose.monitoring.yml up -d --build
docker compose --env-file .env -f monitoring/docker-compose.monitoring.yml ps
curl --retry 10 --retry-all-errors --retry-delay 2 -fsS http://127.0.0.1:8000/ready
for i in {1..30}; do
  curl -fsS http://127.0.0.1:8000/health >/dev/null
  sleep 2
done
```

Nach mindestens zwei Scrape-Intervallen in [Prometheus](http://localhost:9090/targets) den Job `notenverwaltung` prüfen. In [Grafana](http://localhost:3000/d/notenverwaltung-overview/) mit dem lokalen Admin-Konto anmelden. Der Benutzer ist `admin`, das Initialpasswort steht unter `GF_SECURITY_ADMIN_PASSWORD` in der lokalen `.env`. Bei einem bestehenden Volume gilt das dort bereits gesetzte Passwort. Die letzten fünf Minuten anzeigen. Die Request-Rate sollte sich ändern, die Fehlerrate darf bei 0 % bleiben. [Dashboard mit Testverkehr vom 17. Dezember](docs/nachweise/dashboard.png). Bei ausbleibendem Verkehr ist der Quotient nicht definiert. Das Versionspanel zeigt das Label `version` der aktuellen Messung als Namen an. Zum Vergleich die Version von `/health` abrufen.

[Prometheus zeigt die Alarmzustände](http://localhost:9090/alerts). Ein externer Versand ist nicht eingerichtet. Mit `docker compose --env-file .env -f monitoring/docker-compose.monitoring.yml stop` die Dienste stoppen.

## 1. Was wird erhoben? (Metriken & Prometheus)

Die Anwendung exponiert unter `/metrics` Metriken im Prometheus-Format (via `prometheus-flask-exporter`). Prometheus arbeitet nach dem **Pull-Modell** und scrapt die Anwendung alle 15 Sekunden.

| Metrik | Typ | Bedeutung |
|---|---|---|
| `flask_http_request_total` | Counter | Anzahl aller HTTP-Anfragen nach Methode und Statuscode |
| `flask_http_request_duration_seconds` | Histogram | Antwortzeiten nach Pfad, Methode und Statuscode in Buckets (`le`) |
| `notenverwaltung_info` | Gauge | Aktuelle App-Version (`version`-Label) |

- **Scrape-Ziel:** `web:8000/metrics` (Konfiguration: [`monitoring/prometheus/prometheus.yml`](monitoring/prometheus/prometheus.yml))
- **Kontrolle:** Unter `http://localhost:9090/targets` muss der Job `notenverwaltung` auf **UP** stehen.

> **Datenschutz und Kardinalität** Die Anwendung setzt weder Kursnamen noch Noten als eigene Labels. Das Histogramm enthält konkrete Anfragepfade. IDs können viele Zeitreihen erzeugen. Keine personenbezogenen Angaben in URLs oder Testdaten verwenden. Bei wachsendem Verkehr nach Routenmuster gruppieren.

---

## 2. Grafana-Dashboard „Notenverwaltung Overview“

Das Dashboard ist vollständig als JSON versioniert unter [`monitoring/grafana/dashboards/notenverwaltung-overview.json`](monitoring/grafana/dashboards/notenverwaltung-overview.json) und wird automatisch provisioniert.

| Panel | PromQL-Abfrage | Betriebliche Frage & Normalbereich | Eingriffsschwelle |
|---|---|---|---|
| **Request-Rate** | `sum(rate(flask_http_request_total[5m]))` | Wie hoch ist der Traffic (req/s)? Normal: je nach Nutzung $> 0$ req/s | Plötzlicher Abfall auf `0` oder extremer Spike (DoS/Last) |
| **Fehlerrate 5xx** | `(sum(rate(flask_http_request_total{status=~"5.."}[5m])) or vector(0)) / sum(rate(flask_http_request_total[5m]))` | Welcher Anteil der Requests scheitert serverseitig? Normal: `0 %` (`4xx` sind Client-Fehler und bewusst ausgeschlossen) | **`> 5 %`** über 5 Minuten |
| **p95-Latenz** | `histogram_quantile(0.95, sum by (le) (rate(flask_http_request_duration_seconds_bucket[5m])))` | Wie schnell sind 95 % der Antworten? Normal: `< 50 ms` | **`> 1.0 s`** über 5 Minuten |
| **App-Version** | `notenverwaltung_info{job="notenverwaltung"}` | Welche Version ist ausgerollt? Normal: aktive Release-Version (z. B. `1.0.0`) | Abweichung nach Rollout/Rollback prüfen |

---

## 3. Service Level Objectives (SLOs) & Error Budget

Die Zielwerte gelten für den lokalen Monitoring-Stack über 30 Tage. Sie sind Zielvorgaben. Ein durchgehender Messzeitraum ist bisher nicht belegt. Der lokale Stack sammelt nur während des Betriebs Daten und konfiguriert keine 30-tägige Aufbewahrung. Den Zeitraum erst mit ausreichend langer, durchgehender Aufzeichnung bewerten.

- **HTTP-Erfolgsrate** Mindestens 99,9 % der erfassten Antworten haben keinen 5xx-Status. Der Indikator ist der Anteil aller Antworten ohne 5xx an `flask_http_request_total`. Bei 10 000 Antworten sind 10 000 × (1 − 0,999) = 10 Serverfehler zulässig. Eingabefehler mit 4xx zählen dabei nicht als Serverfehler. Fehlgeschlagene Speicherungen fallen bei einer Notenverwaltung besonders ins Gewicht, einzelne vorübergehende Fehler bleiben im Lernbetrieb tolerierbar. Ein Ausfall ohne Antworten ist separat über `up` zu prüfen. Ein fehlgeschlagener Scrape kann auch an der Verbindung liegen.
- **Latenz** Mindestens 95 % der gemessenen Anfragen dauern unter 300 ms. Bei 10 000 Anfragen dürfen 10 000 × (1 − 0,95) = 500 Anfragen mindestens 300 ms dauern. Die kurzen Lese- und Schreibvorgänge sollen interaktiv bleiben, einzelne langsamere Datenbankzugriffe sind vertretbar. Das Histogramm `flask_http_request_duration_seconds_bucket` hat Grenzen bei 250 und 500 ms. Die Zunahme des Buckets `le="0.25"` geteilt durch die Zunahme von `flask_http_request_duration_seconds_count` ergibt bei vorhandenem Verkehr eine konservative Untergrenze für den schnellen Anteil. Ein Wert unter 95 % beweist deshalb allein noch keine Zielverletzung. Für eine direkte Auswertung bis einschliesslich 300 ms wäre ein zusätzlicher Bucket nötig.

Die kurzfristigen Alarmgrenzen in Abschnitt 4 dienen der Störungserkennung. Der Anteil der Fehler beschreibt keine erlaubte Ausfallzeit in Minuten.

---

## 4. Alarmierung & Schwellwerte

Alle Alarme in [`monitoring/prometheus/alert.rules.yml`](monitoring/prometheus/alert.rules.yml) sind **symptombasiert** (alarmiert wird auf Auswirkungen für Nutzer, nicht auf reine Ursachen wie CPU-Last):

| Alarm | Bedingung | `for` | Severity | Runbook-Skizze (Erste Massnahmen) |
|---|---|---|---|---|
| `NotenverwaltungDown` | `up{job="notenverwaltung"} == 0` | `1m` | `critical` | 1. Unter **Targets** den letzten Scrape-Fehler lesen.<br>2. Den Compose-Stack wie unten prüfen.<br>3. Nach der Korrektur `up = 1` und Alarmzustand kontrollieren. |
| `HighErrorRate` | 5xx-Anteil $> 0.05$ (5 %) | `5m` | `warning` | 1. Logs nach `ERROR` filtern<br>2. DB-Erreichbarkeit über `/ready` prüfen<br>3. Bei defektem Release: Rollback einleiten |
| `HighLatencyP95` | p95-Latenz $> 1\text{ s}$ | `5m` | `warning` | 1. Datenbank-Antwortzeiten prüfen<br>2. Traffic-Spitze im Request-Rate-Panel prüfen |

Die Down-Regel toleriert mit einer Minute mehrere fehlgeschlagene Scrapes im Abstand von 15 Sekunden. Eine einzelne Antwort mit 5xx hat bei wenig Verkehr ein hohes Gewicht. Deshalb muss der Anteil im gleitenden Fünf-Minuten-Fenster fünf Minuten lang über 5 % liegen. Auch die p95-Regel verlangt eine anhaltende Überschreitung. Eine Sekunde liegt deutlich über dem Latenzziel von 300 ms. Die Regel erkennt damit starke Verzögerungen, aber nicht jede Verfehlung des Ziels.

---

### Diagnose im lokalen Stack

```bash
docker compose --env-file .env -f monitoring/docker-compose.monitoring.yml ps
docker compose --env-file .env -f monitoring/docker-compose.monitoring.yml logs --tail=40 web prometheus
curl -i --max-time 5 http://127.0.0.1:8000/health
curl -i --max-time 5 http://127.0.0.1:8000/ready
```

Logs nur lokal ansehen. `up = 1` bedeutet, dass Prometheus die Metriken abrufen kann. Wenn gleichzeitig `/ready` mit 503 antwortet, die Datenbank und die Verbindung der App prüfen. Ein Neustart der App allein behebt den Datenbankausfall nicht. Auf Render und im aktuellen kind-Setup läuft dieser lokale Prometheus-Stack nicht mit.

### Ergänzende Alarmidee für ein fehlendes Scrape-Ziel

Die aktive Down-Regel braucht eine vorhandene Zeitreihe mit Wert null. Fällt dagegen der komplette Job aus der Konfiguration, kann auch die Reihe selbst fehlen. Der folgende Entwurf aus der Monitoring-Aufgabe ist **nicht aktiviert**. Die drei aktiven Regeln bleiben in `alert.rules.yml`.

```yaml
- alert: NotenverwaltungTargetMissing
  expr: absent(up{job="notenverwaltung"})
  for: 2m
  labels:
    severity: warning
  annotations:
    summary: "Prometheus hat kein Ziel für die Notenverwaltung"
    description: "Seit zwei Minuten fehlt die up-Zeitreihe des Jobs notenverwaltung."
```

Zwei Minuten entsprechen acht Scrape-Intervallen nach Beginn der erkannten Lücke. Das lässt Zeit für einen Konfigurationswechsel. Die Warnung weist auf eine Überwachungslücke hin. Die App kann weiterhin erreichbar sein.

1. In Prometheus unter **Targets** und in der aktiven Konfiguration nach `notenverwaltung` suchen.
2. `/health` und `/ready` direkt prüfen. Jobnamen, Adresse `web:8000` und gemountete Konfiguration abgleichen.
3. Geänderte Konfiguration korrigieren und nach dem Laden `up{job="notenverwaltung"}` erneut prüfen. Bei Wert null die Down-Diagnose verwenden.

## 5. DevSecOps & Trivy-Sicherheitsgate

Bei Pull Requests und Pushes auf `main` startet der [Workflow](.github/workflows/ci.yml). Sobald Ruff und beide Python-Tests erfolgreich sind, baut der nachgelagerte Job das Image und scannt es vor dem Smoke-Test mit Trivy. Bei fehlgeschlagenen Vorprüfungen entfällt der Build einschliesslich Scan. Der [Trivy-Kurzbericht](docs/abnahme.md#trivy) hält die Befunde und die Korrektur fest.

- **Schwellwert** `severity: CRITICAL,HIGH`. Die API ist öffentlich erreichbar. Bei hohen und kritischen Befunden mit verfügbarem Patch soll die Korrektur vor dem Merge erfolgen. Niedrigere Stufen blockieren diesen Lernbetrieb nicht.
- **Gate-Verhalten:** `exit-code: "1"` (Bricht den CI-Build hart ab, sobald behebbare hohe oder kritische Schwachstellen gefunden werden).
- **Umgang mit `not fixed`-Funden:** Durch `ignore-unfixed: true` blockiert die Pipeline nicht an Lücken, für die vom Hersteller noch kein Patch existiert. Zur Prüfung dieser Funde ist ein separater Scan ohne den Filter nötig. Der grüne CI-Lauf belegt nur die gewählte Schwelle.
- **Secret-Hygiene:** Reale Zugangsdaten ausschliesslich in der Laufzeitumgebung oder GitHub Secrets hinterlegen. Beide Compose-Varianten verlangen lokale Passwörter ohne Vorgabewerte. Historische Demo-Werte aus früheren Commits nicht wiederverwenden.


### Automatisierte Alarmtests

Die Datei `monitoring/prometheus/alert.tests.yml` prüft alle drei Alarmregeln mit simulierten Zeitreihen. Die Tests kontrollieren die Wartezeit bis zur Auslösung und die Aufhebung nach Erholung. Der lokale Test mit Prometheus 2.55.1 war am 31. Dezember 2026 erfolgreich.

Die CI führt dieselben Tests vor dem Image-Build aus. Ein fehlgeschlagener Alarmtest blockiert den Merge. Die Tests simulieren Metriken und ersetzen keinen Ausfalltest eines laufenden Systems.


### Automatisierter Secret-Scan mit Gitleaks

Gitleaks 8.30.1 prüft die Git-Historie des ausgecheckten Commits
in der verpflichtenden CI. Der Container erhält nur lesenden
Zugriff auf das Repository und keinen Netzwerkzugriff.
Erkannte Secrets werden in der Ausgabe vollständig maskiert.
Ein Fund führt zum Exit-Code 23 und blockiert den Merge.

Am 31. Dezember 2026 wurde das Gate mit einem künstlichen
Test-Token in einem temporären lokalen Git-Repository geprüft.
Gitleaks erkannte einen Fund und lieferte den erwarteten Exit-Code.
Der Test-Token wurde nicht in das Projekt-Repository übernommen.

Der Scan ergänzt Trivy und ersetzt weder die manuelle
Secret-Prüfung noch das Rotieren kompromittierter Zugangsdaten.
