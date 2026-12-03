@echo off
python -X utf8 "%~dp0castaway.py" build %*
exit /b %errorlevel%
