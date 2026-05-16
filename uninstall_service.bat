@echo off
chcp 65001 >nul
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo 请以管理员身份运行此脚本！
    pause
    exit /b 1
)
if not exist "%~dp0nssm.exe" (
    echo 未找到 nssm.exe，请手动在 services.msc 中删除 BQMS 服务。
    pause
    exit /b 1
)
echo 正在停止并卸载 BQMS 服务...
"%~dp0nssm.exe" stop BQMS
"%~dp0nssm.exe" remove BQMS confirm
netsh advfirewall firewall delete rule name="BQMS-8000" >nul 2>&1
echo 卸载完成。
pause
