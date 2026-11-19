@echo off
cd /d "%~dp0"
python analysis\replay_old_square.py --trial 5
if errorlevel 1 pause
