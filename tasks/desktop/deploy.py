from pyinfra import local

local.include("tasks/desktop/cosmic.py")
local.include("tasks/desktop/ghostty.py")
local.include("tasks/desktop/editors.py")
local.include("tasks/desktop/apps.py")
