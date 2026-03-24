@echo off
chcp 65001 > nul

echo 正在打包 img2md.exe ...

python -m PyInstaller --onefile --windowed --name img2md --hidden-import pystray._win32 --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import plyer.platforms.win.notification img2md.py

echo.
if exist dist\img2md.exe (
    echo 打包成功！文件位于 dist\img2md.exe
) else (
    echo 打包失败，请检查上方错误信息。
)
pause
