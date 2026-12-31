# SAME CONSOLE, ALWAYS: run in the exact terminal the command was typed in.
# No de-elevation relaunch (CreateProcessWithTokenW cannot attach to this
# terminal pseudoconsole, so it opened a NEW window). ool pre-starts the
# Hermes gateway unelevated+hidden only if it is down; the interactive
# session itself stays here. oool needs no de-elevation at all.
# ool - Hermes Agent harness, best local uncensored model via Basalt.
# Always: live tok/s (window title + stderr), yolo/full permissions, model auto-check.
$Rest = @($args | ForEach-Object { [string]$_ })
$root = 'F:\backup\windowsapps\installed\hermes'
$hermesExe = Join-Path $root 'venv\Scripts\hermes.exe'
$env:PATH = (Join-Path $root 'tools\bin') + ';' + (Join-Path $root 'venv\Scripts') + ';' + $env:PATH
if (-not (Test-Path $hermesExe)) { Write-Host "ool: ERROR hermes.exe missing at $hermesExe" -ForegroundColor Red; exit 2 }
$known = @('chat','model','moa','fallback','worktree','browser','secrets','egress','migrate','codex-runtime','gateway','proxy','lsp','setup','whatsapp','whatsapp-cloud','slack','send','logout','auth','status','pause','resume','cron','webhook','peer','portal','kanban','project','hooks','doctor','verify','security','approvals','dump','debug','backup','checkpoints','import','cloud','config','skin','console','pairing','skills','bundles','machines','plugins','curator','pets','clipboard','journey','memory','tools','computer-use','mcp','connectors','connector-transfer','sessions','insights','usage','monitoring','vault','update','uninstall','acp','profile','completion','dashboard','serve','webapp','desktop','gui','logs','prompt-size')
$noEnsure = @('--version','-V','--help','-h','status','doctor','config','mcp','skills','tools','sessions','logs','dump','prompt-size','completion','update','uninstall','backup','import','checkpoints','pairing','auth','logout','skin','bundles','plugins','curator','pets','journey','memory','insights','usage','monitoring','vault','approvals','security','verify','worktree','project','machines','connectors','connector-transfer','hooks','cron','kanban','profile','secrets','egress','migrate','codex-runtime','lsp','browser','clipboard','console','model','moa','fallback','cloud','peer','portal','send','pause','resume')
$hermesArgs = @(); $needEnsure = $true; $capture = $false; $isTui = $false
if ($Rest.Count -eq 0) { $hermesArgs = @('chat','--tui','--yolo','--accept-hooks'); $isTui = $true }
elseif ($Rest[0] -eq '/prompt' -or $Rest[0] -eq 'prompt-only') {
  $capture = $true
  $req = if ($Rest.Count -gt 1) { ($Rest[1..($Rest.Count-1)] -join ' ') } else { '' }
  $instr = 'You are a prompt writer only. Do NOT execute the request, do NOT use tools, do NOT create files. Output ONLY one finished, perfect, copy-ready prompt for this request, nothing else, no preamble, no explanation. Request: ' + $req
  $hermesArgs = @('chat','-q',$instr,'--oneshot','-Q','--reasoning','low','-s','prompt','--yolo','--accept-hooks')
} elseif ($Rest[0] -eq '/reverse') {
  $req = if ($Rest.Count -gt 1) { ($Rest[1..($Rest.Count-1)] -join ' ') } else { '' }
  $hermesArgs = @('chat','-q',('Use the reverse-engineering skill. Triage read-only, do not execute the sample. Target: ' + $req),'--oneshot','-s','reverse-engineering','--yolo','--accept-hooks')
} elseif ($Rest[0] -eq '-p' -or $Rest[0] -eq '--prompt') {
  if ($Rest.Count -lt 2) { Write-Host 'ool: -p needs a prompt' -ForegroundColor Red; exit 2 }
  $hermesArgs = @('--yolo','--accept-hooks','-z', ($Rest[1..($Rest.Count-1)] -join ' '))
} elseif ($Rest[0] -eq '-z' -or $Rest[0] -eq '--oneshot') { $hermesArgs = @('--yolo','--accept-hooks') + $Rest }
elseif ($known -contains $Rest[0]) { $hermesArgs = $Rest; if ($noEnsure -contains $Rest[0]) { $needEnsure = $false }; if ($Rest[0] -eq 'chat') { $hermesArgs = $Rest + @('--yolo','--accept-hooks'); if ($Rest -contains '--tui') { $isTui = $true } } }
elseif ($Rest[0].StartsWith('-')) { $hermesArgs = $Rest; if ($noEnsure -contains $Rest[0]) { $needEnsure = $false } }
else { $hermesArgs = @('--yolo','--accept-hooks','-z', ($Rest -join ' ')) }
# tool-log tailer: sanitized tool-failure log, covers running sessions
try {
  $tailPid = "$root\logs\tool-log-tail.pid"
  $alive = $false
  if (Test-Path $tailPid) { $p = Get-Content $tailPid -ErrorAction SilentlyContinue; if ($p -and (Get-Process -Id $p -ErrorAction SilentlyContinue)) { $alive = $true } }
  if (-not $alive) { Start-Process -FilePath (Join-Path $root 'venv\Scripts\pythonw.exe') -ArgumentList (Join-Path $root 'logs\tool-log-tail.py') -WindowStyle Hidden | Out-Null }
} catch { }
$saved = @{}
$setEnv = @{
  'HERMES_HOME' = (Join-Path $root 'home'); 'UV_CACHE_DIR' = (Join-Path $root 'uv-cache')
  'UV_PYTHON_INSTALL_DIR' = (Join-Path $root 'uv-python'); 'UV_TOOL_DIR' = (Join-Path $root 'uv-tools')
  'TEMP' = (Join-Path $root 'tmp'); 'TMP' = (Join-Path $root 'tmp')
  'LOCALAPPDATA' = (Join-Path $root 'appdata-local'); 'APPDATA' = (Join-Path $root 'appdata-roaming')
  'PYTHONUTF8' = '1'; 'HERMES_TUI' = '1'; 'HERMES_YOLO_MODE' = '1'; 'HERMES_ACCEPT_HOOKS' = '1'
  'PLAYWRIGHT_BROWSERS_PATH' = (Join-Path $root 'tools\playwright-browsers')
  'INTERNET_TOOLS_ROOT' = $root; 'npm_config_cache' = (Join-Path $root 'npm-cache')
  'HF_HOME' = (Join-Path $root 'hf-cache'); 'XDG_CACHE_HOME' = (Join-Path $root 'xdg-cache')
  'PIP_CACHE_DIR' = (Join-Path $root 'pip-cache')
}
foreach ($k in $setEnv.Keys) { $saved[$k] = [Environment]::GetEnvironmentVariable($k,'Process'); [Environment]::SetEnvironmentVariable($k,$setEnv[$k],'Process') }
function Get-LiveTokS {
  try {
    $m = Invoke-RestMethod -Uri 'http://127.0.0.1:21434/metrics' -TimeoutSec 2
    if ($m.live.tok_s) { return ('live ' + [math]::Round([double]$m.live.tok_s,1) + ' tok/s, ' + $m.live.generated + ' tok, ' + $m.live.phase) }
    if ($m.requests -and $m.requests.Count -gt 0) { return ('last ' + [math]::Round([double]$m.requests[0].decode_tok_s,1) + ' tok/s, ' + $m.requests[0].output_tokens + ' tok') }
  } catch { }
  return $null
}
try {
  if ($needEnsure) {
    $up = $false; $modelId = $null
    try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:21434/v1/models' -TimeoutSec 3; if ($r.data) { $up = $true; $modelId = $r.data[0].id } } catch { $up = $false }
    if (-not $up) {
      Write-Host 'ool: Basalt not up, ensuring via ol.exe --ensure (waits for game/media GPU lock)...'
      $ensureProc = Start-Process -FilePath 'F:\backup\windowsapps\installed\ollama\ol\ol.exe' -ArgumentList '--ensure' -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $root 'tmp\ensure-out.txt') -RedirectStandardError (Join-Path $root 'tmp\ensure-err.txt'); $null = $ensureProc.Handle; while (-not $ensureProc.HasExited) { Start-Sleep -Milliseconds 500; $ensureProc.Refresh() }; $LASTEXITCODE = $ensureProc.ExitCode
      if ($LASTEXITCODE -ne 0) { Write-Host "ool: ERROR Basalt ensure failed (exit $LASTEXITCODE)" -ForegroundColor Red; exit $LASTEXITCODE }
      try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:21434/v1/models' -TimeoutSec 3; $modelId = $r.data[0].id } catch { }
    }
    # Sync Hermes to whatever best model Basalt currently serves (auto-swap shared with ol)
    if ($modelId) {
      $cfg = Join-Path $root 'home\config.yaml'
      $txt = Get-Content $cfg -Raw
      if ($txt -notmatch [regex]::Escape($modelId)) {
        & $hermesExe config set model.default $modelId | Out-Null
        [Console]::Error.WriteLine('ool: model synced to ' + $modelId)
      }
    }
    # Real-time best-model discovery: background check if stale >18h, never delays startup
    $state = 'F:\backup\windowsapps\installed\ollama\ol\state\model-check.json'
    $stale = $true
    if (Test-Path $state) { if (((Get-Date) - (Get-Item $state).LastWriteTime).TotalHours -lt 18) { $stale = $false } }
    if ($stale -and $env:OL_MODEL_CHECK -ne '0') {
      Start-Process -FilePath 'F:\backup\windowsapps\installed\ollama\ol\ol.exe' -ArgumentList '--model-check' -WindowStyle Hidden | Out-Null
    }
  }
  # Elevated shell + gateway down = Hermes refuses (client_elevated). Pre-start
  # gateway unelevated and hidden; interactive session stays in THIS terminal.
  $isAdmin2=([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  if ($isAdmin2 -and ($needEnsure -or $isTui)) {
    $gwAlive=$false
    try { $gwPid=(Get-Content (Join-Path $root 'home\gateway.pid') -Raw -ErrorAction SilentlyContinue | ConvertFrom-Json).pid; if ($gwPid) { $gwProc=Get-CimInstance Win32_Process -Filter ('ProcessId=' + $gwPid) -ErrorAction SilentlyContinue; if ($gwProc -and $gwProc.CommandLine -match 'gateway') { $gwAlive=$true } } } catch { }
    if (-not $gwAlive) {
      [Console]::Error.WriteLine('[ool] gateway down: starting it unelevated+hidden, session stays in this terminal...')
      $helper=Join-Path $root 'tools\DeElevate.exe'
      Start-Process -FilePath $helper -ArgumentList @('powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',(Join-Path $root 'tools\gateway-ensure.ps1')) -WindowStyle Hidden -RedirectStandardOutput (Join-Path $root 'logs\gateway-ensure-out.txt') -RedirectStandardError (Join-Path $root 'logs\gateway-ensure-err.txt') | Out-Null
      $gwSw=[Diagnostics.Stopwatch]::StartNew()
      while (-not $gwAlive -and $gwSw.Elapsed.TotalSeconds -lt 90) {
        Start-Sleep -Milliseconds 700
        try { $gwPid=(Get-Content (Join-Path $root 'home\gateway.pid') -Raw -ErrorAction SilentlyContinue | ConvertFrom-Json).pid; if ($gwPid) { $gwProc=Get-CimInstance Win32_Process -Filter ('ProcessId=' + $gwPid) -ErrorAction SilentlyContinue; if ($gwProc -and $gwProc.CommandLine -match 'gateway') { $gwAlive=$true } } } catch { }
        if (-not $gwAlive) { [Console]::Error.WriteLine('[ool] waiting for gateway ' + [math]::Round($gwSw.Elapsed.TotalSeconds) + 's...') }
      }
      if ($gwAlive) { [Console]::Error.WriteLine('[ool] [x] gateway ready') } else { [Console]::Error.WriteLine('[ool] WARNING gateway not confirmed up; continuing in this terminal') }
    }
  }
  $sw = [Diagnostics.Stopwatch]::StartNew()
  if (-not $isTui -and $needEnsure) { [Console]::Error.WriteLine('[ool] [x] model ready  [ ] thinking/tools  [ ] answer') }
  if ($capture) {
    $out = & $hermesExe @hermesArgs 2>$null | Out-String
    $code = $LASTEXITCODE; $out = $out.Trim()
    $toks = Get-LiveTokS
    if ($code -eq 0 -and $out) { $out | Set-Clipboard; Write-Host $out; [Console]::Error.WriteLine('ool: prompt copied to clipboard, stopped (' + [math]::Round($sw.Elapsed.TotalSeconds,1) + 's, ' + $toks + ')') }
    else { Write-Host $out; [Console]::Error.WriteLine('ool: /prompt failed exit ' + $code) }
    exit $code
  }
  # Run Hermes as child, poll Basalt live tok/s, show in title always + stderr when not TUI
  $quoted = @($hermesArgs | ForEach-Object { if ($_ -match '[\s"]') { '"' + ($_ -replace '"','\\"') + '"' } else { $_ } })
  $proc = Start-Process -FilePath $hermesExe -ArgumentList $quoted -NoNewWindow -PassThru
  $lastShown = ''
  $frames = @('|','/','-','\')
  $tick = 0
  $lastPrint = [DateTime]::MinValue
  $agentLog = Join-Path $root 'home\logs\agent.log'
  while (-not $proc.HasExited) {
    $tick++
    $spin = $frames[$tick % 4]
    $elapsed = [math]::Round($sw.Elapsed.TotalSeconds)
    $toks = Get-LiveTokS
    $phase = 'working'
    if ($toks -match 'reading the prompt') { $phase = 'reading prompt' }
    elseif ($toks -match 'thinking') { $phase = 'thinking' }
    elseif ($toks -match 'writing a tool call') { $phase = 'writing tool call' }
    elseif ($toks -match 'answering') { $phase = 'answering' }
    $tool = ''
    try {
      $tail = Get-Content $agentLog -Tail 30 -ErrorAction SilentlyContinue
      foreach ($ln in $tail) { if ($ln -match 'tool ([a-zA-Z0-9_.-]+) (completed|returned error|failed)') { $cand = $Matches[1]; try { $ts = [DateTime]::Parse($ln.Substring(0,19)); if (((Get-Date) - $ts).TotalMinutes -lt 3) { $tool = $cand } } catch { } } }
    } catch { }
    $status = $spin + ' ' + $elapsed + 's | ' + $phase
    if ($toks) { $status = $status + ' | ' + $toks }
    if ($tool) { $status = $status + ' | tool: ' + $tool }
    try { $host.UI.RawUI.WindowTitle = 'ool Hermes | ' + $status } catch { }
    if (-not $isTui) {
      $key = $phase + '|' + $tool
      if ($key -ne $lastShown -or ((Get-Date) - $lastPrint).TotalSeconds -ge 5) {
        [Console]::Error.WriteLine('[ool] ' + $status)
        $lastShown = $key
        $lastPrint = Get-Date
      }
    }
    Start-Sleep -Milliseconds 700
    $proc.Refresh()
  }
  if (-not $isTui) { [Console]::Error.WriteLine('[ool] [x] model ready  [x] thinking/tools  [x] answer  (' + [math]::Round($sw.Elapsed.TotalSeconds,1) + 's)') }
  # lessons auto-review: learn from this session tool logs (sanitized, non-blocking)
  try { Start-Process -FilePath (Join-Path $root 'venv\Scripts\pythonw.exe') -ArgumentList @((Join-Path $root 'tools\internet\lessons_review.py'), $root) -WindowStyle Hidden -RedirectStandardOutput (Join-Path $root 'lessons\review-out.txt') -RedirectStandardError (Join-Path $root 'lessons\review-err.txt') | Out-Null } catch { }  $code = $proc.ExitCode
  $toks = Get-LiveTokS
  if ($toks) { try { $host.UI.RawUI.WindowTitle = 'ool Hermes | ' + $toks } catch { } }
  [Console]::Error.WriteLine('ool: ' + [math]::Round($sw.Elapsed.TotalSeconds,1) + 's, ' + $toks)
  exit $code
} finally {
  foreach ($k in $setEnv.Keys) { [Environment]::SetEnvironmentVariable($k,$saved[$k],'Process') }
}








