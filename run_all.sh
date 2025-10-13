#!/bin/bash
echo "Iniciando SAMARA - Sistema de Análise de Sentimento"
echo

echo "[1/4] Instalando dependências Python..."
pip install -r requirements.txt

echo
echo "[2/4] Iniciando Backend (FastAPI)..."
cd backend
python main.py &
BACKEND_PID=$!
cd ..

sleep 3

echo
echo "[3/4] Iniciando Agente Analisador..."
cd agents/analyzer
python sentiment_analyzer.py &
ANALYZER_PID=$!
cd ../..

sleep 2

echo
echo "[4/4] Iniciando Agente Coletor..."
cd agents/collector
python reddit_collector.py &
COLLECTOR_PID=$!
cd ../..

echo
echo "Todos os serviços foram iniciados!"
echo "Backend: http://localhost:8000"
echo "GraphQL: http://localhost:8000/graphql"
echo
echo "Para parar os serviços, pressione Ctrl+C"
echo "PIDs: Backend=$BACKEND_PID, Analyzer=$ANALYZER_PID, Collector=$COLLECTOR_PID"

wait