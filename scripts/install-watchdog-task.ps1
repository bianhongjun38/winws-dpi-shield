<#
.SYNOPSIS
    Install hardened SYSTEM scheduled task WinwsDpiShield-Watchdog (supports both zapret2/winws2 and zapret/winws)
    with binary-scoped Defender exclusions and safe parent-inherited NTFS ACL locking.
#>
param(
    [string]$PythonExe = '',
    [string]$ConfigPath = '',
    [string]$TaskName = 'WinwsDpiShield-Watchdog',
    [switch]$AllowPlaceholder
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $PSScriptRoot
if (-not $PythonExe) {
    $cmd = Get-Command python.exe -ErrorAction SilentlyContinue
    if (-not $cmd) { throw 'python.exe not found in PATH; pass -PythonExe explicitly.' }
    $PythonExe = $cmd.Source
}
if (-not $ConfigPath) {
    $ConfigPath = Join-Path $RepoRoot 'config\watchdog.json'
}
if (-not (Test-Path $ConfigPath)) {
    throw "Config not found: $ConfigPath (copy config\watchdog.example.json to config\watchdog.json first)."
}

$cfgObj = Get-Content -Path $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
$primaryHost = [string]$cfgObj.primary_target.host
if (-not $AllowPlaceholder -and ([string]::IsNullOrWhiteSpace($primaryHost) -or $primaryHost.Trim() -eq '203.0.113.10')) {
    throw "primary_target.host in $ConfigPath is empty or still uses example placeholder (203.0.113.10). Edit config\watchdog.json with your real server IP/port first, or pass -AllowPlaceholder to override."
}

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    throw 'Please run this script in an elevated (Administrator) PowerShell session.'
}

$WatchdogPy = Join-Path $RepoRoot 'src\watchdog.py'
$WinwsDir   = Join-Path $RepoRoot 'bin\zapret'
$Winws2Dir  = Join-Path $RepoRoot 'bin\zapret2'
$ByedpiDir  = Join-Path $RepoRoot 'bin\byedpi'
$WinwsExe   = Join-Path $WinwsDir 'winws.exe'
$Winws2Exe  = Join-Path $Winws2Dir 'winws2.exe'

$hasV1 = Test-Path $WinwsExe
$hasV2 = (Test-Path $Winws2Exe) -and (Test-Path (Join-Path $Winws2Dir 'lua\zapret-lib.lua'))
if (-not $hasV1 -and -not $hasV2) {
    throw "Neither winws2.exe ($Winws2Exe + lua\) nor winws.exe ($WinwsExe) was found. See bin\README.md."
}

Write-Host '[1/4] Stopping existing processes...'
Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
Get-Process -Name 'winws','winws2','ciadpi' -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
& sc.exe stop windivert 2>$null | Out-Null
Start-Sleep -Seconds 1

Write-Host '[2/4] Applying binary-only Defender exclusions (winws2 + winws + WinDivert)...'
$exclusions = @()
if ($hasV1) { $exclusions += $WinwsExe }
if ($hasV2) { $exclusions += $Winws2Exe }
foreach ($d in @($WinwsDir, $Winws2Dir)) {
    if (Test-Path $d) {
        $exclusions += @(Get-ChildItem -Path $d -Filter '*.sys' -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
    }
}
if ($exclusions.Count -gt 0) {
    Add-MpPreference -ExclusionPath $exclusions -ErrorAction SilentlyContinue
}

Write-Host '[3/4] Locking NTFS ACLs safely (parent-only inheritance lock + child /reset)...'
$curUser = "$env:USERDOMAIN\$env:USERNAME"
foreach ($dirPath in @($WinwsDir, $Winws2Dir, $ByedpiDir)) {
    if (Test-Path $dirPath) {
        & takeown /F $dirPath /A /R /D Y 2>$null | Out-Null
        # IMPORTANT: Apply /inheritance:r with (OI)(CI) on the directory ONLY (never with /T),
        # then reset children so files cleanly inherit SYSTEM:F / Admins:F / User:RX without empty DACLs.
        & icacls $dirPath /inheritance:r /grant:r 'NT AUTHORITY\SYSTEM:(OI)(CI)F' 'BUILTIN\Administrators:(OI)(CI)F' "${curUser}:(OI)(CI)RX" | Out-Null
        & icacls "$dirPath\*" /reset /T /C 2>$null | Out-Null
    }
}
& icacls $WatchdogPy /inheritance:r /grant:r 'NT AUTHORITY\SYSTEM:F' 'BUILTIN\Administrators:F' "${curUser}:RX" | Out-Null

New-Item -ItemType Directory -Force -Path (Join-Path $RepoRoot 'logs') | Out-Null

Write-Host "[4/4] Registering SYSTEM scheduled task $TaskName..."
$argStr = "`"$WatchdogPy`" --config `"$ConfigPath`""
$action    = New-ScheduledTaskAction -Execute $PythonExe -Argument $argStr -WorkingDirectory $RepoRoot
$trigger   = New-ScheduledTaskTrigger -AtStartup
$principal = New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\SYSTEM' -LogonType ServiceAccount -RunLevel Highest
$settings  = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName
Write-Host "Done: $TaskName registered and started (winws2=$hasV2, winws=$hasV1)."
