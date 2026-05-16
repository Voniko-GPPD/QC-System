@echo off
chcp 65001 >nul
:: ============================================================
:: BQMS Windows 服务安装脚本（需要管理员权限运行）
:: 依赖工具：NSSM (Non-Sucking Service Manager)
:: 下载地址：https://nssm.cc/download
:: 将 nssm.exe 放到本脚本同目录后运行本脚本
:: ============================================================

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo 请以管理员身份运行此脚本！
    echo 右键 install_service.bat → 以管理员身份运行
    pause
    exit /b 1
)

:: 检查 nssm.exe
if not exist "%~dp0nssm.exe" (
    echo 未找到 nssm.exe！
    echo 请先从 https://nssm.cc/download 下载并解压 nssm.exe 到:
    echo   %~dp0
    pause
    exit /b 1
)

set SERVICE_NAME=BQMS
set BQMS_DIR=%~dp0
:: 去掉末尾的 \
set BQMS_DIR=%BQMS_DIR:~0,-1%

:: 查找 Python 路径
for /f "delims=" %%i in ('where python') do set PYTHON_EXE=%%i & goto :found_python
:found_python

echo ============================================================
echo  安装 BQMS 为 Windows 服务
echo  服务名：%SERVICE_NAME%
echo  目录：  %BQMS_DIR%
echo  Python：%PYTHON_EXE%
echo ============================================================
echo.

:: 如果服务已存在，先停止并删除
"%~dp0nssm.exe" status %SERVICE_NAME% >nul 2>&1
if %errorLevel% equ 0 (
    echo 检测到已有 BQMS 服务，正在停止并重新安装...
    "%~dp0nssm.exe" stop %SERVICE_NAME% >nul 2>&1
    "%~dp0nssm.exe" remove %SERVICE_NAME% confirm >nul 2>&1
    timeout /t 2 >nul
)

:: 安装服务
echo 正在安装服务...
"%~dp0nssm.exe" install %SERVICE_NAME% "%PYTHON_EXE%"
"%~dp0nssm.exe" set %SERVICE_NAME% AppDirectory "%BQMS_DIR%\backend"
"%~dp0nssm.exe" set %SERVICE_NAME% AppParameters "-m uvicorn app.main:app --host 0.0.0.0 --port 8000"
"%~dp0nssm.exe" set %SERVICE_NAME% DisplayName "BQMS Battery Quality Management System"
"%~dp0nssm.exe" set %SERVICE_NAME% Description "BQMS 电池质量追溯系统后端服务"
"%~dp0nssm.exe" set %SERVICE_NAME% Start SERVICE_AUTO_START
"%~dp0nssm.exe" set %SERVICE_NAME% AppStdout "%BQMS_DIR%\bqms_service.log"
"%~dp0nssm.exe" set %SERVICE_NAME% AppStderr "%BQMS_DIR%\bqms_service.log"
"%~dp0nssm.exe" set %SERVICE_NAME% AppRotateFiles 1
"%~dp0nssm.exe" set %SERVICE_NAME% AppRotateSeconds 86400

:: 开放防火墙端口
echo 开放防火墙端口 8000...
netsh advfirewall firewall delete rule name="BQMS-8000" >nul 2>&1
netsh advfirewall firewall add rule name="BQMS-8000" dir=in action=allow protocol=TCP localport=8000

:: 启动服务
echo 正在启动服务...
"%~dp0nssm.exe" start %SERVICE_NAME%
timeout /t 3 >nul

"%~dp0nssm.exe" status %SERVICE_NAME%
echo.
echo ============================================================
echo  安装完成！
echo  访问地址：http://本机IP:8000
echo  服务管理：services.msc 搜索 BQMS
echo  日志文件：%BQMS_DIR%\bqms_service.log
echo ============================================================
echo.
pause
