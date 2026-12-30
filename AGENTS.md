## Layout & rules

```
inventory.py       pyinfra inventory (`workstations` / `servers`) + per-host data
group_data/        group defaults (`all.py`, `workstations.py`, `servers.py`)
deploy.py          main entrypoint: includes `tasks/` based on `host.groups`
tasks/             runnable pyinfra task files (`system.py`, `shell.py`, `desktop/deploy.py`, `server/deploy.py`, …)
templates/         config files & `.j2` templates rendered via `files.template()` / `files.put()`
files/             static asset bundles synced via `files.sync()` / `files.put()` (e.g. `files/cosmic-themes/`)
operations/        custom pyinfra `@operation`, `FactBase`, `@deploy` helpers + `secrets.py`
```

- Keep the repo idiomatic pyinfra: read settings directly from `host.data` in `tasks/` and `templates/`, and select tasks via `host.groups` in `deploy.py`.
- Put reusable `@operation`, `FactBase`, and `@deploy` helpers in `operations/`; keep secret resolution (`secret("<scheme>://<path>")`) in `operations/secrets.py`.
- Run `just check` (Ruff + ty, including `max-statements = 20` and `max-complexity = 8`) after Python changes.
- Do not run `just run` without asking.

## Agent skills

### Issue tracker

Local markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five canonical roles (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context (`GLOSSARY.md` + `docs/adr/` at the repo root). See `docs/agents/domain.md`.
