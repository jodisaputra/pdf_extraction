@echo off
echo Installing Python dependencies for PDF Extraction...
echo.

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo Installation complete! 
pause
