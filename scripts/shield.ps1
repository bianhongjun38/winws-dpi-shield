<#
.SYNOPSIS
    Unified management CLI for winws-dpi-shield (init / import / test / status / install / uninstall).
.EXAMPLE
    .\scripts\shield.ps1 init
    .\scripts\shield.ps1 import
    .\scripts\shield.ps1 test
    .\scripts\shield.ps1 status
    .\scripts\shield.ps1 install -WithBridge -WithDoH
    .\scripts\shield.ps1 uninstall
#>
param(
    [Parameter(Position = 0)]
    [ValidateSet('help', 'init', 'import', 'test', 'status', 'install', 'uninstall')]
    [string]$Action = 'help',
    [string]$ProfilePath = '',
    [switch]$Auto,
    [switch]$WithBridge,
    [switch]$WithDoH,
    [string]$InterfaceAlias = 'WLAN'
)

$ErrorActionPreference = 'Stop'
$RepoRoot   = Split-Path -Parent $PSScriptRoot
$CfgDir     = Join-Path $RepoRoot 'config'
$LogsDir    = Join-Path $RepoRoot 'logs'
$WatchCfg   = Join-Path $CfgDir 'watchdog.json'
$WatchEx    = Join-Path $CfgDir 'watchdog.example.json'
$PoolCfg    = Join-Path $CfgDir 'cf-pool.json'
$PoolEx     = Join-Path $CfgDir 'cf-pool.example.json'
$WinwsDir   = Join-Path $RepoRoot 'bin\zapret'
$Winws2Dir  = Join-Path $RepoRoot 'bin\zapret2'
$ByedpiDir  = Join-Path $RepoRoot 'bin\byedpi'
$WinwsExe   = Join-Path $WinwsDir 'winws.exe'
$Winws2Exe  = Join-Path $Winws2Dir 'winws2.exe'
$Winws2Lua  = Join-Path $Winws2Dir 'lua\zapret-lib.lua'
$CiadpiExe  = Join-Path $ByedpiDir 'ciadpi.exe'
$WatchdogPy = Join-Path $RepoRoot 'src\watchdog.py'
$ExtractPy  = Join-Path $RepoRoot 'src\extract_nodes.py'
$LogFile    = Join-Path $LogsDir 'watchdog.log'
$StatusFile = Join-Path $LogsDir 'watchdog-status.json'

$WatchTaskName  = 'WinwsDpiShield-Watchdog'
$BridgeTaskName = 'WinwsDpiShield-CRLFBridge'

function Get-PythonPath {
    $cmd = Get-Command python.exe -ErrorAction SilentlyContinue
    if (-not $cmd) { throw 'python.exe not found in PATH.' }
    return $cmd.Source
}

function Test-ReadableFile {
    param([string]$Path)
    if (-not (Test-Path $Path)) { return $false }
    try {
        $fs = [System.IO.File]::OpenRead($Path)
        $fs.Close()
        return $true
    } catch {
        return $false
    }
}

function Test-IsPlaceholderHost {
    param([string]$Path)
    if (-not (Test-Path $Path)) { return $true }
    try {
        $obj = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $h = [string]$obj.primary_target.host
        return ([string]::IsNullOrWhiteSpace($h) -or $h.Trim() -eq '203.0.113.10')
    } catch {
        return $true
    }
}

function Show-Help {
    Write-Host ''
    Write-Host 'winws-dpi-shield unified CLI (v1.4.0 dual-engine)' -ForegroundColor Cyan
    Write-Host '-------------------------------------------------'
    Write-Host '  .\scripts\shield.ps1 init       Copy config templates and check winws2 / winws / byedpi binaries'
    Write-Host '  .\scripts\shield.ps1 import     Auto-extract Clash/airport nodes into watchdog.json & airport-ips.txt'
    Write-Host '  .\scripts\shield.ps1 test       Dry-run config & command lines (+ probe-once if configured)'
    Write-Host '  .\scripts\shield.ps1 status     Show task, process, WinDivert, status snapshot & recent log'
    Write-Host '  .\scripts\shield.ps1 install    Install SYSTEM watchdog (optional: -WithBridge -WithDoH)'
    Write-Host '  .\scripts\shield.ps1 uninstall  Stop tasks/driver and restore NTFS ACLs (Admin required)'
    Write-Host ''
    Write-Host 'Optional flags for import:'
    Write-Host '  -ProfilePath <file>      Path to Clash YAML or share-links text file'
    Write-Host '  -Auto                    Auto-pick newest profile and best TLS node'
    Write-Host ''
    Write-Host 'Optional flags for install:'
    Write-Host '  -WithBridge              Also register user-mode CRLF bridge (127.0.0.1:18880)'
    Write-Host '  -WithDoH                 Also enable Windows 11 system-level DoH'
    Write-Host '  -InterfaceAlias <name>   Network adapter alias for DoH (default: WLAN)'
    Write-Host ''
}

switch ($Action) {
    'help' {
        Show-Help
    }

    'init' {
        Write-Host '[1/2] Preparing local config files...' -ForegroundColor Cyan
        if (-not (Test-Path $WatchCfg)) {
            Copy-Item -Path $WatchEx -Destination $WatchCfg
            Write-Host "  Created: $WatchCfg" -ForegroundColor Green
        } else {
            Write-Host "  Kept existing: $WatchCfg"
        }
        if (-not (Test-Path $PoolCfg)) {
            Copy-Item -Path $PoolEx -Destination $PoolCfg
            Write-Host "  Created: $PoolCfg" -ForegroundColor Green
        } else {
            Write-Host "  Kept existing: $PoolCfg"
        }
        New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null

        Write-Host '[2/2] Checking upstream binaries...' -ForegroundColor Cyan
        $winws2Ok = (Test-ReadableFile $Winws2Exe) -and (Test-ReadableFile $Winws2Lua)
        $winwsOk  = Test-ReadableFile $WinwsExe
        $ciadpiOk = Test-ReadableFile $CiadpiExe
        Write-Host ("  bin\zapret2\winws2.exe : " + $(if ($winws2Ok) { 'OK (recommended v2 engine)' } else { 'MISSING (optional/recommended, see bin\README.md)' })) -ForegroundColor $(if ($winws2Ok) { 'Green' } else { 'Yellow' })
        Write-Host ("  bin\zapret\winws.exe   : " + $(if ($winwsOk)  { 'OK (v1 fallback engine)' } else { 'MISSING (see bin\README.md)' })) -ForegroundColor $(if ($winwsOk) { 'Green' } else { 'Yellow' })
        Write-Host ("  bin\byedpi\ciadpi.exe  : " + $(if ($ciadpiOk) { 'OK (L7 orthogonal backup)' } else { 'MISSING (optional L7 backup, see bin\README.md)' })) -ForegroundColor $(if ($ciadpiOk) { 'Green' } else { 'Yellow' })

        Write-Host ''
        Write-Host 'Next steps:' -ForegroundColor Cyan
        Write-Host '  1. Run .\scripts\shield.ps1 import (or edit config\watchdog.json primary_target).'
        if (-not $winws2Ok -and -not $winwsOk) {
            Write-Host '  2. Download zapret2 (into bin\zapret2\) and/or zapret (into bin\zapret\) per bin\README.md.'
            Write-Host '  3. Run: .\scripts\shield.ps1 test'
        } else {
            Write-Host '  2. Run: .\scripts\shield.ps1 test'
        }
        Write-Host '  4. Run in Administrator PowerShell: .\scripts\shield.ps1 install'
    }

    'import' {
        $py = Get-PythonPath
        if (-not (Test-Path $WatchCfg)) {
            Copy-Item -Path $WatchEx -Destination $WatchCfg
            Write-Host "Created: $WatchCfg" -ForegroundColor Green
        }
        $pyArgs = @($ExtractPy, '--config', $WatchCfg, '--apply')
        if ($ProfilePath) {
            $pyArgs += @('--file', $ProfilePath)
        }
        if ($Auto) {
            $pyArgs += '--auto'
        }
        & $py @pyArgs
        exit $LASTEXITCODE
    }

    'test' {
        $py = Get-PythonPath
        $cfgToUse = if (Test-Path $WatchCfg) { $WatchCfg } else { $WatchEx }
        $winws2Ok = (Test-ReadableFile $Winws2Exe) -and (Test-ReadableFile $Winws2Lua)
        Write-Host "[1/2] Binary & config check (using $(Split-Path -Leaf $cfgToUse))..." -ForegroundColor Cyan
        Write-Host ("  config file            : " + $(if (Test-Path $WatchCfg) { 'config\watchdog.json' } else { 'config\watchdog.example.json (template)' }))
        Write-Host ("  bin\zapret2\winws2.exe : " + $(if ($winws2Ok) { 'OK' } else { 'MISSING / UNREADABLE' }))
        Write-Host ("  bin\zapret\winws.exe   : " + $(if (Test-ReadableFile $WinwsExe) { 'OK' } else { 'MISSING / UNREADABLE' }))
        Write-Host ("  bin\byedpi\ciadpi.exe  : " + $(if (Test-ReadableFile $CiadpiExe) { 'OK' } else { 'MISSING / UNREADABLE' }))
        Write-Host ''
        Write-Host '[2/2] Running watchdog dry-run...' -ForegroundColor Cyan
        & $py $WatchdogPy --config $cfgToUse --dry-run
        if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
        }

        if ((Test-Path $WatchCfg) -and (-not (Test-IsPlaceholderHost -Path $WatchCfg))) {
            Write-Host ''
            Write-Host '[probe] Running single live probe against config\watchdog.json...' -ForegroundColor Cyan
            & $py $WatchdogPy --config $WatchCfg --probe-once
        } else {
            Write-Host ''
            Write-Host '[probe] Skipped (config\watchdog.json missing or still using example placeholder 203.0.113.10).' -ForegroundColor Yellow
        }
    }

    'status' {
        Write-Host '=== winws-dpi-shield Status ===' -ForegroundColor Cyan

        Write-Host '[Scheduled Tasks]'
        foreach ($tn in @($WatchTaskName, $BridgeTaskName)) {
            $t = Get-ScheduledTask -TaskName $tn -ErrorAction SilentlyContinue
            if ($t) {
                Write-Host ("  {0,-28} : {1}" -f $tn, $t.State)
            } else {
                Write-Host ("  {0,-28} : not installed" -f $tn)
            }
        }

        Write-Host '[Processes]'
        foreach ($pn in @('winws2', 'winws', 'ciadpi')) {
            $procs = @(Get-Process -Name $pn -ErrorAction SilentlyContinue)
            if ($procs.Count -gt 0) {
                $pids = ($procs | ForEach-Object { $_.Id }) -join ', '
                Write-Host ("  {0,-28} : running (PID: {1})" -f $pn, $pids)
            } else {
                Write-Host ("  {0,-28} : not running" -f $pn)
            }
        }

        Write-Host '[WinDivert Driver]'
        $scOut = & sc.exe query windivert 2>&1
        $stateLine = $scOut | Select-String -Pattern 'STATE\s*:' | Select-Object -First 1
        if ($stateLine) {
            Write-Host ("  " + $stateLine.Line.Trim())
        } else {
            Write-Host '  not loaded'
        }

        if (Test-Path $StatusFile) {
            Write-Host '[Status Snapshot]'
            try {
                $st = Get-Content -Path $StatusFile -Raw -Encoding UTF8 | ConvertFrom-Json
                Write-Host ("  updated={0} engine={1} strategy=#{2} rotations={3} src_ip={4}" -f $st.updated_at, $st.engine, $st.strategy_idx, $st.rotations, $st.direct_src_ip)
                if ($st.summary) { Write-Host ("  summary: " + $st.summary) }
            } catch {
                Write-Host "  (unreadable status snapshot)"
            }
        }

        Write-Host '[Recent Watchdog Log]'
        if (Test-Path $LogFile) {
            Get-Content -Path $LogFile -Tail 10 -Encoding UTF8 | ForEach-Object { Write-Host "  $_" }
        } else {
            Write-Host "  no log file at $LogFile"
        }
    }

    'install' {
        & (Join-Path $PSScriptRoot 'install-watchdog-task.ps1')
        if ($WithBridge) {
            & (Join-Path $PSScriptRoot 'install-bridge-task.ps1')
        }
        if ($WithDoH) {
            & (Join-Path $PSScriptRoot 'configure-doh.ps1') -InterfaceAlias $InterfaceAlias
        }
    }

    'uninstall' {
        $isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
        if (-not $isAdmin) {
            throw 'Please run uninstall in an elevated (Administrator) PowerShell session.'
        }

        Write-Host '[1/3] Removing scheduled tasks...' -ForegroundColor Cyan
        foreach ($tn in @($WatchTaskName, $BridgeTaskName)) {
            $t = Get-ScheduledTask -TaskName $tn -ErrorAction SilentlyContinue
            if ($t) {
                Stop-ScheduledTask -TaskName $tn -ErrorAction SilentlyContinue
                Unregister-ScheduledTask -TaskName $tn -Confirm:$false -ErrorAction SilentlyContinue
                Write-Host "  Removed task: $tn"
            } else {
                Write-Host "  Task not present: $tn"
            }
        }

        Write-Host '[2/3] Stopping processes and WinDivert driver...' -ForegroundColor Cyan
        Get-Process -Name 'winws', 'winws2', 'ciadpi' -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
        & sc.exe stop windivert 2>$null | Out-Null

        Write-Host '[3/3] Restoring inherited NTFS ACLs...' -ForegroundColor Cyan
        foreach ($dirPath in @($WinwsDir, $Winws2Dir, $ByedpiDir)) {
            if (Test-Path $dirPath) {
                & takeown /F $dirPath /A /R /D Y 2>$null | Out-Null
                & icacls $dirPath /reset /T /C | Out-Null
                Write-Host "  Reset ACL: $dirPath"
            }
        }
        if (Test-Path $WatchdogPy) {
            & icacls $WatchdogPy /reset | Out-Null
            Write-Host "  Reset ACL: $WatchdogPy"
        }

        Write-Host 'Done: winws-dpi-shield uninstalled and permissions restored.' -ForegroundColor Green
    }
}
