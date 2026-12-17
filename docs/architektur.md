# Architektur der Notenverwaltung

## Systemkontext (C4 Level 1)

Studierende erfassen ihre Modulnoten und ECTS über eine REST-API und können ihren ECTS-gewichteten Notendurchschnitt abrufen. Die Person, die die Anwendung betreibt, überwacht deren Verfügbarkeit und Antwortzeiten.

```mermaid
flowchart TD
    student["Studierende"]
    ops["Betreibende Person"]
    system["Notenverwaltung mit Monitoring"]

    student -->|"Erfasst Noten und fragt den Durchschnitt ab"| system
    ops -->|"Überwacht den Betrieb"| system
```

## Container (C4 Level 2)

Das Diagramm zeigt den lokalen Betrieb mit Docker Compose und aktiviertem Monitoring.

```mermaid
flowchart TD
    student["Studierende"]
    ops["Betreibende Person"]

    subgraph system["Notenverwaltung mit Monitoring"]
        api["Flask-API"]
        db[("PostgreSQL")]
        grafana["Grafana"]
        prom["Prometheus"]
    end

    student -->|"Verwaltet Noten über HTTP/JSON"| api
    api -->|"Liest und schreibt Noten über SQL"| db
    ops -->|"Öffnet das Dashboard im Browser"| grafana
    grafana -->|"Fragt Zeitreihen mit PromQL ab"| prom
    prom -->|"Ruft regelmässig /metrics ab"| api
```

Die Flask-API verwaltet die Noten unter `/api/grades` und berechnet den gewichteten Durchschnitt unter `/api/grades/gpa`. Mit gesetzter `DATABASE_URL` speichert sie die Daten in PostgreSQL. Ohne diese Variable verwendet sie einen In-Memory-Speicher, dessen Inhalt beim Neustart verloren geht.

Für den Betrieb stellt die API `/health` und `/ready` bereit. `/health` prüft, ob die Anwendung läuft. `/ready` prüft zusätzlich, ob der konfigurierte Notenspeicher erreichbar ist. Prometheus erfasst die Anwendungsmetriken über `/metrics`. Grafana zeigt daraus unter anderem die Request-Rate und die p95-Latenz an.

## Zugehörige Entscheidungen

- [ADR 0001](adr/0001-postgresql.md) begründet PostgreSQL für den persistenten Betrieb. Im gezeigten Compose-Stack teilen sich die Worker diese Datenbank. Die kind-Pods verwenden dagegen je einen eigenen, flüchtigen Speicher.
- [ADR 0002](adr/0002-liveness-readiness.md) erklärt, warum ein Ausfall des Speichers die Readiness beeinflusst und die Liveness davon unabhängig bleibt.
