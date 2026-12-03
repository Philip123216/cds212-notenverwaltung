# ADR 0002 – Getrennte Endpunkte für Liveness und Readiness

**Status:** Akzeptiert

## Kontext
Bei einem vorübergehenden Datenbankausfall kann der Flask-Prozess weiterhin laufen, obwohl die App keine Noten abrufen kann. Ein Neustart der App würde die Datenbankverbindung allein nicht wiederherstellen.

## Entscheidung
Kubernetes verwendet `/health` für die Liveness-Probe und `/ready` für die Readiness-Probe. `/health` prüft, ob die App antwortet. `/ready` prüft zusätzlich, ob der konfigurierte Notenspeicher erreichbar ist.

## Konsequenzen
Schlägt die Readiness-Probe fehl, nimmt Kubernetes den Pod aus der Verteilung neuer Service-Anfragen. Sobald die Probe wieder erfolgreich ist, erhält der Pod erneut Anfragen. Schlägt die Liveness-Probe wiederholt fehl, startet Kubernetes den betroffenen Container neu.
