from pyinfra import host

from ops.chezmoi import ChezmoiLink

_COMMON_FILES = (
    "dot_config/environment.d/90-ssh-agent.conf.tmpl",
    "dot_config/systemd/user/proton-pass-ssh-agent.path.tmpl",
    "dot_config/systemd/user/proton-pass-ssh-agent.service.tmpl",
    "private_dot_ssh/private_config.d/private_10-ssh-agent.conf.tmpl",
)
_ZSH_FILES = ("dot_config/zsh/conf.d/10-ssh-agent.zsh.tmpl",)

FILES = (*_COMMON_FILES, *_ZSH_FILES)


def link() -> ChezmoiLink:
    shell = host.data.default_shell or {}
    files = FILES if shell.get("name") == "zsh" else _COMMON_FILES
    return ChezmoiLink(
        files=files,
        data={"extra_ssh_agents": host.data.extra_ssh_agents},
    )
