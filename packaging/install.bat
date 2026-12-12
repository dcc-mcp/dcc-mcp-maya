@echo off
setlocal

echo =========================================
echo  DCC Buddy for Maya Installer
echo =========================================
echo.

REM -- Resolve module directory (this script lives inside it) --
set "MODULE_DIR=%~dp0"
if "%MODULE_DIR:~-1%"=="\" set "MODULE_DIR=%MODULE_DIR:~0,-1%"

REM -- Read version from pre-generated .mod file --
set "VERSION=unknown"
for /f "tokens=5" %%v in ('findstr /r "^+ MAYAVERSION" "%MODULE_DIR%\dcc_mcp_maya.mod"') do (
    set "VERSION=%%v"
)
echo  Version: %VERSION%
echo  Module:  %MODULE_DIR%
echo.

REM -- Generate .mod with absolute path to Maya modules dir --
set "MOD_DEST=%USERPROFILE%\Documents\maya\modules"
if not exist "%MOD_DEST%" mkdir "%MOD_DEST%"

REM -- Remove the legacy descriptor so Maya cannot resolve the old module first --
set "LEGACY_MOD_FILE=%MOD_DEST%\dcc-mcp-maya.mod"
if exist "%LEGACY_MOD_FILE%" (
    del /q "%LEGACY_MOD_FILE%"
    echo  Removed legacy module descriptor %LEGACY_MOD_FILE%
)

(
for %%Y in (2022 2023 2024 2025 2026) do (
    echo + MAYAVERSION:%%Y PLATFORM:win64 dcc_mcp_maya %VERSION% %MODULE_DIR%
    if "%%Y"=="2022" (
        echo PYTHONPATH+:=python37
    ) else (
        echo PYTHONPATH+:=python
    )
    echo PLUG_IN_PATH+:=plug-ins
)
) > "%MOD_DEST%\dcc_mcp_maya.mod"

echo  Generated %MOD_DEST%\dcc_mcp_maya.mod

REM -- Deploy userSetup.py --
set "SCRIPTS_DEST=%USERPROFILE%\Documents\maya\scripts"
if not exist "%SCRIPTS_DEST%" mkdir "%SCRIPTS_DEST%"

set "USERSETUP_DEST=%SCRIPTS_DEST%\userSetup.py"
set "PACKAGED_HOOK=%MODULE_DIR%\scripts\userSetup.py"
set "HOOK_MANAGER=%MODULE_DIR%\scripts\manage_user_setup.py"

REM -- Locate a Python interpreter to run the managed-hook updater. --
REM    Maya's bundled mayapy is preferred: every host that can run this
REM    adapter already has it, so an in-place upgrade never depends on a
REM    separate Python being on PATH.
set "HOOK_PY="
if exist "%ProgramFiles%\Autodesk\Maya2026\bin\mayapy.exe" set "HOOK_PY=%ProgramFiles%\Autodesk\Maya2026\bin\mayapy.exe"
if exist "%ProgramFiles%\Autodesk\Maya2025\bin\mayapy.exe" set "HOOK_PY=%ProgramFiles%\Autodesk\Maya2025\bin\mayapy.exe"
if exist "%ProgramFiles%\Autodesk\Maya2024\bin\mayapy.exe" set "HOOK_PY=%ProgramFiles%\Autodesk\Maya2024\bin\mayapy.exe"
if exist "%ProgramFiles%\Autodesk\Maya2023\bin\mayapy.exe" set "HOOK_PY=%ProgramFiles%\Autodesk\Maya2023\bin\mayapy.exe"
if exist "%ProgramFiles%\Autodesk\Maya2022\bin\mayapy.exe" set "HOOK_PY=%ProgramFiles%\Autodesk\Maya2022\bin\mayapy.exe"

if defined HOOK_PY (
    "%HOOK_PY%" "%HOOK_MANAGER%" --packaged "%PACKAGED_HOOK%" --dest "%USERSETUP_DEST%"
    if errorlevel 1 (
        echo  ERROR: Failed to deploy userSetup.py via mayapy.
        exit /b 1
    )
) else (
    REM -- No mayapy found: try the py launcher, then python on PATH. --
    REM    Check availability first so a helper failure is never mistaken for
    REM    a missing interpreter and its diagnostic is preserved.
    where py >nul 2>&1
    if not errorlevel 1 (
        py -3 "%HOOK_MANAGER%" --packaged "%PACKAGED_HOOK%" --dest "%USERSETUP_DEST%"
        if errorlevel 1 (
            echo  ERROR: Failed to deploy userSetup.py via the py launcher.
            exit /b 1
        )
    ) else (
        where python >nul 2>&1
        if errorlevel 1 (
            echo  ERROR: No Python interpreter found to deploy userSetup.py.
            echo  Install Python 3 or run mayapy manually.
            exit /b 1
        )
        python "%HOOK_MANAGER%" --packaged "%PACKAGED_HOOK%" --dest "%USERSETUP_DEST%"
        if errorlevel 1 (
            echo  ERROR: Failed to deploy userSetup.py via python.
            exit /b 1
        )
    )
)

echo.
echo =========================================
echo  Installation complete!
echo.
echo  .mod file:  %MOD_DEST%\dcc_mcp_maya.mod
echo  Module:     %MODULE_DIR%
echo  Plugin:     %MODULE_DIR%\plug-ins\dcc_mcp_maya_plugin.py
echo.
echo  The plugin will auto-load when Maya starts.
echo =========================================
pause
endlocal
