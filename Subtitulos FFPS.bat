@echo off
chcp 65001 >nul
title Subtitulos FFPS - NO CERRAR mientras juega
cd /d "%~dp0"
".venv\Scripts\python.exe" -u programa\subtitulos.py --diagnostico
pause
