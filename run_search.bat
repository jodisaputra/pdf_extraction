@echo off
setlocal

echo ==========================================
echo       PDF OCR INVOICE SEARCH TOOL
echo ==========================================
echo.

:: Get the directory where this script is located
set "PROJECT_DIR=%~dp0"
set "PYTHON_EXE=%PROJECT_DIR%.venv\Scripts\python.exe"
set "SCRIPT_FILE=%PROJECT_DIR%search_invoice.py"

:: Check if the virtual environment python exists
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python virtual environment not found. 
    echo Please run %PROJECT_DIR%install.bat first.
    pause
    exit /b 1
)

:: Prompt the user for input
set /p folder_input="Enter the absolute path to your PDF folder: "
set /p invoice_input="Enter the invoice number (e.g., IN-123456): "

echo.
echo Running search...
echo.

:: Run the python script with the provided arguments
"%PYTHON_EXE%" "%SCRIPT_FILE%" --pdf_folder "%folder_input%" --invoice_number "%invoice_input%"

echo.
pause
