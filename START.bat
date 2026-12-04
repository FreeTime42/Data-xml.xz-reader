@echo off
chcp 65001 >nul
cd /d "%~dp0"
python 1_console.py
if errorlevel 1 pause
