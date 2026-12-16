@echo off
REM Builds dist\KotMirChecker.exe  (run:  build.bat   or   build.bat admin)
setlocal
if not exist .venv ( python -m venv .venv || goto :err )
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip || goto :err
pip install -r requirements.txt pyinstaller || goto :err
if /I "%1"=="admin" set KM_ADMIN=1
pyinstaller --noconfirm --clean kotmir_checker.spec || goto :err
echo.
echo Done: dist\KotMirChecker.exe
exit /b 0
:err
echo BUILD FAILED
exit /b 1
