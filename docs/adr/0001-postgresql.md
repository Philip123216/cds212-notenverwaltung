# ADR 0001 – PostgreSQL als persistenter Notenspeicher

**Status:** Akzeptiert

## Kontext
Erfasste Noten sollen einen Neustart der App überstehen. Ausserdem sollen mehrere App-Instanzen auf denselben Datenbestand zugreifen können. Für lokale Tests genügt ein Speicher im Arbeitsspeicher.

## Entscheidung
Wenn `DATABASE_URL` gesetzt ist, verwendet die Flask-App PostgreSQL. Ohne diese Variable verwendet sie das In-Memory-Repository. Im Docker-Compose-Setup speichert PostgreSQL seine Daten in einem Volume.

## Konsequenzen
Die App kann neu gestartet oder ersetzt werden, während die Noten im Datenbank-Volume erhalten bleiben. Alle App-Instanzen mit derselben Datenbankverbindung sehen dieselben Noten. Dafür muss PostgreSQL im persistenten Betrieb erreichbar sein. Tests können weiterhin ohne Datenbank laufen.
