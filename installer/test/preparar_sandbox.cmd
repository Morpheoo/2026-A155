@echo off
REM Se ejecuta automaticamente al arrancar el sandbox.
REM Confirma que el entorno esta realmente limpio antes de instalar.
echo ================================================
echo   ENTORNO LIMPIO - TT Ratones 2026
echo ================================================
echo.
echo [1] Python en PATH:
where python 2>nul || echo     (ninguno - correcto)
echo.
echo [2] Visual C++ Redistributable instalado:
reg query "HKLM\SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" /v Installed 2>nul || echo     (no instalado - correcto, asi debe estar)
echo.
echo [3] msvcp140.dll en System32:
if exist "%SystemRoot%\System32\msvcp140.dll" (echo     PRESENTE - el sandbox ya lo trae) else (echo     AUSENTE - prueba valida del despliegue app-local)
echo.
echo [4] Instalador disponible:
dir /b C:\instalador\*.exe
echo.
echo ================================================
echo   Ejecuta el .exe de C:\instalador y sigue
echo   la lista de verificacion en C:\pruebas
echo ================================================
echo.
pause
