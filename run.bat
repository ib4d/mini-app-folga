@echo off
chcp 65001 >nul
title MiniApp Folga — Recruitment Tool

echo.
echo  ============================================
echo    MINIAPP FOLGA — Iniciando...
echo  ============================================
echo.

:: Ruta al Python portable (subcarpeta python\ en el mismo directorio)
set PYTHON_DIR=%~dp0python
set PYTHON_EXE=%PYTHON_DIR%\python.exe

:: Comprobar si Python portable existe
if not exist "%PYTHON_EXE%" (
    echo  [ERROR] Python portable no encontrado en:
    echo  %PYTHON_EXE%
    echo.
    echo  Asegurate de haber descargado Python 3.10 embeddable
    echo  y extraido el contenido en la carpeta "python\" de este directorio.
    echo.
    echo  Descarga: https://www.python.org/downloads/windows/
    echo  Busca "Windows embeddable package"
    echo.
    pause
    exit /b 1
)

echo  Python encontrado: %PYTHON_EXE%
echo.

:: Comprobar Tesseract
if not exist "%~dp0tesseract\tesseract.exe" (
    echo  [AVISO] Tesseract no encontrado en .\tesseract\tesseract.exe
    echo  El OCR no funcionara hasta que copies tesseract.exe en esa carpeta.
    echo.
)

:: Verificar que streamlit este instalado
"%PYTHON_EXE%" -c "import streamlit" 2>nul
if errorlevel 1 (
    echo  Streamlit no encontrado. Ejecuta install.bat primero.
    echo.
    pause
    exit /b 1
)

echo  Iniciando la aplicacion...
echo.
echo  >> La app se abrira en tu navegador en: http://localhost:8501
echo  >> Para CERRAR la app: pulsa Ctrl+C en esta ventana.
echo.

:: Lanzar Streamlit (sin abrir navegador automaticamente para mayor compatibilidad)
"%PYTHON_EXE%" -m streamlit run "%~dp0app.py" ^
    --server.port 8501 ^
    --server.address localhost ^
    --server.headless false ^
    --browser.gatherUsageStats false ^
    --theme.primaryColor "#1F4E79" ^
    --theme.backgroundColor "#FFFFFF" ^
    --theme.secondaryBackgroundColor "#F0F2F6"

pause
