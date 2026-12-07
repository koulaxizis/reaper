@echo off
rem orOS Studio theme for REAPER 2.2.0 - installer (copies files only, needs no admin rights)
rem Copies the theme to %APPDATA%\REAPER\ColorThemes and the actions to %APPDATA%\REAPER\Scripts\orOS Studio.
setlocal
set "HERE=%~dp0"
set "RP=%APPDATA%\REAPER"
if not exist "%RP%\" (
  echo REAPER's resource folder was not found: %RP%
  echo For a portable REAPER copy the files by hand, see README.md.
  pause
  exit /b 1
)
if not exist "%RP%\ColorThemes\" mkdir "%RP%\ColorThemes"
if not exist "%RP%\Scripts\orOS Studio\" mkdir "%RP%\Scripts\orOS Studio"
copy /Y "%HERE%orOS Studio.ReaperThemeZip" "%RP%\ColorThemes\" >nul || goto fail
copy /Y "%HERE%Scripts\*.lua" "%RP%\Scripts\orOS Studio\" >nul || goto fail
echo.
echo Installed:
echo   %RP%\ColorThemes\orOS Studio.ReaperThemeZip
echo   %RP%\Scripts\orOS Studio\ (3 actions)
echo.
echo Next, in REAPER:
echo   1. Options ^> Themes ^> orOS Studio
echo   2. Actions ^> Show action list ^> New action ^> Load ReaScript, pick the three files in Scripts\orOS Studio
echo.
pause
exit /b 0
:fail
echo Copying failed. Close REAPER's theme dialogs and try again, or copy the files by hand (README.md).
pause
exit /b 1
