#requires -version 5.1
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

# Keep the window open on any error and show a friendly message
trap {
    Write-Host "`nERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "If this window closes immediately, try running from a PowerShell prompt with:" -ForegroundColor Yellow
    Write-Host "  pwsh -NoProfile -ExecutionPolicy Bypass -File .\install.ps1" -ForegroundColor Yellow
    Read-Host "Press Enter to close"
    exit 1
}

function Prompt-YesNo {
    param(
        [string]$Title,
        [string]$Message,
        [bool]$DefaultYes = $true
    )
    try {
        $choices = @(
            New-Object System.Management.Automation.Host.ChoiceDescription '&Yes','Yes',
            New-Object System.Management.Automation.Host.ChoiceDescription '&No','No'
        )
        $defaultIndex = if ($DefaultYes) { 0 } else { 1 }
        $sel = $Host.UI.PromptForChoice($Title, $Message, $choices, $defaultIndex)
        return ($sel -eq 0)
    } catch {
        while ($true) {
            $defaultChar = if ($DefaultYes) { 'Y' } else { 'N' }
            $ans = Read-Host ("$Message [Y/N] (default: $defaultChar)")
            if ([string]::IsNullOrWhiteSpace($ans)) { return $DefaultYes }
            switch ($ans.Trim().ToLower()) {
                'y' { return $true }
                'n' { return $false }
                default { Write-Host 'Please answer Y or N.' -ForegroundColor Yellow }
            }
        }
    }
}

Write-Host "`n======================================================" -ForegroundColor Green
Write-Host   "  PyVer Installer (PowerShell) - use 'pyver' anywhere" -ForegroundColor Green
Write-Host "======================================================`n" -ForegroundColor Green

# Step 1: Locate PyVer.py next to this script
$scriptDir = Split-Path -Parent $PSCommandPath
$main = Join-Path $scriptDir 'PyVer.py'
Write-Host "Step 1/5: Locating main script (PyVer.py)..."
if (-not (Test-Path -LiteralPath $main)) {
    Write-Host "`nERROR: Could not find PyVer.py next to this installer." -ForegroundColor Red
    Write-Host "Looked for: $main"
    Write-Host "Make sure install.ps1 is in the same folder as PyVer.py, then run again.`n"
    exit 1
}
$main = (Resolve-Path -LiteralPath $main).Path
Write-Host "  Found: $main"

# Step 2: Create shims folder
Write-Host "`nStep 2/5: Creating shims folder..."
$shims = Join-Path $env:USERPROFILE '.PyVer\shims'
New-Item -ItemType Directory -Force -Path $shims | Out-Null
Write-Host "  Shims folder ready at: $shims"

# Create initial config.json if it doesn't exist
$configDir = Join-Path $env:USERPROFILE '.PyVer'
$configFile = Join-Path $configDir 'config.json'
if (-not (Test-Path -LiteralPath $configFile)) {
    Write-Host "  Creating initial config.json..."
    $initialConfig = @{
        extra_search_paths = @()
        cached_versions = @()
        cache_timestamp = $null
        default_version = $null
        settings = @{
            use_cache = $true
            cache_ttl_seconds = 86400
            use_color = $true
        }
    }
    $initialConfig | ConvertTo-Json -Depth 10 | Set-Content -Path $configFile -Encoding UTF8
    Write-Host "  Config file created at: $configFile"
} else {
    Write-Host "  Config file already exists at: $configFile"
}
Read-Host "Press Enter to continue"

# Step 3: Create pyver.bat shim
Write-Host "`nStep 3/5: Creating pyver.bat shim..."
$pyverBat = Join-Path $shims 'pyver.bat'
$batLines = @(
     '@echo off',
     'setlocal',
     'where py >nul 2>nul',
     'if %errorlevel%==0 (' ,
     ('  py "' + $main + '" %*'),
     '  exit /b %errorlevel%',
     ')',
     ('python "' + $main + '" %*'),
     'endlocal'
)
Set-Content -Path $pyverBat -Value $batLines -Encoding ASCII
Write-Host "  Created: $pyverBat"
Read-Host "Press Enter to continue"

# Step 4: Offer to add shims to user PATH
Write-Host "`nStep 4/5: Add shims to your PATH?"
Write-Host "  This lets you run 'pyver' from any terminal."
Write-Host "  Target PATH entry: $shims`n"

if (Prompt-YesNo -Title 'PATH Update' -Message "Add '$shims' to your user PATH?" -DefaultYes:$true) {
    Write-Host '  Updating user PATH...'
    $u = [Environment]::GetEnvironmentVariable('Path','User')
    if (-not $u) { $u = '' }
    $paths = $u -split ';' | Where-Object { $_ -and $_.Trim() -ne '' }
    $already = $false
    foreach ($p in $paths) {
        if ($p.Trim().ToLower() -eq $shims.Trim().ToLower()) { $already = $true; break }
    }
    if ($already) {
        Write-Host '  PATH already contains the shims folder.' -ForegroundColor Yellow
    }
    else {
        $newPath = ($u.TrimEnd(';'))
        if ($newPath) { $newPath += ';' }
        $newPath += $shims
        [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
        Write-Host '  Added shims folder to your user PATH.' -ForegroundColor Green
    }
}
else {
    Write-Host '  Skipping PATH update by user choice.' -ForegroundColor Yellow
}

# Make shims available in THIS session, too
$env:Path = "$env:Path;$shims"

# Step 5: Final tips
Write-Host "`nStep 5/5: Final tips"
try {
    $pyverInPath = (Get-Command pyver -ErrorAction SilentlyContinue) -ne $null
} catch { $pyverInPath = $false }
if ($pyverInPath) {
    Write-Host "  Test now:  pyver --about" -ForegroundColor Cyan
}
else {
    Write-Host "  Open a NEW terminal, then run:  pyver --about" -ForegroundColor Cyan
}

Write-Host "`nNext steps:"
Write-Host "  - Run 'pyver --switch' to pick your default Python."
Write-Host "    This will create python.bat/python3.bat shims in this folder."
Write-Host "  - Keep this path early in PATH for the shims to work:"
Write-Host "      $shims"

if (Prompt-YesNo -Title 'Open Folder' -Message 'Open the shims folder now?' -DefaultYes:$true) {
    Start-Process explorer.exe $shims
}

Write-Host "`nDone. Enjoy PyVer!`n" -ForegroundColor Green
Read-Host "Press Enter to close"
