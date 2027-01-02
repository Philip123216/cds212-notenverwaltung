# Abnahme der Notenverwaltung

Die Prüfungen beziehen sich auf den jeweils angegebenen Stand. Die [lokale Anleitung](lokal.md), das [Runbook](../DEPLOYMENT.md) und die [Monitoring-Anleitung](../MONITORING.md) enthalten die Befehle zur Wiederholung.

## Betriebscheck

Am 2. Januar 2027 hat Codex den Stand [`ba65037`](https://github.com/Philip123216/cds212-notenverwaltung/commit/ba65037) in einer isolierten Kopie geprüft. Die GitHub-Läufe und die lokalen Ergebnisse sind getrennt aufgeführt.

| Prüfung | Ergebnis |
|---|---|
| [CI auf main nach PR #20](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/52941137775) | Ruff grün. [Python 3.11](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/52941137775/job/163907377658) und [3.12](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/52941137775/job/163907377369) bestanden je 18 Tests mit 93,12 % Abdeckung. |
| [Build-Job](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/52941137775/job/163907610714) | Gitleaks meldete 40 geprüfte Commits ohne Treffer. Drei Alarmregeln und ihre Tests bestanden. Image-Build, gefilterter Trivy-Scan und Smoke-Test waren erfolgreich. |
| Schnellstart mit Python 3.12.16 in einer frischen virtuellen Umgebung | `/health` und `/ready` antworteten mit 200. `/metrics` meldete `0.0.0-dev` wie `/health`. Zwei lokale Testnoten (5,5 mit 4 ECTS, 4,5 mit 6 ECTS) ergaben 4,9. Nach dem Löschen war die Liste leer. |
| Lokaler Vergleich mit PostgreSQL 16.2 | Vor der Testergänzung 18 Tests mit 93,12 % Abdeckung. Mit [erweiterten Betriebsprüfungen](../tests/test_health.py) 18 Tests mit 95,24 %. Ohne Testdatenbank bestanden 17 Tests mit 82,54 %, ein Test wurde übersprungen. |
| Öffentliche Demo | Nach dem Kaltstart lieferten die drei Endpunkte `ok`, `ready` und die Versionsmetrik `1.0.0`. Aus der Version allein lässt sich die Live-Commit-ID nicht ablesen. |

Die ergänzten Tests prüfen bei einem simulierten Speicherausfall gleichzeitig `/ready` (503), `/health` (200) und `/metrics` (200). Ein separater Start mit leerer `DATABASE_URL` prüft den Versionswert und die für das Dashboard benötigten Zähler und Histogramm-Buckets. Der Durchlauf durch Codex ist kein Test durch eine kursfremde Person.

## Git und Merge-Sperre

Bis einschliesslich [PR #15](https://github.com/Philip123216/cds212-notenverwaltung/pull/15) wurden 15 PRs gemergt. Die CI kam mit PR #4 hinzu. Fünf Beispiele mit Begründung, Selbstprüfung und erfolgreichem letztem PR-Lauf sind [#4](https://github.com/Philip123216/cds212-notenverwaltung/pull/4), [#6](https://github.com/Philip123216/cds212-notenverwaltung/pull/6), [#7](https://github.com/Philip123216/cds212-notenverwaltung/pull/7), [#8](https://github.com/Philip123216/cds212-notenverwaltung/pull/8) und [#9](https://github.com/Philip123216/cds212-notenverwaltung/pull/9). Die Beschreibungen dieser PRs wurden rückblickend ergänzt.

Fünf weitere PRs enthalten die Selbstprüfung direkt in der Beschreibung. Die Links führen jeweils zum letzten erfolgreichen PR-Lauf. Bei PR #12 ist der Kontrollpunkt zur abschliessenden Diff- und CI-Prüfung im Text noch offen.

| PR | Anlass | CI vor dem Merge |
|---|---|---|
| [#10](https://github.com/Philip123216/cds212-notenverwaltung/pull/10) | Projektabnahme, Architektur und korrigierte Betriebsanzeigen | [Lauf 16](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/48526961217) |
| [#12](https://github.com/Philip123216/cds212-notenverwaltung/pull/12) | Kontrollierter Start und Rollback über einen PR | [Lauf 20](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50023945666) |
| [#14](https://github.com/Philip123216/cds212-notenverwaltung/pull/14) | Namensraum beim Erststart und Grafana-Versionsanzeige | [Lauf 24](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50027441601) |
| [#15](https://github.com/Philip123216/cds212-notenverwaltung/pull/15) | Ungültige JSON-Eingabe mit HTTP 400 ablehnen | [Lauf 27](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50028624641) |
| [#16](https://github.com/Philip123216/cds212-notenverwaltung/pull/16) | Paralleler PostgreSQL-Start mit zwei Workern | [Lauf 29](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50258562822) |

Am 17. Dezember 2026 bestätigte die GitHub-API für `main` die PR-Pflicht mit null vorgeschriebenen Fremdfreigaben. Der Schutz gilt auch für Administratoren. Force-Pushes und Löschen sind gesperrt. Erforderlich sind `Lint & Format (ruff)`, `Test (Python 3.11)`, `Test (Python 3.12)` und `Build image, Scan & Smoke-Test`.

Bei PR #15 wurde der [Regressionstest](../tests/test_api.py) bewusst vor der Fehlerbehebung eingereicht. Ein JSON-Array wie `[1]` bei `POST /api/grades` soll HTTP 400 ergeben und keine Note speichern. Die alte Route versuchte, auf der Liste `get` aufzurufen.

| Stand | Ergebnis |
|---|---|
| [4a8b177 · erster Lauf](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50028521865) | Ruff grün. Beide Python-Jobs scheiterten. Der abhängige Build wurde übersprungen. Im [Testlog](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50028521865/job/154219930169) steht `AttributeError: 'list' object has no attribute 'get'`. |
| [8f43008 · Korrektur](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50028624641) | Die Route prüft den Objekttyp vor dem Feldzugriff. Alle vier Jobs bestanden. |
| [350d9e0 · Merge auf main](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50253522769) | Am 18. Dezember bestanden alle vier Jobs. [Python 3.11](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50253522769/job/154994386009) und [Python 3.12](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50253522769/job/154994385566) meldeten jeweils 17 bestandene Tests und 80,85 % Abdeckung bei einer Grenze von 80 %. |

Nach dem fehlgeschlagenen Lauf gab die GitHub-API für PR #15 folgende Werte zurück (Felder aus `mergeable_state` und `head.sha`). Eine erneute Abfrage des inzwischen gemergten PRs zeigt den späteren Zustand.

```json
{
  "Merge_Status": "blocked",
  "Stand": "4a8b177d832316e174e851c0dd109588498b69a9"
}
```

### Trivy

Der [Scan im Build-Job](../.github/workflows/ci.yml) prüft `notenverwaltung:ci`. Der folgende Auszug hält die Befunde unter dem Filter `HIGH,CRITICAL` mit `ignore-unfixed: true` fest.

| Lauf | Befund und Massnahme |
|---|---|
| [13.11.2026 · PR #9](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/43407053825/job/131823972862) | Debian-Paket `zlib1g` mit `CVE-2026-76844` und `CVE-2026-85091`. Beide HIGH. Installiert war `1:1.3.dfsg+really1.3.1-1+b1`, korrigiert ab `1:1.3.dfsg+really1.3.1-1+deb13u1`. Der Job brach ab. |
| [13.11.2026 · nach Korrektur](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/43407806083) | [Systempakete beim Image-Build aktualisiert](https://github.com/Philip123216/cds212-notenverwaltung/commit/88cbdd7e4b7e4e0dcaef638f3adfc1a1f786482f). Scan und Smoke-Test bestanden. |
| [18.12.2026 · main](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50253522769/job/154994629708) | Trivy 0.70.0 meldete für Debian 13.8 und die aufgeführten Python-Pakete jeweils 0 Treffer unter diesem Filter. Im Anschluss meldete der Smoke-Test `Health check passed!`. |

Das Ergebnis gilt für das geprüfte CI-Image und den damaligen Stand der Schwachstellendatenbank. Render baut ein eigenes Image.

## Render-Rollback

Am 18. Dezember 2026 wurde der Ablauf aus [Abschnitt F des Runbooks](../DEPLOYMENT.md) am [öffentlichen Dienst](https://cds212-notenverwaltung.onrender.com/health) getestet. Die Uhrzeiten der HTTP-Prüfungen sind Schweizer Ortszeit (MEZ). Die Dauern stammen aus dem Render-Dashboard.

| HTTP-Prüfung | Aktion in Render | Live-Commit | Dauer | `/health` | `/ready` | `/metrics` |
|---|---|---|---:|---|---|---|
| 09:06:23 | Auto-Deploy nach PR #15 | [350d9e0](https://github.com/Philip123216/cds212-notenverwaltung/commit/350d9e090b44d9c2b89b2238753b94584a3f2846) | 40,8 s | 200 · ok | 200 · ready | Version 1.0.0 |
| 09:08:28 | Rollback auf PR #14 | [56ec3df](https://github.com/Philip123216/cds212-notenverwaltung/commit/56ec3dffdbffb5789d253704c8bb06d092030401) | 10,9 s | 200 · ok | 200 · ready | Version 1.0.0 |
| 09:09:39 | Manuelles Deployment des aktuellen `main` | [350d9e0](https://github.com/Philip123216/cds212-notenverwaltung/commit/350d9e090b44d9c2b89b2238753b94584a3f2846) | 26,8 s | 200 · ok | 200 · ready | Version 1.0.0 |

Alle drei Abrufe der Metriken enthielten `notenverwaltung_info{version="1.0.0"} 1.0`. Die wechselnde Commit-ID unter **Deploys** identifizierte die laufende Revision. Anschliessend stand **Settings → Auto-Deploy** auf **On Commit**. Die Messungen zeigen den Zustand nach jedem Wechsel. Sie messen keine durchgängige Verfügbarkeit während des Deployments.

Render verwendete den In-Memory-Speicher. Die Prüfung betraf den Code und die Erreichbarkeit. Eine Datenwiederherstellung wurde dabei nicht getestet.

## Docker und PostgreSQL

Im ersten Compose-Test blieben zwei Testnoten mit zusammen 10 ECTS und einem gewichteten Schnitt von 4,9 nach `docker compose down` und erneutem `up` erhalten.

### Separater Integrationstest mit PostgreSQL 16.2

Am 18. Dezember hat Codex in einer isolierten Projektkopie Gunicorn mit PostgreSQL 16.2 gestartet. Je sechs Starts mit einem und mit zwei Workern auf einer leeren Datenbank gelangen. Nach einem Neustart der Datenbank und der App im Test mit einem Worker waren beide fiktiven Einträge abrufbar. Der Endpunkt `/api/grades/gpa` meldete 2 Einträge, 10 ECTS und 4,9 als Durchschnitt. Dieser Test lief ausserhalb von Docker und der CI.

### Fehler beim Erststart und Korrektur

Am 18. Dezember scheiterte der erste isolierte Compose-Test auf dem Stand `350d9e0`. Der PostgreSQL-Log zeigte eine `UniqueViolation` für `pg_type_typname_nsp_index` und den Tabellentyp `grades`. Zwei Gunicorn-Worker versuchten parallel, `CREATE TABLE IF NOT EXISTS grades` auszuführen. Die Bedingung allein verhindert einen solchen Konflikt bei konkurrierender Tabellenerstellung nicht.

Die [Repository-Korrektur](../app/repository.py) belegt vor der Tabellenerstellung einen transaktionsgebundenen PostgreSQL-Advisory-Lock mit dem projektspezifischen Schlüssel (212, 1). Beide Initialisierungsschritte laufen in derselben Transaktion; nach Commit oder Rollback wird der Lock automatisch freigegeben. Zwei Worker bleiben aktiviert. Die normalen CRUD-Abfragen brauchen den Initialisierungs-Lock nicht. Die DB-Healthchecks beider Compose-Dateien prüfen nun die TCP-Verbindung statt des lokalen Unix-Sockets, damit der temporäre Initialisierungsserver nicht als bereit gilt.

Ein [neuer Integrationstest](../tests/test_postgres.py) belegt mit einer separaten PostgreSQL-Testdatenbank und einem zufällig benannten Schema, dass beide parallelen Initialisierungen auf den Lock warten und danach denselben Datenbestand benutzen. Codex führte ihn mit dem ursprünglichen Code (fehlgeschlagen) und dem korrigierten Code (vier erfolgreiche Läufe) aus. Insgesamt bestanden mit PostgreSQL 16.2 lokal 18 Tests bei 93,12 % Abdeckung unter Python 3.12. Ohne Testdatenbank bestanden 17 Tests bei 80,42 %; der zusätzliche Integrationstest wurde übersprungen. Mit der Korrektur gelangen zudem sechs Starts mit zwei Gunicorn-Workern auf jeweils frischen Datenbanken sowie sechs Starts mit einem Worker. Die CI-Testmatrix startet nun pro Job eine separate PostgreSQL-16-Datenbank, prüft die TCP-Bereitschaft, führt den Integrationstest aus und entfernt anschliessend den Testcontainer. Die CI-Nachweise der Korrektur werden über die Checks des zugehörigen PRs geführt.

### Abnahme nach der Korrektur des Erststarts

Mit dem korrigierten Code wurde das [Standard-Setup](../docker-compose.yml) in einem separaten Compose-Projekt mit frischem Volume und neu erzeugter `.env` geprüft. Die Portfreigabe am Host wurde in der Testkopie weggelassen, damit der laufende Monitoring-Stack Port 8000 behalten konnte. Die HTTP-Anfragen liefen im Web-Container auf Port 8000.

- `docker run --rm <Image> whoami` ergab `appuser`. Im laufenden Web-Container war die UID 10001. Im Suchpfad lagen weder `cc`, `gcc`, `g++` noch `clang`. Die Datenbank und die App erreichten den Zustand `healthy` ohne Container-Neustarts. Der Gunicorn-Master startete zwei Worker. `/health` und `/ready` lieferten jeweils HTTP 200.
- `POST /api/grades` speicherte eine fiktive Note mit HTTP 201. Nach `down` ohne Volumelöschung und erneutem `up` lieferte `GET /api/grades/<id>` denselben Datensatz einschliesslich ID. Das benannte PostgreSQL-Volume blieb dasselbe.
- Die Testcontainer und das Testvolume wurden anschliessend entfernt. Die [lokale Anleitung](lokal.md) beschreibt die Wiederholung mit freiem Host-Port.

### Zugangsdaten

[Die Korrektur in PR #10](https://github.com/Philip123216/cds212-notenverwaltung/commit/9fca2e7387ad8d0db75d183ae60bd5fe4e6cb03e) entfernte die Verbindungs-URL aus der Startmeldung. Seit [PR #13](https://github.com/Philip123216/cds212-notenverwaltung/pull/13) verlangen beide Compose-Varianten eigene Zugangsdaten. Die lokale Datei wurde von Git ignoriert und hatte die Rechte `600`. Beide Compose-Konfigurationen bestanden die Prüfung mit `config --quiet`.

Am 17. Dezember wurden die bestehenden Monitoring-Daten gesichert und die Passwörter für PostgreSQL und Grafana gewechselt. Anschliessend funktionierten die Datenbankverbindung und die Grafana-Anmeldung. Alle drei Monitoring-Volumes blieben eingebunden. In der geprüften Git-Historie sind noch frühere lokale Demo-Passwörter sichtbar. Diese Werte dürfen nicht wiederverwendet werden.

## Erststart mit kind

Am 17. Dezember wurde für [PR #14](https://github.com/Philip123216/cds212-notenverwaltung/pull/14) ein temporärer leerer kind-Cluster mit `kindest/node:v1.31.0` erstellt. Nach dem Laden von `notenverwaltung:local` legte ein Aufruf von `kubectl apply -f k8s/` zuerst den Namespace und danach ConfigMap, Deployment und Service an. Beide Pods waren `Running`, jeweils `1/1` bereit und ohne Neustart. Der Testcluster wurde danach entfernt.

## Grafana am 17. Dezember

[Originalaufnahme der vier Panels ohne Browserleiste](nachweise/dashboard.png)

Das [versionierte Dashboard](../monitoring/grafana/dashboards/notenverwaltung-overview.json) zeigte unter Last eine wechselnde Request-Rate, 0 % 5xx-Antworten und eine p95-Latenz von ungefähr 5 bis 8 ms. Nach der Umstellung auf eine Instant-Abfrage zeigte auch das vierte Panel die Version `1.0.0`. Sie stimmte mit Prometheus und `/health` überein. Die Messungen stammen aus dem lokalen Monitoring-Stack.

## Lokale Prüfungen vom 10. Dezember 2026

### Terraform

Unter WSL liefen `init` und `validate` mit dem Docker-Provider 3.9.0 erfolgreich. `apply` legte vier Ressourcen an. Der Container `notenverwaltung-app` antwortete auf Port 8000 unter `/health` mit HTTP 200 und Version `1.0.0-tf`. Der zweite Plan meldete `No changes. Your infrastructure matches the configuration.` Anschliessend meldete `destroy` vier abgebaute Ressourcen.

### Rolling Update im kind-Cluster

Im Kontext `kind-notenverwaltung` waren zwei Pods mit je `1/1 Running` und null Neustarts bereit. Der Service lieferte auf `/health` und `/ready` jeweils HTTP 200.

Ein temporärer Pod rief `http://notenverwaltung/health` 90-mal mit jeweils einer Sekunde Pause und zwei Sekunden Timeout auf. Währenddessen änderte `kubectl set env deployment/notenverwaltung APP_VERSION=1.0.0-rollout-test` die Pod-Vorlage im Namespace `notenverwaltung`. Der Test verwendete dasselbe Image mit verändertem Versionswert.

Die Antworten wechselten von `1.0.0` über beide Versionen zu `1.0.0-rollout-test`. Bei 90 Abfragen gab es 0 Fehler. Das belegt Erreichbarkeit zu den Messzeitpunkten. Nach dem Test wurde die Überschreibung mit `APP_VERSION-` entfernt. Beide Rollouts wurden erfolgreich abgeschlossen.

### Monitoring

Prometheus zeigte das Ziel der Notenverwaltung als UP. Unter Verkehr zeigte Grafana die Request-Rate, eine p95-Latenz von ungefähr 5 ms und 0 % HTTP-5xx-Antworten. Der Versionswert liess sich über `/health` prüfen. Das zusätzliche Versionspanel war bei dieser Kontrolle leer.

## Frühere Prüfung von Render und Schnellstart

Am 12. Dezember 2026 zeigte Render für den Merge von [PR #10](https://github.com/Philip123216/cds212-notenverwaltung/pull/10) den Commit `e7fe28d` mit Auslöser Auto-Deploy und Status Live. Der [öffentliche Healthcheck](https://cds212-notenverwaltung.onrender.com/health) lieferte HTTP 200, Status `ok` und Version `1.0.0`. Dieselbe Versionsnummer kann mehrere Deployments bezeichnen.

[PR #11](https://github.com/Philip123216/cds212-notenverwaltung/pull/11) dokumentiert den eigenen Start aus einem frischen HTTPS-Klon mit erfolgreichen Aufrufen von `/health` und `/ready`.


## Abschlusskontrolle am 31. Dezember 2026

- Render: Commit `824644d` nach PR #16 live, Auto-Deploy erfolgreich in 25,7 Sekunden.
- `/health` und `/ready` lieferten HTTP 200.
- `/metrics` bestätigte die Version `1.0.0`.
- [CI-Lauf auf main](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/50258823522) nach PR #16 erfolgreich.
- Gitleaks v8.30.1 prüfte einen frischen Mirror-Klon mit `--all` und `--redact=100`. Ergebnis: 35 Commits untersucht, `no leaks found`. Frühere lokale Demo-Passwörter bleiben in der Historie sichtbar. Der Scan garantiert keine vollständige Geheimnisfreiheit.
- Ein eigener Schnellstart im frischen Klon wurde bereits erfolgreich durchgeführt. Ein unabhängiger Test durch eine kursfremde Person ist nicht belegt.

## Alarmtests am 31. Dezember 2026

Die drei Prometheus-Alarmregeln wurden mit `promtool` in [drei Szenarien mit insgesamt zehn Prüfzeitpunkten](../monitoring/prometheus/alert.tests.yml) erfolgreich geprüft. Die Tests sind versioniert und
in den verpflichtenden CI-Build-Job integriert.

[Erfolgreicher CI-Lauf](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/52938190469)

Zusätzlich wurde ein lokaler Ausfalltest mit Prometheus 2.55.1 in
einer isolierten Docker-Umgebung durchgeführt. Der Web-Container
wurde gestoppt und nach Auslösung des Alarms erneut gestartet.

| Uhrzeit (MEZ) | up | NotenverwaltungDown |
|---|---:|---|
| 10:19:07 | 1 | inaktiv |
| 10:19:39 | 0 | pending |
| 10:20:37 | 0 | firing |
| 10:21:06 | 1 | inaktiv |

Die Zustände wurden über die Prometheus-API abgefragt.
Der Test bestätigt die Alarmauslösung und die Erholung.
Ein externer Benachrichtigungsversand wurde nicht getestet.

## CD-Gate und Secret-Scan am 31. Dezember 2026

- Render auf After CI Checks Pass umgestellt.
- Während der CI blieb der vorherige Commit `07714e9` live.
- [CI auf main](https://github.com/Philip123216/cds212-notenverwaltung/actions/runs/52939909594) erfolgreich.
- Commit `1506934` danach per Auto-Deploy in 37,9 Sekunden ausgerollt und im Dashboard als Live bestätigt.
- Kein absichtlich fehlerhafter Commit auf main für diesen CD-Test.
- Gitleaks scannt die von HEAD erreichbare Git-Historie im verpflichtenden Build-Job.
- Ein isolierter Test mit einem künstlichen Token bestätigte einen Fund und den erwarteten Fehlercode 23.
- Der künstliche Token wurde nicht ins Projekt-Repository übertragen.
