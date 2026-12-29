@echo off
chcp 65001 >nul
title Hackintosh Builder Free
cd /d "%~dp0"

rem Procura o Python (o lancador "py" vem junto com o instalador do python.org)
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    python -c "import sys" >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo.
    echo  O Python nao foi encontrado neste PC.
    echo  Python was not found on this PC.
    echo.
    echo  1. Baixe o Python 3.13 em python.org ^(vai abrir agora^).
    echo  2. Na instalacao, marque "Add python.exe to PATH".
    echo  3. Depois abra este arquivo de novo.
    echo.
    echo  1. Download Python 3.13 from python.org ^(opening now^).
    echo  2. During setup, tick "Add python.exe to PATH".
    echo  3. Then open this file again.
    echo.
    start "" "https://www.python.org/downloads/windows/"
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo  Preparando o app pela primeira vez. Isso leva 1 ou 2 minutos...
    echo  Setting up the app for the first time. This takes 1 or 2 minutes...
    %PY% -m venv .venv
    if errorlevel 1 goto erro
)

echo  Conferindo os componentes... / Checking components...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto erro

start "" ".venv\Scripts\pythonw.exe" run.py
exit /b 0

:erro
echo.
echo  Nao deu para preparar o app. Confira a internet e tente de novo.
echo  Se continuar, tire um print desta janela.
echo.
echo  Couldn't set up the app. Check your internet and try again.
echo  If it keeps happening, take a screenshot of this window.
echo.
pause
exit /b 1
