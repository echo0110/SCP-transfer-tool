@echo off
echo 正在打包车载文件传输工具...

REM 检查是否安装了pyinstaller
python -c "import pyinstaller" 2>nul
if errorlevel 1 (
    echo 正在安装pyinstaller...
    pip install pyinstaller
)

REM 打包成exe文件
pyinstaller --onefile --windowed --name="车载文件传输工具" --icon=app.ico main.py

echo.
echo 打包完成！
echo 可执行文件位置: dist\车载文件传输工具.exe
echo.
pause