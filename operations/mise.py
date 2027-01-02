"""Manage development tools with mise."""

from pyinfra import host, state
from pyinfra.api import OperationError, operation

from facts.mise import MISE, MiseConfigs, MiseMissingTools


@operation()
def tools(config: str):
    """Install missing tools after mise loads the managed configuration."""
    # The binary and configuration may both be pending during a preview.
    if not state.is_executing:
        yield f"{MISE} install"
        return

    configs = host.get_fact(MiseConfigs)
    if not configs or config not in configs:
        raise OperationError(
            f"mise did not load {config}. Check ignored configs and MISE_CONFIG_DIR"
        )

    missing = host.get_fact(MiseMissingTools)
    if missing is None:
        raise OperationError("mise returned no tool listing")

    if missing:
        yield f"{MISE} install"
    else:
        host.noop("All configured mise tools are installed")
