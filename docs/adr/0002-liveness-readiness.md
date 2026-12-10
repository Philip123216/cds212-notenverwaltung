# 0002 – Getrennte Endpunkte für Liveness und Readiness

## Status

accepted (2026-11-06)

## Kontext

Bei einem Datenbankausfall kann der Flask-Prozess weiterhin antworten, obwohl keine Noten abrufbar sind. Ein gemeinsamer Check mit Datenbankprüfung könnte unnötige Container-Neustarts auslösen. Ein gemeinsamer Check ohne Datenbankprüfung könnte einem Pod weiterhin Anfragen zuweisen, obwohl sein Notenspeicher nicht erreichbar ist.

## Entscheidung

Wir verwenden `/health` als Liveness-Probe und `/ready` als Readiness-Probe. `/health` prüft, ob die App antwortet. `/ready` prüft zusätzlich den konfigurierten Notenspeicher. Bei PostgreSQL prüft `/ready` damit auch die Datenbankverbindung.

## Konsequenzen

Positiv:

- Bei einer fehlgeschlagenen Readiness-Probe erhält der Pod keine neuen Anfragen über den Service. Nach der Erholung wird er wieder berücksichtigt.
- Kubernetes startet den Container neu, wenn die Liveness-Probe wiederholt fehlschlägt. Ein reiner Datenbankausfall löst über diese Probe keinen Neustart aus.

Negativ:

- Zwei Probes müssen separat konfiguriert und getestet werden.
- Im PostgreSQL-Betrieb erzeugt die Readiness-Probe regelmässige Datenbankabfragen.
