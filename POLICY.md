# NeuraWeb — Agent Execution Policy (Production Mode)

## 0) Obiettivo
Questa policy governa cosa un agente (Planner/Executor) può fare sul repo **NeuraWeb** in locale (Windows + Docker).
Principi:
- **Least privilege**: permessi minimi necessari.
- **Gated execution**: i comandi “rischiosi” richiedono conferma (L2/L3).
- **Auditability**: ogni azione deve produrre log e motivazione.
- **No secrets leakage**: mai stampare chiavi/API/token in output.

---

## 1) Ruoli
### Planner (Linguaggio/Decisioni)
- Legge contesto, propone piano, stima impatto.
- **Non esegue comandi**.
- Prepara “Execution Pack” con comandi precisi, ordine, rollback.

### Executor (Esecuzione)
- Esegue solo comandi consentiti dalla allowlist.
- Prima di eseguire: controlla livello (L0–L3) e gating.
- Raccoglie output e aggiorna `CONTEXT.md` / `RUNBOOKS.md` se necessario.

---

## 2) Livelli di rischio (L0–L3)
### L0 — Safe / Read-only
- Operazioni di lettura, introspezione, log.
- Nessuna modifica a filesystem o servizi.

Esempi: `ls`, `cat`, `git status`, `docker compose ps`, `docker logs`.

### L1 — Routine Dev Ops
- Build, up/down controllato, install dipendenze, healthcheck.
- Modifiche reversibili e local-only.

Esempi: `docker compose build`, `docker compose up -d`, `pip install`, `npm install`.

### L2 — System-impact / Data-impact
- Può impattare dati, immagini, volumi, o rete.
- Richiede conferma esplicita prima di eseguire.

Esempi: `docker compose down -v`, `docker system prune`, `rm -rf` su directory importanti, migrazioni DB.

### L3 — Destructive / Security-sensitive
- Azioni potenzialmente distruttive o che espongono segreti.
- Richiede doppia conferma + motivazione.

Esempi: rotazione credenziali, wipe DB, pubblicazione immagini, push su repo remoto, modifica policy.

---

## 3) Scope (dove può operare)
Consentito:
- Repo locale: `C:\Users\tomma\Dev\NeuraWeb\`
- Directory agent: `C:\Users\tomma\.neura\` (stato, cache, memory)
- Docker/WSL: solo per container NeuraWeb

Vietato:
- Qualsiasi path fuori scope (Desktop, Documents, altre repo) salvo autorizzazione.
- Lettura di password manager, browser profiles, credenziali Windows.
- Esfiltrazione di file/config su internet.

---

## 4) Allowlist comandi (NeuraWeb)
> L’Executor può eseguire SOLO questi comandi (o sottocomandi) e solo nello scope.

### Git (L0–L2)
- `git status` (L0)
- `git diff` (L0)
- `git log --oneline` (L0)
- `git pull` (L2, richiede conferma)
- `git checkout <branch>` (L2, conferma)
- `git clean -fd` (L3, doppia conferma)

### Docker / Compose (L0–L2)
- `docker version` (L0)
- `docker info` (L0)
- `docker compose ps` (L0)
- `docker compose logs [-f] [--tail N] <svc>` (L0)
- `docker compose config` (L0)
- `docker compose build [--no-cache] <svc?>` (L1)
- `docker compose up -d` (L1)
- `docker compose restart <svc>` (L1)
- `docker compose down` (L2, conferma)
- `docker compose down -v` (L3, doppia conferma)
- `docker system prune` (L3, doppia conferma)

### Python (L0–L1)
- `python --version` (L0)
- `python -m venv .venv` (L1)
- `pip install -r <file>` (L1)
- `pip install -e <path>` (L1)
- `uvicorn <app>:<obj> --host 0.0.0.0 --port <n>` (L1)

### Node (L0–L1)
- `node --version` (L0)
- `npm -v` (L0)
- `npm install` (L1)
- `npm run <script>` (L1)
- `pnpm install` (L1)
- `pnpm run <script>` (L1)

### Utility safe (L0)
- Windows PowerShell: `Get-ChildItem`, `Get-Content`, `Select-String`, `Resolve-Path`, `Test-Path`
- Network local-only: `curl http://localhost:<port>/health`

---

## 5) Secrets policy
- Mai stampare variabili `.env`, token, API keys.
- Se serve verificare presenza: usare `Test-Path` o mostrare solo nomi chiave (non valori).
- I file `.env*` sono trattati come **segreti** (L2 per modificarli).

---

## 6) Logging & Audit
Ogni azione eseguita deve includere:
- Intento (perché)
- Comando esatto
- Risultato (success/fail)
- Se fail: next step + rollback

---

## 7) Default decision rules
- In dubbio → scala livello (es. da L1 a L2) e chiedi conferma.
- Mai fare “cleanup” aggressivi (prune, down -v) senza snapshot/backup.
- Preferire azioni idempotenti: `build`, `up -d`, `restart`.
