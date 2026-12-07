param(
    [Parameter(Mandatory = $true)] [string] $Python,
    [string] $Config = (Join-Path $env:LOCALAPPDATA 'Showrunner/Downloads/settings.json'),
    [string] $TaskName = 'Showrunner Downloads',
    [switch] $StartNow
)

$ErrorActionPreference = 'Stop'
$pythonPath = (Resolve-Path -LiteralPath $Python).Path
$configPath = (Resolve-Path -LiteralPath $Config).Path
$scriptPath = Join-Path $PSScriptRoot 'downloads.py'
$settings = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
$account = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$mode = $settings.mode
if (-not $mode) { $mode = 'next_day' }

if ($mode -eq 'next_day') {
    $triggers = @(
        (New-ScheduledTaskTrigger -Daily -At ([datetime]::Today))
        (New-ScheduledTaskTrigger -AtLogOn -User $account)
    )
} elseif ($mode -eq 'same_day') {
    $localTime = [datetime]::ParseExact($settings.time, 'HH:mm', [Globalization.CultureInfo]::InvariantCulture)
    $triggers = @(New-ScheduledTaskTrigger -Daily -At $localTime)
} else {
    throw 'Set mode to next_day or same_day.'
}

$arguments = '-I -B -X utf8 "{0}" --config "{1}" --apply --log' -f $scriptPath, $configPath
$action = New-ScheduledTaskAction -Execute $pythonPath -Argument $arguments -WorkingDirectory $PSScriptRoot
$options = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId $account -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $triggers -Settings $options -Principal $principal -Force | Out-Null
if ($StartNow) {
    Start-ScheduledTask -TaskName $TaskName
}
Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State
