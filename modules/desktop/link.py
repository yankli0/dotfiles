from pyinfra import host

from ops.chezmoi import ChezmoiLink

FILES = (
    "dot_config/ghostty/config.tmpl",
)


def link() -> ChezmoiLink:
    theme = ((host.data.desktop or {}).get("ghostty") or {}).get("theme", "")
    return ChezmoiLink(
        files=FILES,
        data={
            "ghostty": {"theme": theme},
        },
    )
