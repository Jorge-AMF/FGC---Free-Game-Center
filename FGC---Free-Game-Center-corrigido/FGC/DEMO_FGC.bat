@echo off
cd /d "%~dp0"
title FGC - modo demonstracao (rastro do codigo)
set FGC_DEMO=1
if exist "python\python.exe" (set PY="python\python.exe") else if exist "..\python\python.exe" (set PY="..\python\python.exe") else (set PY=python)
echo Modo demonstracao: cada passo do codigo aparece aqui enquanto voce usa o FGC no navegador.
%PY% app.py
pause
