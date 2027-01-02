# Lokaler Betrieb

Alle Befehle im Projektverzeichnis unter Bash ausführen. Docker muss laufen. Für die jeweilige Variante zusätzlich Docker Compose ab v2, Terraform ab 1.5 oder kind und kubectl installieren. Für HTTP-Prüfungen curl verwenden.

## Docker Compose mit PostgreSQL 16

### Zugangsdaten für beide Compose-Varianten

Im Projektverzeichnis einmal mit Bash und OpenSSL ausführen. Das Skript erzeugt drei unabhängige Zufallswerte in einer lokalen, von Git und Docker ausgeschlossenen Datei. Eine vorhandene Datei bleibt unverändert.

```bash
bash scripts/init-env.sh
```

| Variable in `.env` | Verwendung |
|---|---|
| `POSTGRES_PASSWORD` | App und PostgreSQL im Standard-Stack |
| `MONITORING_POSTGRES_PASSWORD` | App und PostgreSQL im Monitoring-Stack |
| `GF_SECURITY_ADMIN_PASSWORD` | Initialpasswort für Grafana |

Für fehlende Werte bei neuen Volumes jeweils `openssl rand -hex 24` verwenden und lokal als `NAME=Wert` ergänzen. Die DB-Passwörter sind Teil der Verbindungs-URL. Daher URL-taugliche Werte verwenden. Bereits exportierte Shell-Variablen haben Vorrang. Keine Passwörter oder aufgelösten Compose-Dateien in Screenshots und Logs teilen.

**Bisherige Installationen** behalten die im jeweiligen Volume gespeicherten Passwörter. Das Skript ändert diese nicht. Vor einem Neustart die passenden Werte in `.env` hinterlegen. Alte Demopasswörter bei Weiterverwendung der Daten im jeweiligen Dienst wechseln und die lokale Datei entsprechend aktualisieren. Volumes nicht löschen. Für einen getrennten Test mit neuen Passwörtern bei allen Standard-Aufrufen `docker compose -p grades-test` und beim Monitoring `docker compose -p grades-monitor-test` verwenden. Dafür zuerst Portkonflikte mit laufenden Stacks ausschliessen.

### Standard-Stack starten

Nur fiktive Daten verwenden. Die Web-App ist am Host über die Loopback-Adresse erreichbar. Die Konfigurationsprüfung gibt keine aufgelösten Werte aus.

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
curl --retry 10 --retry-all-errors --retry-delay 2 -fsS http://127.0.0.1:8000/ready
```

Die Datenbank muss über TCP gesund sein, bevor die App startet. Die zwei Gunicorn-Worker koordinieren die erstmalige Tabellenerstellung über einen PostgreSQL-Transaktionslock. Der [Integrationstest](../tests/test_postgres.py) prüft dieses Verhalten in beiden Python-Jobs der CI. Bei lokalen Python-Tests ohne PostgreSQL wird nur dieser Integrationstest übersprungen. Für einen manuellen Integrationstest darf `CDS212_TEST_DATABASE_URL` ausschliesslich auf eine separate Testdatenbank zeigen. Bei Startproblemen die Ausgabe von `docker compose logs web` lokal überprüfen. Vor dem Teilen vertrauliche Angaben entfernen.

Zur Persistenzprüfung eine fiktive Note anlegen und die zurückgegebene ID merken.

```bash
curl -fsS -H 'Content-Type: application/json' -d '{"course":"Demo","grade":5.5,"ects":4}' http://127.0.0.1:8000/api/grades
docker compose down
docker compose up -d
curl --retry 10 --retry-all-errors --retry-delay 2 -fsS http://127.0.0.1:8000/api/grades
```

Der Eintrag mit derselben ID muss wieder erscheinen. `docker compose down` beendet den Stack und erhält das benannte Volume. Den Zusatz `-v` weglassen. Die [Monitoring-Variante](../MONITORING.md) verwendet ein separates Volume.

## Gemeinsame Vorbereitung für Terraform und kind

Port 8000 für Terraform freigeben. Die Terraform-Konfiguration veröffentlicht ihn auf allen Host-Schnittstellen. Nur in einer geeigneten lokalen Testumgebung mit fiktiven Daten verwenden. Das lokale Image einmal bauen und nach Codeänderungen neu bauen.

```bash
docker build -t notenverwaltung:local .
docker run --rm notenverwaltung:local whoami
```

Die erwartete Ausgabe ist `appuser`. Der Standard-Compose-Build vergibt den hier benötigten Image-Namen nicht automatisch.

## Terraform

Wer bereits im Unterordner `terraform/` ist, kann die [Kurzfassung](../terraform/README.md) verwenden. Die [Variablen](../terraform/variables.tf) steuern Name, Image, Tag, Host-Port und App-Version. Für einen isolierten Test die Standardwerte verwenden. Plan vor dem Bestätigen prüfen.

```bash
terraform -chdir=terraform init
terraform -chdir=terraform fmt -check
terraform -chdir=terraform validate
terraform -chdir=terraform plan
terraform -chdir=terraform apply
terraform -chdir=terraform output
curl --retry 10 --retry-all-errors --retry-delay 2 -fsS http://127.0.0.1:8000/health
terraform -chdir=terraform plan
```

Erwartet werden bei einem leeren State vier Ressourcen, die Outputs `container_name` und `app_url`, Version `1.0.0-tf` sowie beim zweiten Plan `No changes`. Ohne Datenbank nutzt die App Arbeitsspeicher. Das Volume unter `/data` speichert keine Noten.

Nur zum Abbau der eigenen Testumgebung `terraform -chdir=terraform destroy` ausführen. Vor der Bestätigung die betroffenen Ressourcen einschliesslich Volume prüfen. Das Image bleibt durch `keep_locally` lokal verfügbar.

## Kubernetes mit kind

Den Cluster nur anlegen, falls `kind get clusters` noch keinen Cluster namens `notenverwaltung` zeigt. Beim Erstellen setzt kind den aktuellen Kontext. Die folgenden Aufrufe wählen den Testcluster explizit.

```bash
kind create cluster --name notenverwaltung
```

Das Image in den Cluster laden und alle Manifeste gemeinsam anwenden. Die Datei `00-namespace.yaml` steht in der Verzeichnisreihenfolge vor ConfigMap, Deployment und Service. So wird der Namespace beim ersten Aufruf zuerst angelegt.

```bash
kind load docker-image notenverwaltung:local --name notenverwaltung
kubectl --context kind-notenverwaltung apply -f k8s/
kubectl --context kind-notenverwaltung -n notenverwaltung rollout status deployment/notenverwaltung --timeout=120s
kubectl --context kind-notenverwaltung -n notenverwaltung get pods,svc
kubectl --context kind-notenverwaltung -n notenverwaltung exec deployment/notenverwaltung -- python -c '
from urllib.request import urlopen
for path in ("/health", "/ready"):
    with urlopen("http://notenverwaltung" + path, timeout=5) as response:
        print(path, response.status, response.read().decode())
'
```

Zwei Pods sollen `Running` und `1/1` bereit sein. Beide Aufrufe über den Service (80 → 8000) sollen HTTP 200 liefern. Bei `ImagePullBackOff` zuerst Namen, Tag und Image im richtigen Cluster prüfen. Der lokale In-Memory-Speicher ist pro Pod getrennt. Für den gemeinsamen persistenten Datenbestand den Compose-Stack verwenden.

Die Liveness-Probe beginnt nach 5 Sekunden und läuft alle 10 Sekunden. Readiness beginnt nach 3 Sekunden und prüft alle 5 Sekunden. Beide erlauben pro Versuch 2 Sekunden und reagieren nach drei aufeinanderfolgenden Fehlschlägen. So kann Kubernetes einen Pod schneller aus dem Verkehr nehmen, als es den Container bei einem Prozessausfall neu startet. Bei einem Update darf ein zusätzlicher Pod starten, während beide bisherigen Replikate verfügbar bleiben (`maxSurge: 1`, `maxUnavailable: 0`). Dafür muss auf dem Knoten noch Platz sein. [Messung während des Rollouts](abnahme.md#rolling-update-im-kind-cluster).

Nach einem neuen Build mit unverändertem Tag das Image erneut mit `kind load docker-image notenverwaltung:local --name notenverwaltung` laden. Bereits laufende Pods verwenden weiterhin ihr bisheriges Image. Zum Austausch `kubectl --context kind-notenverwaltung -n notenverwaltung rollout restart deployment/notenverwaltung` ausführen und den Rollout wie oben prüfen. Dabei gehen die im Arbeitsspeicher der ersetzten Pods gespeicherten Noten verloren.
