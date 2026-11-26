@echo off
cd /d "%~dp0"
if exist "python\python.exe" (
  "python\python.exe" -c "import flask" >nul 2>nul
  if not errorlevel 1 goto rodar
)
echo Primeira vez neste pendrive: preparando o Python portatil (precisa de internet; leva alguns minutos)...
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\instalar_python.ps1"
"python\python.exe" -c "import flask" >nul 2>nul
if errorlevel 1 goto erro
:rodar
echo Carregando os jogos de exemplo...
"python\python.exe" tools\carregar_jogos_exemplo.py
echo Iniciando o FGC... (para encerrar, feche esta janela)
"python\python.exe" app.py
pause
exit /b 0
:erro
echo.
echo Nao foi possivel preparar o Python (sem internet ou rede bloqueada?). Veja a mensagem acima.
pause
