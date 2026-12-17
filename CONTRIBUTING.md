# Mitarbeit & Branching-Strategie

Dieses Repository folgt dem **GitHub Flow**:
- Der Branch `main` ist stets stabil und auslieferbar.
- Jede Änderung erfolgt über einen kurzlebigen Branch (`feat/`, `feature/`, `fix/`, `ci/`, `docs/`).
- Vor dem Merge in `main` muss ein Pull Request erstellt werden.
- Commit-Messages folgen den Conventional-Commit-Konventionen (z. B. `feat:`, `fix:`, `docs:`).

## Selbstprüfung vor dem Merge

- Im Pull Request beschreiben, was geändert wurde und warum.
- Den Diff auf unbeabsichtigte Änderungen und Zugangsdaten prüfen.
- Bei Codeänderungen `make lint` und `make cov` ausführen.
- Erst mergen, wenn die erforderlichen GitHub-Checks grün sind.
