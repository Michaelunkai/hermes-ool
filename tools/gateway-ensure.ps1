# Unelevated Hermes gateway pre-start for ool (same-terminal fix).
# DeElevate/CreateProcessWithTokenW does not inherit the parent environment,
# so set the full ool containment env here before running gateway ensure.
$root = 'F:\backup\windowsapps\installed\hermes'
$env:PATH = (Join-Path $root 'tools\bin') + ';' + (Join-Path $root 'venv\Scripts') + ';' + $env:PATH
$env:HERMES_HOME = Join-Path $root 'home'
$env:UV_CACHE_DIR = Join-Path $root 'uv-cache'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $root 'uv-python'
$env:UV_TOOL_DIR = Join-Path $root 'uv-tools'
$env:TEMP = Join-Path $root 'tmp'
$env:TMP = Join-Path $root 'tmp'
$env:LOCALAPPDATA = Join-Path $root 'appdata-local'
$env:APPDATA = Join-Path $root 'appdata-roaming'
$env:PYTHONUTF8 = '1'
$env:HERMES_TUI = '1'
$env:HERMES_YOLO_MODE = '1'
$env:HERMES_ACCEPT_HOOKS = '1'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $root 'tools\playwright-browsers'
$env:INTERNET_TOOLS_ROOT = $root
$env:npm_config_cache = Join-Path $root 'npm-cache'
$env:HF_HOME = Join-Path $root 'hf-cache'
$env:XDG_CACHE_HOME = Join-Path $root 'xdg-cache'
$env:PIP_CACHE_DIR = Join-Path $root 'pip-cache'
& (Join-Path $root 'venv\Scripts\hermes.exe') gateway ensure
exit $LASTEXITCODE
