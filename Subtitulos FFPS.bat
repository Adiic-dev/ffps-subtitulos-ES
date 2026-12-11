@echo off
chcp 65001 >nul
title Subtitulos FFPS
cd /d "%~dp0"
echo Subtitulos en espanol para FNaF Pizzeria Simulator
echo.
echo  - Abra el juego. Los subtitulos aparecen solos cuando suena una voz.
echo  - Ctrl+Alt+S oculta o muestra los subtitulos. Ctrl+Alt+Q cierra el programa.
echo  - Si no los ve con el juego en pantalla completa, pruebe el juego en modo ventana.
echo.
echo Lo que se reconoce aparece abajo (modo diagnostico).
echo.
".venv\Scripts\python.exe" -u programa\subtitulos.py --diagnostico
pause
