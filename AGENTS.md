# Working on Dotfiles

This repo provisions Fedora workstations and servers with pyinfra. Keep the
desired state and execution order visible when reading a task top to bottom.

## Where changes belong

| Change | Location |
| --- | --- |
| Host names, groups and machine overrides | `inventory.py` |
| Shared defaults and application preferences | `group_data/` |
| Full deployment order and group selection | Root `deploy.py` |
| Package, file and service declarations | `tasks/` |
| Custom facts, operations and helpers | `lib/<app>.py` |
| Static files and templates | `files/<app>/` |
| Bootstrap and repository updates | `scripts/` |

Keep machine definitions first in `inventory.py`. Validate the target there.
Just passes the deployment file directly to pyinfra. Keep explicit
`local.include` calls in `deploy.py`. Select desktop tasks by group there.
Standalone desktop tasks assume the target has the required workstation data.
Keep the server check before backup operations. Keep development tools
available on both servers and workstations.

Solve actual machine requirements. Pass settings into libraries explicitly.
Keep `README.md` focused on running deployments.

## Writing tasks

- Make each task runnable on its own with its prerequisites. Add it to the
  full deployment only for routine provisioning. Persistent server user services
  assume `tasks/system.py` has enabled lingering.
- Group steps by application with short comments such as `# Visual Studio Code`
  and `# Zed`. Separate logical steps with blank lines. Name each operation.
- Prefer native pyinfra operations and facts. Batch packages and use simple
  loops for repeated declarations. Avoid wrappers that only forward arguments.
- Keep related settings nested, such as `host.data.desktop["cosmic"]` and
  `host.data.restic_backup`. Prefer small repetitions over merging defaults.
  Read required keys directly. Use empty collections for empty selections
  and let loops skip them.
- Copy static files with `files.put`. Render only `.j2` templates with explicit inputs.
- Import `flatpak` from `lib`. Use `flatpak.remote`, `flatpak.packages` and
  `flatpak.references` for user-scoped installs. Re-export native packages directly.

## Custom pyinfra code

- Follow upstream pyinfra conventions. Import modules with `from lib import tailscale`.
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
- Keep Syncthing synchronization separate from GUI access over Tailscale.
  Keep login, Syncthing GUI settings, pairing and private HTTPS setup manual.
  Preserve Caddy’s per-request authentication safeguard. Deployments must
  leave existing proxy services and Serve routes alone.
- Create Restic repositories manually. Provisioning must never initialize a repository.

## Verify changes offline

- Run `just check` after Python changes. Keep Ruff's complexity limit of 8.
  Choose function boundaries for clarity.
- Inspect recipe expansion with `just --dry-run run @local tasks/desktop/editors.py`.
  Test state-dependent behavior with mocked facts or local fixtures.
- Get explicit authorization before contacting targets, provisioning machines,
  accessing live secrets or inspecting backups. Even `just dry` connects to
  real machines and may resolve secrets. Report unverified runtime behavior.

## Project notes

Keep local issues in `.scratch/<feature>/`. Use `needs-triage`, `needs-info`,
`ready-for-agent`, `ready-for-human` or `wontfix` for triage. Keep shared
terminology in `GLOSSARY.md` and architecture decisions in `docs/adr/`.
