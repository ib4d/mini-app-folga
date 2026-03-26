@echo off
chcp 65001 >nul
title MiniApp Folga — Instalacion de dependencias

echo.
echo  ============================================
echo    MINIAPP FOLGA — Instalador
echo  ============================================
echo.

set PYTHON_DIR=%~dp0python
set PYTHON_EXE=%PYTHON_DIR%\python.exe
set PIP_EXE=%PYTHON_DIR%\Scripts\pip.exe

:: -- Comprobar Python
if not exist "%PYTHON_EXE%" (
    echo  [ERROR] Python portable no encontrado en: %PYTHON_DIR%
    echo.
    echo  INSTRUCCIONES para instalar Python portable:
    echo  1. Ve a: https://www.python.org/downloads/windows/
    echo  2. Busca "Python 3.10.x" y descarga "Windows embeddable package (64-bit)"
    echo  3. Descomprime el ZIP en la carpeta "python\" dentro de este directorio
    echo  4. Vuelve a ejecutar este install.bat
    echo.
    pause
    exit /b 1
)

echo  [OK] Python portable encontrado: %PYTHON_EXE%
echo.

:: -- Activar pip en Python embeddable
:: En Python embeddable, pip no viene incluido por defecto — hay que añadirlo
if not exist "%PYTHON_DIR%\Scripts\pip.exe" (
    echo  Configurando pip para Python embeddable...

    :: Habilitar site-packages en python3XX._pth
    for %%f in ("%PYTHON_DIR%\python3*._pth") do (
        powershell -Command "(Get-Content '%%f') -replace '#import site', 'import site' | Set-Content '%%f'"
    )

    :: Descargar get-pip.py
    echo  Descargando get-pip.py...
    powershell -Command "Invoke-WebRequest -Uri 'https://bootstrap.pypa.io/get-pip.py' -OutFile '%PYTHON_DIR%\get-pip.py'"

    :: Instalar pip
    "%PYTHON_EXE%" "%PYTHON_DIR%\get-pip.py"
    echo.
)

echo  [OK] pip disponible.
echo.

:: -- Instalar dependencias
echo  Instalando dependencias (puede tardar varios minutos)...
echo.

"%PYTHON_EXE%" -m pip install --upgrade pip --quiet

echo  Instalando Streamlit...
"%PYTHON_EXE%" -m pip install streamlit==1.32.0 --quiet

echo  Instalando pytesseract y Pillow...
"%PYTHON_EXE%" -m pip install pytesseract Pillow --quiet

echo  Instalando OpenCV (headless, sin GUI)...
"%PYTHON_EXE%" -m pip install opencv-python-headless --quiet

echo  Instalando pandas y openpyxl...
"%PYTHON_EXE%" -m pip install pandas openpyxl --quiet

echo  Instalando PyMuPDF (para PDFs)...
"%PYTHON_EXE%" -m pip install PyMuPDF --quiet

echo.
echo  ============================================
echo    Verificando instalacion...
echo  ============================================

"%PYTHON_EXE%" -c "import streamlit; print('  [OK] streamlit', streamlit.__version__)"
"%PYTHON_EXE%" -c "import pytesseract; print('  [OK] pytesseract')"
"%PYTHON_EXE%" -c "import cv2; print('  [OK] opencv', cv2.__version__)"
"%PYTHON_EXE%" -c "import pandas; print('  [OK] pandas', pandas.__version__)"
"%PYTHON_EXE%" -c "import openpyxl; print('  [OK] openpyxl', openpyxl.__version__)"
"%PYTHON_EXE%" -c "import fitz; print('  [OK] PyMuPDF (fitz)', fitz.__doc__[:20])"

echo.
echo  ============================================
echo    Siguiente paso: TESSERACT OCR
echo  ============================================
echo.
echo  Para que el OCR funcione, necesitas Tesseract portable:
echo.
echo  1. Descarga: https://github.com/UB-Mannheim/tesseract/wiki
echo     Busca el instalador de Windows y en la instalacion
echo     elige "Portable" o copia los archivos manualmente.
echo.
echo  2. Alternativamente, descarga el release portable desde:
echo     https://github.com/tesseract-ocr/tesseract/releases
echo.
echo  3. Copia tesseract.exe y la carpeta tessdata\ en:
echo     %~dp0tesseract\
echo.
echo  4. Asegurate de que existan los idiomas pol, eng, rus, ukr
echo     en la carpeta tessdata\
echo.
echo  ============================================
echo    Instalacion completada!
echo  ============================================
echo.
echo  Ahora puedes ejecutar: run.bat
echo.
pause
