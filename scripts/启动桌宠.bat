@echo off
chcp 65001 >nul
REM QQ企鹅桌宠启动器：自动查找带 tkinter 的 Python 3
set "PY="
where pythonw.exe >nul 2>&1 && set "PY=pythonw.exe"
if "%PY%"=="" (
  if exist "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe"
)
if "%PY%"=="" (
  if exist "%LOCALAPPDATA%\Programs\Python\Python311\pythonw.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python311\pythonw.exe"
)
if "%PY%"=="" (
  echo [错误] 未找到 Python 3，请先安装 Python 3（勾选 Add to PATH），且确保包含 tkinter 模块。
  pause
  exit /b 1
)
start "" "%PY%" "%~dp0pet_tk.py"
exit /b 0
