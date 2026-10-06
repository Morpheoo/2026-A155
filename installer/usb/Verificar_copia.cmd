@echo off
setlocal
cd /d "%~dp0"
title Verificar copia - TT Ratones 2026

REM Compara la huella SHA-256 del instalador con la publicada en SHA256.txt.
REM Una copia de 1.5 GB a USB puede quedar incompleta sin que nadie lo note;
REM esto lo detecta antes de intentar instalar.

set "EXE=TT_Ratones_2026_Offline_CPU_Setup.exe"

echo ===============================================================
echo   VERIFICAR COPIA DEL INSTALADOR - TT Ratones 2026
echo ===============================================================
echo.

if not exist "%EXE%" (
    echo [ERROR] No se encontro %EXE% en esta carpeta.
    goto :fin_error
)
if not exist "SHA256.txt" (
    echo [ERROR] Falta el archivo SHA256.txt en esta carpeta.
    goto :fin_error
)

set /p ESPERADO=<SHA256.txt
set "ESPERADO=%ESPERADO: =%"

echo Revisando el instalador. Tarda unos segundos...
echo.
set "CALCULADO="
for /f "skip=1 delims=" %%H in ('certutil -hashfile "%EXE%" SHA256') do (
    if not defined CALCULADO set "CALCULADO=%%H"
)
set "CALCULADO=%CALCULADO: =%"

if /i "%CALCULADO%"=="%ESPERADO%" (
    echo [OK] La copia esta completa y sin danos.
    echo      Ya puedes ejecutar %EXE%
    echo.
    pause
    exit /b 0
)

echo [ERROR] La copia esta incompleta o danada.
echo         Esperado : %ESPERADO%
echo         Obtenido : %CALCULADO%
echo.
echo         Vuelve a copiar la carpeta desde la USB y verifica otra vez.

:fin_error
echo.
pause
exit /b 1
