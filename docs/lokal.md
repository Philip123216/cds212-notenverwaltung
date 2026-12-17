# Lokaler Betrieb

Alle Befehle im Projektverzeichnis unter Bash ausführen. Docker muss laufen. Für die jeweilige Variante zusätzlich Docker Compose v2, Terraform ab 1.5 oder kind und kubectl installieren. Für HTTP-Prüfungen curl verwenden.

## Docker Compose mit PostgreSQL 16

Nur für lokale Tests mit fiktiven Daten auf einem vertrauenswürdigen Rechner. Vor dem ersten Start ein eigenes URL-taugliches DB-Passwort in der ignorierten Datei `.env` setzen. Der folgende Befehl benötigt OpenSSL und erstellt sie nur, wenn sie noch fehlt. Bei einem vorhandenen DB-Volume die ursprünglichen Zugangsdaten beibehalten.

```bash
if [ ! -e .env ]; then
  (umask 077 && password=$(openssl rand -hex 24) && printf 'POSTGRES_PASSWORD=%s\n' "$password" > .env)
fi
docker compose up -d --build
docker compose ps
curl --retry 10 --retry-all-errors --retry-delay 2 -fsS http://127.0.0.1:8000/ready
```

Die Datenbank muss gesund sein, bevor die App startet. Bei Startproblemen die Ausgabe von `docker compose logs web` lokal überprüfen. Vor dem Teilen vertrauliche Angaben entfernen.

Zur Persistenzprüfung eine fiktive Note anlegen und die zurückgegebene ID merken.

```bash
curl -fsS -H 'Content-Type: application/json' -d '{"course":"Demo","grade":5.5,"ects":4}' http://127.0.0.1:8000/api/grades
docker compose down
docker compose up -d
curl --retry 10 --retry-all-errors --retry-delay 2 -fsS http://127.0.0.1:8000/api/grades
```

Der Eintrag mit derselben ID muss wieder erscheinen. `docker compose down` beendet den Stack und erhält das benannte Volume. Den Zusatz `-v` weglassen. Die [Monitoring-Variante](../MONITORING.md) verwendet ein separates Volume.

## Gemeinsame Vorbereitung für Terraform und kind

Port 8000 für Terraform freigeben. Das lokale Image einmal bauen und nach Codeänderungen neu bauen.

```bash
docker build -t notenverwaltung:local .
docker run --rm notenverwaltung:local whoami
```

Die erwartete Ausgabe ist `appuser`. Der Standard-Compose-Build vergibt den hier benötigten Image-Namen nicht automatisch.

## Terraform

Die [Variablen](../terraform/variables.tf) steuern Name, Image, Tag, Host-Port und App-Version. Für einen isolierten Test die Standardwerte verwenden. Plan vor dem Bestätigen prüfen.

```bash
terraform -chdir=terraform init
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

Das Image in den Cluster laden und zuerst den Namespace anlegen.

```bash
kind load docker-image notenverwaltung:local --name notenverwaltung
kubectl --context kind-notenverwaltung apply -f k8s/namespace.yaml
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
