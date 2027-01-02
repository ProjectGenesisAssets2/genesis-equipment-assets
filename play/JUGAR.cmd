@echo off
setlocal
title Dolly - Texas Hold'em
cd /d "%~dp0"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
echo Abriendo Dolly. Deja esta ventana abierta mientras jugas.
echo.
"motor\python.exe" -B "abrir.py"
if errorlevel 1 pause
