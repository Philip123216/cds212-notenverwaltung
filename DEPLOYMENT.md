# Deployment-Runbook – Notenverwaltung (Grades Tracker)

Dieses Dokument beschreibt die Voraussetzungen, den Betrieb, die Verifikation und das Störungsmanagement für die **Notenverwaltung** (CDS212 DevOps Semesterprojekt).

- **Primäre Produktions-URL:** https://cds212-notenverwaltung.onrender.com
- **Zielplattform:** Render (PaaS, Free Tier, Region Frankfurt)

---

## A. Voraussetzungen

Bevor das Deployment durchgeführt werden kann, müssen folgende Konten und Tools vorhanden sein:

### Benötigte Konten
- **GitHub:** Zugriff auf das Repository `Philip123216/cds212-notenverwaltung`
- **Render:** Kostenloses Konto auf [render.com](https://render.com), verknüpft mit GitHub

### Lokale Werkzeuge (mit Prüfbefehl)
```bash
git --version      # erwartet: git version 2.x
docker --version   # erwartet: Docker version 24.x oder höher
curl --version     # erwartet: curl 7.x oder 8.x
python3 --version  # erwartet: Python 3.12.x mit venv
make --version
```

---

## B. Lokale Installation (Entwicklung)

Zur lokalen Ausführung und für Integrationstests:

```bash
# 1. Repository klonen & wechseln
git clone https://github.com/Philip123216/cds212-notenverwaltung.git
cd cds212-notenverwaltung

# 2. Virtuelle Umgebung einrichten
python3 -m venv .venv
source .venv/bin/activate
make install

# 3. Tests & Linter prüfen
make test
make lint

# 4. Lokal starten (Port 8000)
DATABASE_URL= DEBUG_METRICS=1 make run
```
**Lokale Verifikation im zweiten Terminal**
```bash
curl http://127.0.0.1:8000/health
# Erwartete Ausgabe: {"status":"ok","version":"0.0.0-dev"}
```

---

## C. Konfigurationsvariablen (12-Factor III)

Die folgenden Werte gelten für die Anwendung und den Render-Dienst.

| Variable | Standardwert | Geheim? | Beschreibung / Wirkung |
|---|---|---|---|
| `PORT` | `10000` (Render) | Nein | Auf `8000` setzen, passend zum festen Gunicorn-Bind im Dockerfile. Eine Änderung von `PORT` ändert den Startbefehl nicht. |
| `APP_VERSION` | `0.0.0-dev` | Nein | Versionsnummer, erscheint in `/health` und `/metrics` |
| `LOG_LEVEL` | `INFO` | Nein | Schwellwert für Logging (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `GUNICORN_WORKERS` | `1` | Nein | Anzahl Worker-Prozesse (im In-Memory-Betrieb zwingend `1`) |
| `DATABASE_URL` | *(leer)* | **Ja** | PostgreSQL-Verbindungsstring. Leer = In-Memory, gesetzt = Postgres |

> **Sicherheitsregel:** Geheimnisse wie `DATABASE_URL` gehören **niemals** ins Git-Repository (Datei `.env` ist in `.gitignore`). Auf Render werden sie unter *Environment Variables* als Secret eingetragen.

---

## D. Deployment-Schritte auf Render

Die vier erforderlichen GitHub-Checks müssen vor dem Merge bestehen. **Auto-Deploy → After CI Checks Pass** wartet nach dem Merge auf die erfolgreichen CI-Prüfungen des neuen `main`-Commits. Unter **Deploys** den automatischen Start und die Commit-ID prüfen. [render.yaml](render.yaml) basiert auf einem Export der Konfiguration und wurde mit dem Dashboard abgeglichen. Werte mit `sync: false` im Dashboard eintragen. Ein Commit der Exportdatei allein stellt keine Synchronisierung mit dem Dienst sicher.

### Einmalige Einrichtung einer eigenen Instanz

Im eigenen Fork unter **Actions** prüfen, ob der Workflow **CI** aktiv ist. Bei Bedarf aktivieren und über **Run workflow** für `main` starten. Erst wenn Ruff, beide Python-Jobs und der Image-Build erfolgreich sind, den Fork verbinden. Einen freien Dienstnamen wählen und die zugewiesene URL in Abschnitt E einsetzen.

1. Auf [dashboard.render.com](https://dashboard.render.com) einloggen.
2. Oben rechts auf **New +** $\to$ **Web Service** klicken.
3. Das eigene GitHub-Repository verbinden.
4. Folgende Einstellungen wählen:
   - **Name:** einen freien Namen wählen (bestehende Demo `cds212-notenverwaltung`)
   - **Region:** `Frankfurt (EU Central)`
   - **Branch:** `main`
   - **Root Directory:** *(leer lassen)*
   - **Runtime:** `Docker`
   - **Instance Type:** `Free`
5. **Environment Variables** hinzufügen:
   - `PORT` = `8000`
   - `APP_VERSION` = `1.0.0`
   - `LOG_LEVEL` = `INFO`
   - `GUNICORN_WORKERS` = `1`
6. Unter **Advanced**:
   - **Health Check Path:** `/health`
   - **Auto-Deploy:** After CI Checks Pass (gemäss `render.yaml`)
7. Auf **Deploy Web Service** klicken.

---

## E. Verifikation nach dem Deployment

In **Deploys** die Live-Commit-ID mit dem erwarteten Commit auf `main` vergleichen. In **Logs** den Gunicorn-Start auf Port 8000 kontrollieren. Beim ersten Aufruf nach einer Pause Zeit für den Kaltstart einplanen.

```bash
BASE_URL=https://cds212-notenverwaltung.onrender.com
curl -i --max-time 90 "$BASE_URL/health"
curl -i --max-time 90 "$BASE_URL/ready"
curl -fsS --max-time 90 "$BASE_URL/metrics" | grep notenverwaltung_info
```

Erwartet werden HTTP 200 mit `status=ok` und `status=ready` sowie dieselbe Version in `/health` und `notenverwaltung_info`. Erscheint zunächst eine HTML-Ladeseite, nach dem Kaltstart erneut prüfen. Die konfigurierte Versionsnummer kann bei mehreren Deployments gleich sein. Schreibtests nur lokal mit fiktiven Daten ausführen.

## F. Rollback

Der [protokollierte Test](docs/abnahme.md#render-rollback) zeigt den Wechsel zwischen zwei Commits mit derselben App-Version.

### Kurzfristig über das Render-Dashboard

1. Aktive Commit-ID, Fehlerbild und letzte funktionierende Version festhalten. Beim Neustart gehen In-Memory-Daten verloren. Konfiguration des Ziels prüfen.
2. Unter **Deploys** in der Zeile eines verfügbaren, stabilen Deployments **Rollback** wählen und mit **Rollback to this deploy** bestätigen. Fehlt ein geeignetes Artefakt, den Git-Weg verwenden.
3. Nach **Live** die Ziel-ID und alle Prüfungen aus Abschnitt E kontrollieren. Bei Problemen die Logs prüfen und den Dienst auf die letzte bekannte funktionierende Version bringen.
4. Ein [Dashboard-Rollback](https://render.com/docs/rollbacks) schaltet Auto-Deploy aus. Den Fehler auf `main` per PR beheben. Bei einem geplanten Test ohne Codefehler direkt zum aktuellen Stand zurückkehren.
5. Über **Manual Deploy → Deploy latest commit** den geprüften Stand von `main` ausrollen. Abschnitt E wiederholen und unter **Settings** Auto-Deploy wieder auf **After CI Checks Pass** setzen. Beim nächsten Merge den automatischen Start bestätigen.

### Dauerhafte Korrektur über Git

Von einem sauberen Arbeitsverzeichnis ausgehen. Zuerst den fehlerhaften Commit und dessen Eltern prüfen.

```bash
git switch main
git pull --ff-only
git log --oneline --parents -10
git switch -c fix/revert-deployment
```

Bei einem Einzelcommit `git revert <SHA>` verwenden. Bei einem Merge-Commit nur dann `git revert -m 1 <SHA>` verwenden, wenn der erste Elternteil den vorherigen Stand von `main` bezeichnet. Den Platzhalter ersetzen und genau eine Variante ausführen. Bei ungeklärten Konflikten mit `git revert --abort` abbrechen.

```bash
git diff main...HEAD
git push -u origin fix/revert-deployment
```

Pull Request nach `main` eröffnen, Rücknahme begründen, Diff und CI prüfen und nach grünen Checks mergen. Ist Auto-Deploy deaktiviert, Schritt 5 oben ausführen. Sonst den automatischen Deploy nach Abschnitt E prüfen.

> **Grenzen des Rollbacks:** Ein Rollback stellt den Codezustand wieder her. Datenbankmigrationen oder bereits in eine Datenbank geschriebene Daten werden dadurch nicht automatisch zurückgerollt.

---

## G. Troubleshooting (Störungsbehebung)

| Symptom | Ursache | Lösung |
|---|---|---|
| **Nach dem Merge bleibt die alte Revision live** | Der Lauf für `main` fehlt, läuft noch oder ist fehlgeschlagen. Nach einem Rollback kann Auto-Deploy deaktiviert sein. | In GitHub Actions den Lauf zum **Merge-Commit** prüfen. Bei Fehlern den betroffenen Job über einen PR korrigieren. Bei grüner CI in Render Repository, Branch `main`, **After CI Checks Pass** und **Events** prüfen. Dann Abschnitt E wiederholen. |
| **Deploy hängt / „No open ports detected“** | Der Prozess startet nicht oder lauscht auf einem unerwarteten Port. | In den Logs den Start von Gunicorn auf `0.0.0.0:8000` prüfen. Einen abweichenden Startbefehl korrigieren und `PORT=8000` setzen. |
| **Deploy bleibt unhealthy** | Prozess startet nicht oder falscher Prüfpfad. | Gunicorn-Logs, Port und Health Check Path `/health` kontrollieren. Abschnitt E wiederholen. |
| **/health 200, /ready 503** | Speicher momentan nicht verfügbar. | Logs und DB-Status prüfen. Bei PostgreSQL Erreichbarkeit und Konfiguration von `DATABASE_URL` kontrollieren, ohne den Wert auszugeben. Nach Behebung erneut `/ready` bis HTTP 200 prüfen. Bei einer fehlerhaften Änderung Abschnitt F verwenden. |
| **Erster Aufruf dauert 30–60 Sekunden** | Free-Tier **Cold Start**. Render legt inaktive Instanzen nach 15 Min. schlafen. | Mit dem Timeout aus Abschnitt E erneut prüfen. Bei wiederholtem Timeout die Logs prüfen. |
| **Geleaktes Secret im Git-Repo** | Eine `.env`-Datei wurde versehentlich committet und gepusht. | **Sofortiges Rotieren:** In der Datenbank/Cloud neues Passwort setzen! `git rm` reicht nicht. |

---

## H. Kontakt und Eskalation

- **Service Owner:** Philip Solinger (`@Philip123216`)
- **Eskalation:** Bei Störungen $> 30$ Minuten: Issue im GitHub-Repository eröffnen oder Benachrichtigung via Hochschul-Mail.
