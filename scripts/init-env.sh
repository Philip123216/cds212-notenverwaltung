#!/usr/bin/env bash
# Lokale Initialwerte für neue Volumes. Bestehende Konfigurationen behalten.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -e .env || -L .env ]]; then
  echo ".env bereits vorhanden. Sie bleibt unverändert."
  for key in POSTGRES_PASSWORD MONITORING_POSTGRES_PASSWORD GF_SECURITY_ADMIN_PASSWORD; do
    if ! grep -Eq "^${key}=.+" .env; then
      echo "Bitte $key in .env ergänzen. Für neue Volumes: openssl rand -hex 24"
    fi
  done
  exit 0
fi

umask 077
set -C
db=$(openssl rand -hex 24)
monitoring_db=$(openssl rand -hex 24)
grafana=$(openssl rand -hex 24)
printf 'POSTGRES_PASSWORD=%s\nMONITORING_POSTGRES_PASSWORD=%s\nGF_SECURITY_ADMIN_PASSWORD=%s\n' \
  "$db" "$monitoring_db" "$grafana" > .env
echo ".env für neue Volumes erstellt. Bei bestehenden Volumes zuerst docs/lokal.md lesen."
