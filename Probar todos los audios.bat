@echo off
chcp 65001 >nul
title Prueba de los 115 audios
cd /d "%~dp0"
echo Prueba de los subtitulos sin jugar
echo.
echo Se reproducen las 115 lineas de voz del juego por sus parlantes (unos 30 minutos)
echo y el programa las reconoce escuchando el sonido, igual que en el juego.
echo Deje el volumen como lo usaria jugando. Ctrl+Alt+Q detiene la prueba.
echo Al final queda el informe en transcripcion\prueba-real.md
echo.
".venv\Scripts\python.exe" -u programa\probar_todos.py %*
pause
