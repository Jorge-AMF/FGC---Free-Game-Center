@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================================
echo   FGC - Free Game Center ^| Suite Automatizada de Testes QA
echo ============================================================
echo.

set "PY="
if exist "FGC\python\python.exe" (
    set "PY=FGC\python\python.exe"
) else if exist "python\python.exe" (
    set "PY=python\python.exe"
) else if exist "%LocalAppData%\Programs\Python\Python314\python.exe" (
    set "PY=%LocalAppData%\Programs\Python\Python314\python.exe"
) else if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
    set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
) else (
    set "PY=python"
)

echo [INFO] Usando interpretador: %PY%
echo.

cd FGC
"%PY%" -m pytest -v --cov=app --cov=validacoes --cov=capas --cov=exemplos --cov=biblioteca --cov=rastro --cov-branch --cov-report=term-missing --cov-report=html
set "EXIT_CODE=%ERRORLEVEL%"

echo.
if "%EXIT_CODE%"=="0" (
    echo [SUCESSO] Todos os testes passaram!
    if not "%1"=="--no-browser" (
        if exist "htmlcov\index.html" start "" "htmlcov\index.html"
    )
) else (
    echo [FALHA] Alguns testes falharam ^(codigo %EXIT_CODE%^).
)

if not "%1"=="--ci" pause
exit /b %EXIT_CODE%

