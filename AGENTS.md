# Provisioning conventions

- `deploy.py` selects and orders tasks by host group. Keep nested task entrypoints
  independently runnable via the Justfile, including their prerequisites.
- `tasks/` reads host data and composes native pyinfra operations and tool-specific
  operations. Prefer module imports such as `from operations import mise`.
- `operations/` takes explicit typed arguments. Facts inspect state, `@operation`
  implements idempotent changes, `@deploy` composes operations and ordinary Python
  handles computation or control-host work. Propagate inspection failures.
- Follow pyinfra's module naming. Use lowercase resource functions such as
  `cosmic.theme()`, `tailscale.serve()` and `flatpak.packages()`. Use singular names
  for one resource and plural names for collections. Reserve PascalCase for facts
  such as `tailscale.ServeStatus`. Keep explicit actions such as `curl.install()`,
  `restic.initialize()` and `secrets.get()`. Give each operation a descriptive `name=`
  at the call site. Call native operations directly for package and service state.
  Reserve `@deploy` for cohesive groups of steps. Avoid forwarding wrappers.
- Import `flatpak` from `operations`. Its `packages()` delegates standard package
  handling to pyinfra and accepts `refs=` for .flatpakref URLs keyed by app ID.
  Keep desktop installations user-scoped and additive. Never patch pyinfra itself.
- `group_data/` holds shared declarations. `inventory.py` defines hosts and individual
  overrides. Preserve cohesive objects such as `desktop.cosmic`, `desktop.ghostty`
  and `restic_backup`. Keep tool constants with their implementations.
- `files/` holds static assets, `templates/` holds dynamic Jinja configuration with
  explicit inputs, and `scripts/` bootstraps machines.

## Ownership and checks

Install packages additively. Manage only declared files, routes and services.
Preserve persistent data and rotated OAuth credentials. Resolve secrets on demand
with `secrets.get(ref)` via the Bitwarden Secrets Manager SDK. Never log credentials
or expose file diffs. Keep initialization explicit and interactive login manual.
Never include backup initialization in an aggregate task.

Run `just check` after Python changes (Ruff and ty, max complexity 8, max statements 20).
Use `just --dry-run` to inspect recipe expansion offline. Both `just dry` and
`just run` contact real machines. Do not provision machines or access live backups
without explicit authorization. Facts and dry runs must leave target state unchanged.

## Agent skills

### Issue tracker

Local markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five canonical roles (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context (`GLOSSARY.md` + `docs/adr/` at the repo root). See `docs/agents/domain.md`.
