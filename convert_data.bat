@echo off
chcp 65001 >nul
echo.
echo ============================================================
echo RBT Excel Data Converter
echo ============================================================
echo.

if "%~1"=="" (
    echo Searching for Excel files...
    for %%f in (*.xlsx *.xls) do (
        if exist "%%f" (
            echo Found: %%f
            set "EXCEL_FILE=%%f"
            goto :process
        )
    )
    echo.
    echo Error: No Excel file found
    echo Usage: convert_data.bat [Excel filename]
    echo.
    pause
    exit /b 1
) else (
    set "EXCEL_FILE=%~1"
)

:process
echo.
echo Converting: %EXCEL_FILE%
echo.

"C:\Users\zhangxy51\AppData\Roaming\mx\hermes-home\zhangxy51\.hermes\python-envs\default\Scripts\python.exe" rbt_data_converter.py "%EXCEL_FILE%"

if %errorlevel% neq 0 (
    echo.
    echo Error: Conversion failed
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Conversion Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Open rbt_psi_dashboard.html
echo 2. Press Ctrl+F5 to refresh browser
echo 3. Check updated data
echo.
pause
