@echo off
echo ========================================================
echo   A preparar o Simulador Estocastico Green Cloud...
echo ========================================================

cd python_web

IF EXIST "venv\Scripts\activate.bat" GOTO ARRANCAR

echo [INFO] Ambiente limpo detetado. A reconstruir o motor virtual...
python -m venv venv
call venv\Scripts\activate.bat
echo [INFO] A instalar bibliotecas necessarias (pode demorar 1 minuto)...
pip install streamlit pandas fpdf
GOTO INICIAR_SITE

:ARRANCAR
call venv\Scripts\activate.bat

:INICIAR_SITE
echo [INFO] A arrancar o servidor no navegador...
streamlit run app.py

pause