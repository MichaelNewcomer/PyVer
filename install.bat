@echo off
setlocal ENABLEDELAYEDEXPANSION

cls

echo.
echo  ======================================================
echo   PyVer Installer - Set up 'pyver' for use anywhere
echo  ======================================================
echo.

echo Step 1/5: Locating main script (PyVer.py)...
set "SCRIPT_DIR=%~dp0"
set "MAIN=%SCRIPT_DIR%PyVer.py"
if not exist "%MAIN%" (
  echo.
  echo  ERROR: Could not find PyVer.py next to this installer.
  echo  Looked for: "%MAIN%"
  echo  Make sure install.bat is in the same folder as PyVer.py, then run again.
  echo.
  pause
  exit /b 1
)
for %%I in ("%MAIN%") do set "MAIN=%%~fI"
echo   Found: "%MAIN%"

echo.
echo Step 2/5: Creating shims folder...
set "SHIMS=%USERPROFILE%\.PyVer\shims"
if not exist "%SHIMS%" (
  mkdir "%SHIMS%" 2>nul
  if errorlevel 1 (
    echo.
    echo  ERROR: Failed to create shims folder at "%SHIMS%".
    echo  Try running this installer from an elevated ^(Administrator^) prompt.
    echo.
    pause
    exit /b 1
  )
)
echo   Shims folder ready at: "%SHIMS%"

set "CONFIG_DIR=%USERPROFILE%\.PyVer"
set "CONFIG_FILE=%CONFIG_DIR%\config.json"
if not exist "%CONFIG_FILE%" (
  echo   Creating initial config.json...
  > "%CONFIG_FILE%" (
    echo {
    echo   "extra_search_paths": [],
    echo   "cached_versions": [],
    echo   "cache_timestamp": null,
    echo   "default_version": null,
    echo   "settings": {
    echo     "use_cache": true,
    echo     "cache_ttl_seconds": 86400,
    echo     "use_color": true
    echo   }
    echo }
  )
  echo   Config file created at: "%CONFIG_FILE%"
) else (
  echo   Config file already exists at: "%CONFIG_FILE%"
)
echo.
pause

echo.
echo Step 3/5: Creating pyver.bat shim...
> "%SHIMS%\pyver.bat" (
  echo @echo off
  echo setlocal
  echo where py ^>nul 2^>nul
  echo if %%errorlevel%%==0 ^(
  echo   py "%MAIN%" %%*
  echo   exit /b %%errorlevel%%
  echo ^)
  echo python "%MAIN%" %%*
  echo endlocal
)
if errorlevel 1 (
  echo.
  echo  ERROR: Could not write "%SHIMS%\pyver.bat".
  echo.
  pause
  exit /b 1
)
echo   Created: "%SHIMS%\pyver.bat"
echo.
pause

echo.
echo Step 4/5: Add shims to your PATH?
echo   This lets you run ^"pyver^" from any terminal.

echo   Target PATH entry: "%SHIMS%"

echo.
choice /M "Do you want the installer to add it to your user PATH now?"
if errorlevel 2 goto SKIP_PATH
echo   Updating user PATH via PowerShell...
set "TMPFILE=%TEMP%\pyver_path_update.txt"
del "%TMPFILE%" >nul 2>&1
powershell -NoProfile -Command ^
 "$shims = '%SHIMS%';" ^
 "$u = [Environment]::GetEnvironmentVariable('Path','User'); if([string]::IsNullOrEmpty($u)){ $u = '' }" ^
 "$parts = $u -split ';';" ^
 "if($parts -contains $shims){ 'ALREADY' | Out-File -Encoding ascii '%TMPFILE%' } else { [Environment]::SetEnvironmentVariable('Path', ($u.TrimEnd(';') + ';' + $shims), 'User'); 'ADDED' | Out-File -Encoding ascii '%TMPFILE%' }"
set "UPDATE="
if exist "%TMPFILE%" set /p UPDATE=<"%TMPFILE%"
if /I "%UPDATE%"=="ALREADY" (
  echo   PATH already contains the shims folder.
) else if /I "%UPDATE%"=="ADDED" (
  echo   Added shims folder to your user PATH.
) else (
  echo   Could not automatically update PATH.
  echo   You can add it manually: System Properties ^> Environment Variables ^> User PATH
  echo   Add: %SHIMS%
)
del "%TMPFILE%" >nul 2>&1
goto PATH_DONE
:SKIP_PATH
echo   Skipping PATH update by user choice.
:PATH_DONE

set "PATH=%PATH%;%SHIMS%"

echo.
echo Step 5/5: Final tips
if exist "%SystemRoot%\System32\where.exe" (
  where pyver >nul 2>nul && (
    echo   Test now:  pyver --about
  ) || (
    echo   Open a NEW terminal, then run:  pyver --about
  )
) else (
  echo   Open a NEW terminal, then run:  pyver --about
)

echo.
echo Next steps:

echo   - Run "pyver --switch" to pick your default Python.
  echo     This will create python.bat/python3.bat shims in this folder.
  echo   - Keep this path early in PATH for the shims to work:
  echo       %SHIMS%

echo.
choice /M "Open the shims folder now?"
if errorlevel 2 goto SKIP_OPEN
start "" "%SHIMS%"
:SKIP_OPEN

echo.
echo Done. Enjoy PyVer!

echo.
pause
endlocal
