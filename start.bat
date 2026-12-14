@echo off
chcp 65001 > nul
set PYTHONIOENCODING=utf-8
title 行銷島生成器 (Market Island Studio)
echo ========================================================
echo  🏝️ 正在啟動行銷島生成器 (Market Island Studio)...
echo ========================================================
python run_studio.py
if %errorlevel% neq 0 (
    echo.
    echo 啟動失敗，請檢查系統是否已安裝 Python 3！
    pause
)
