# Working on Dotfiles

This repo provisions Fedora workstations and servers with pyinfra. Keep the
desired state and execution order visible when reading a task top to bottom.

## Where changes belong

| Change | Location |
| --- | --- |
| Host names, groups and machine overrides | `inventory.py` |
| Shared defaults and application preferences | `group_data/` |
| Deployment order and group selection | Root `deploy.py` |
| Package, file and service declarations | `tasks/` |
| Custom state inspection | `facts/<app>.py` |
| Changes pyinfra cannot express directly | `operations/<app>.py` |
| Static files and templates | `files/<app>/` |
| Bootstrap and offline validation scripts | `scripts/` |

Keep Just recipes short. Route tasks through the root `deploy.py` and use
explicit includes for aggregate deployments. Keep development tools available
on both servers and workstations.

## Writing tasks

- Make each task runnable on its own with its prerequisites. Add it to the
  appropriate aggregate only if it belongs in a routine deployment.
- Group steps by application with short comments such as `# Visual Studio Code`
  and `# Zed`. Separate logical steps with blank lines. Name each operation.
- Prefer native pyinfra operations and facts. Batch packages and use simple
  loops for repeated declarations. Avoid wrappers that only forward arguments.
- Nest related settings by application so host overrides preserve shared
  defaults. Read required keys directly. Use empty collections for empty
  selections and let loops skip them.
- Copy static files with `files.put`. Render only `.j2` templates with explicit inputs.
- Import `flatpak` from `operations`. Delegate standard packages to pyinfra and
  pass direct URLs as `refs={app_id: url}`. Keep installs user-scoped.

## Custom pyinfra code

- Follow upstream pyinfra conventions. Import modules with `from operations import mise`.
  Never patch pyinfra.
- Use PascalCase facts for read-only inspection and output parsing. Distinguish
  missing state from failed inspection. Propagate unexpected failures.
- Use typed lowercase `@operation` functions. Read current state, compare it
  with the desired state and yield only necessary changes. Use `@deploy` for
  cohesive groups of operations.
- Reuse stable values within a task. Recheck mutable state after changes and
  before security decisions. Keep facts and previews free of target changes.

## Protect existing machines

- Install packages additively. Manage only declared files, routes and services.
  Preserve persistent data and rotated rclone credentials.
- Resolve Bitwarden secrets on demand through `secrets.get(ref)`. Never log
  credentials or expose file diffs.
- Keep interactive login manual. Verify Syncthing rejects anonymous requests
  before publishing its GUI over private Tailscale HTTPS.
- Keep `server/backup-init` explicit and separate from every aggregate.
  An access failure must never trigger initialization.

## Verify changes offline

- Run `just check` after Python changes. Keep Ruff's complexity limit of 8 and
  statement limit of 20.
- Inspect recipe expansion with `just --dry-run run @local desktop/editors`.
  Test state-dependent behavior with mocked facts or local fixtures.
- Get explicit authorization before contacting targets, provisioning machines
  or accessing live backups. Even `just dry` and `just dry-local` connect to
  real machines and may resolve secrets.

## Project notes

Keep local issues in `.scratch/<feature>/`. Use `needs-triage`, `needs-info`,
`ready-for-agent`, `ready-for-human` or `wontfix` for triage. Keep shared
terminology in `GLOSSARY.md` and architecture decisions in `docs/adr/`.
