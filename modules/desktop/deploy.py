from pyinfra.api import deploy

from .tasks import apps, cosmic, editors, ghostty


@deploy("Desktop")
def apply():
    cosmic.apply()
    ghostty.apply()
    editors.apply()
    apps.apply()
