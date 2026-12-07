@echo off
echo [%date% %time%] === START === >> C:\Users\burat\Documents\pervogo_bot\batch_debug.log
chcp 65001 >nul 2>&1
set PYTHONIOENCODING=utf-8
cd /d C:\Users\burat\Documents\pervogo_bot || (echo CD FAILED >> batch_debug.log & exit /b 1)
echo [%date% %time%] CD OK: %CD% >> batch_debug.log
call venv\Scripts\activate.bat >> batch_debug.log 2>&1
echo [%date% %time%] VENV DONE >> batch_debug.log
where python >> batch_debug.log 2>&1
echo [%date% %time%] RUN PYTHON >> batch_debug.log
python -u bot.py >> bot.log 2>> batch_debug.log
echo [%date% %time%] PYTHON EXIT: %errorlevel% >> batch_debug.log