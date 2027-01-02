# Notenverwaltung mit Terraform

Im Verzeichnis `terraform/` ausführen. Docker muss laufen, Terraform ab 1.5 und curl müssen installiert sein. Port 8000 muss frei sein. Der Port ist auf allen Host-Schnittstellen erreichbar. Nur im geschützten Testnetz mit fiktiven Daten starten.

```bash
docker build -t notenverwaltung:local ..
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
terraform output
curl --retry 10 --retry-all-errors --retry-delay 2 -fsS http://127.0.0.1:8000/health
terraform plan
```

Vor dem Bestätigen den Plan prüfen. Ohne vorhandenen State werden vier Ressourcen erwartet. Der Healthcheck meldet `1.0.0-tf`. Ein zweiter Plan sollte `No changes` melden. Die App verwendet Arbeitsspeicher, das Volume unter `/data` enthält keine Noten.

Zum Abbau `terraform destroy` nur nach Prüfung des Löschplans für die eigenen Testressourcen bestätigen. Das lokale Image bleibt erhalten. [Variablen](variables.tf) · [Protokoll des Testlaufs](../docs/abnahme.md#terraform)
