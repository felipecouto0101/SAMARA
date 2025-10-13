@echo off
echo Iniciando SAMARA - Sistema de Análise de Sentimento
echo.

echo [1/4] Instalando dependências Python...
pip install -r requirements.txt

echo.
echo [2/4] Iniciando Backend (FastAPI)...
start "SAMARA Backend" cmd /k "cd backend && python main.py"

timeout /t 3

echo.
echo [3/4] Iniciando Agente Analisador...
start "Agente Analisador" cmd /k "cd agents\analyzer && python sentiment_analyzer.py"

timeout /t 2

echo.
echo [4/4] Iniciando Agente Coletor...
start "Agente Coletor" cmd /k "cd agents\collector && python reddit_collector.py"

echo.
echo Todos os serviços foram iniciados!
echo Backend: http://localhost:8000
echo GraphQL: http://localhost:8000/graphql
echo.
echo Para iniciar o frontend:
echo cd frontend
echo npm install
echo npm start
pause