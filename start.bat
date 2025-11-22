@echo off
echo Avvio dell'applicazione Streamlit...

REM Controlla se l'ambiente virtuale esiste e lo attiva
if exist ".\venv\Scripts\activate.bat" (
    call ".\venv\Scripts\activate.bat"
) else (
    echo Errore: Ambiente virtuale non trovato. Esegui "python -m venv venv" e poi ".\venv\Scripts\activate.bat" e "pip install -r requirements.txt"
    pause
    exit /b 1
)

REM Avvia l'applicazione Streamlit
streamlit run app.py

echo Applicazione terminata.
pause
