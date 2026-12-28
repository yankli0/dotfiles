from pyinfra import host

from ops.chezmoi import ChezmoiLink

_COMMON_FILES = (
    "dot_config/fastfetch",
    "dot_config/mise",
    "dot_config/starship.toml",
    "dot_config/tmux",
)
_ZSH_FILES = ("dot_zshrc.tmpl",)

FILES = (*_ZSH_FILES, *_COMMON_FILES)


def link() -> ChezmoiLink:
    shell = host.data.default_shell or {}
    if shell.get("name") == "zsh":
        return ChezmoiLink(
            files=FILES,
            data={"zsh": {"plugins": shell.get("extra_packages") or []}},
        )
    return ChezmoiLink(files=_COMMON_FILES)
