@echo off
chcp 65001 >nul
cd /d %~dp0
echo ============================================
echo  Python 期末報告 - 一鍵安裝與啟動
echo ============================================
python --version >nul 2>&1
if errorlevel 1 (
    echo [錯誤] 找不到 Python，請先到 https://www.python.org/downloads/ 安裝 Python 3.11 或 3.12
    echo 安裝時記得勾選 "Add python.exe to PATH"
    pause
    exit /b 1
)
if not exist venv (
    echo 建立虛擬環境 venv ...
    python -m venv venv
)
call venv\Scripts\activate.bat
echo 安裝套件中（第一次會下載 YOLO 與去背模型相關套件，可能需要 10 分鐘以上，請耐心等候）...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [錯誤] 套件安裝失敗，請把上方紅字截圖傳給 Muse 看
    pause
    exit /b 1
)
echo.
echo 啟動 Streamlit，瀏覽器會自動開啟 http://localhost:8501
echo 結束時在這個視窗按 Ctrl+C
streamlit run template.py
pause
