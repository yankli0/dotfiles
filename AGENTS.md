## Module layout & rules

```
modules/<name>/
  schema.py      what settings it expects (required)
  deploy.py      what it installs and runs (optional)
  dotfiles/      chezmoi source: config files (optional)
  assets/        other files that deploy.py uses, e.g. themes/fonts (optional)
core/            deploy-wide support and pyinfra operations
  collect.py     local Python: merges picked modules' dotfiles/ into build/<machine>/
  schema.py      local Python: validates picked modules' Settings via pydantic (STRICT)
  operations/    pyinfra operations & facts: check the host, then change it (@operation / FactBase / @deploy)
check.py         validates every host and test-applies dotfiles into a temp home
```

- If code defines custom pyinfra `@operation`, `FactBase`, or reusable `@deploy` helpers, it goes in `core/operations/`; if it prepares data or files locally beforehand, it goes directly in `core/`.

- A module needs a `schema.py` with a `Settings(TypedDict)` class (put `@with_config(STRICT)` on every nested `TypedDict`, and `NotRequired[...]` on optional keys). `deploy.py`, `dotfiles/`, and `assets/` are each optional.
- Every module with a `deploy.py` must be registered in `MODULES` in `deploy.py`; dotfiles-only modules need no `deploy.py` or registration.
- A file has one owner; `collect_dotfiles` stops on a clash.
- Edit files in `modules/`, never in `build/`.
- A template may use only settings that a picked module declares.
- List `system` first and `shell` early: later modules may need their tools.
- Run `just check` after changing schemas, settings, or templates; do not run `just run` without asking.

## Agent skills

### Issue tracker

Local markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five canonical roles (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context (`GLOSSARY.md` + `docs/adr/` at the repo root). See `docs/agents/domain.md`.
