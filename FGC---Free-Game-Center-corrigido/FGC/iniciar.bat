@echo off
cd /d "%~dp0"
rem Usa o Python portatil (pasta python) se existir; senao o Python instalado no computador.
if exist "python\python.exe" (set PY="python\python.exe") else if exist "..\python\python.exe" (set PY="..\python\python.exe") else (set PY=python)
echo Iniciando o FGC... (para encerrar, feche esta janela)
%PY% app.py
pause
