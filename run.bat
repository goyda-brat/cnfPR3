@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul

echo Этап 1. Поля команд
python src\et1.py tests\spec.asm spec.bin --test || goto error
echo.
echo Этап 2. Машинный код
python src\et2.py tests\spec.asm spec.bin --test || goto error
echo.
echo Этап 3. Копирование массива
python src\et2.py tests\copy.asm copy.bin || goto error
python src\et3.py copy.bin dump.csv 10 19 || goto error
type dump.csv
pause
exit /b 0

:error
echo Проверьте сообщение об ошибке выше.
pause
exit /b 1
