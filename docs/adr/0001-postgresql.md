# 0001 – PostgreSQL als persistenter Notenspeicher

## Status

accepted (2026-10-23)

## Kontext

Erfasste Noten sollen einen Neustart der App überstehen. Mehrere App-Instanzen sollen bei Bedarf denselben Datenbestand nutzen können. Ein In-Memory-Speicher ist einfach für Tests und den Schnellstart, verliert seine Daten aber beim Neustart. SQLite wäre für eine einzelne Instanz einfacher zu betreiben. Für mehrere Instanzen müsste die Datenbankdatei gemeinsam und zuverlässig eingebunden werden.

## Entscheidung

Wir verwenden PostgreSQL 16 für persistente Speicherung. Docker Compose speichert die Daten in einem benannten Volume. Die Flask-App verwendet PostgreSQL, wenn `DATABASE_URL` gesetzt ist, und sonst das In-Memory-Repository. Die aktuelle Render-Konfiguration und die Kubernetes-Manifeste setzen keine `DATABASE_URL` und nutzen deshalb den In-Memory-Speicher.

## Konsequenzen

Positiv:

- Im Compose-Setup bleiben die Noten erhalten, wenn die App neu gestartet oder ersetzt wird.
- App-Instanzen mit derselben PostgreSQL-Verbindung teilen sich einen Datenbestand.
- Der Schnellstart und die Tests funktionieren weiterhin ohne Datenbankserver.

Negativ:

- Für persistente Speicherung muss PostgreSQL eingerichtet, überwacht und gesichert werden.
- Ohne `DATABASE_URL` hat jede App-Instanz ihren eigenen flüchtigen Speicher.
