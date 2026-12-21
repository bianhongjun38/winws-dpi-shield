<#
.SYNOPSIS
    Install hardened SYSTEM scheduled task WinwsDpiShield-Watchdog with binary-scoped Defender exclusions and NTFS ACL locking.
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
$ByedpiDir  = Join-Path $RepoRoot 'bin\byedpi'
$WinwsExe   = Join-Path $WinwsDir 'winws.exe'

if (-not (Test-Path $WinwsExe)) {
    throw "winws.exe not found at $WinwsExe. See bin\README.md."
}

Write-Host '[1/4] Stopping existing processes...'
Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
Get-Process -Name 'winws','ciadpi' -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
& sc.exe stop windivert 2>$null | Out-Null
Start-Sleep -Seconds 1

Write-Host '[2/4] Applying binary-only Defender exclusions...'
$sysFiles = Get-ChildItem -Path $WinwsDir -Filter '*.sys' -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName }
$exclusions = @($WinwsExe) + @($sysFiles)
Add-MpPreference -ExclusionPath $exclusions -ErrorAction SilentlyContinue

Write-Host '[3/4] Locking NTFS ACLs to prevent SYSTEM LPE...'
$curUser = "$env:USERDOMAIN\$env:USERNAME"
foreach ($dirPath in @($WinwsDir, $ByedpiDir)) {
    if (Test-Path $dirPath) {
        & icacls $dirPath /inheritance:r /grant:r 'NT AUTHORITY\SYSTEM:(OI)(CI)F' 'BUILTIN\Administrators:(OI)(CI)F' "${curUser}:(OI)(CI)RX" | Out-Null
    }
}
& icacls $WatchdogPy /inheritance:r /grant:r 'NT AUTHORITY\SYSTEM:F' 'BUILTIN\Administrators:F' "${curUser}:RX" | Out-Null

New-Item -ItemType Directory -Force -Path (Join-Path $RepoRoot 'logs') | Out-Null

Write-Host "[4/4] Registering SYSTEM scheduled task $TaskName..."
$argStr = "`"$WatchdogPy`" --config `"$ConfigPath`""
$action    = New-ScheduledTaskAction -Execute $PythonExe -Argument $argStr -WorkingDirectory $RepoRoot
$trigger   = New-ScheduledTaskTrigger -AtStartup
$principal = New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\SYSTEM' -LogonType ServiceAccount -RunLevel Highest
$settings  = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName
Write-Host "Done: $TaskName registered and started."
