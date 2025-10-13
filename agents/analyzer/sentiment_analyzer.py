import asyncio
import aiohttp
import sys
import os
from datetime import datetime
import re

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.mcp.protocol import MCPClient, MCPMessage

class SimpleSentimentAnalyzer:
    def __init__(self, agent_id: str = "sentiment_analyzer"):
        self.agent_id = agent_id
        
        # Palavras positivas e negativas simples (pode ser expandido)
        self.positive_words = {
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 
            'love', 'like', 'best', 'awesome', 'perfect', 'brilliant', 'outstanding',
            'bom', 'ótimo', 'excelente', 'incrível', 'maravilhoso', 'fantástico',
            'amor', 'gosto', 'melhor', 'perfeito', 'brilhante'
        }
        
        self.negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'hate', 'worst', 'disgusting',
            'disappointing', 'poor', 'fail', 'broken', 'useless', 'annoying',
            'ruim', 'terrível', 'horrível', 'ódio', 'pior', 'nojento',
            'decepcionante', 'falha', 'quebrado', 'inútil', 'irritante'
        }
    
    def analyze_sentiment(self, text: str):
        # Limpar e normalizar texto
        clean_text = re.sub(r'[^\w\s]', ' ', text.lower())
        words = clean_text.split()
        
        positive_count = sum(1 for word in words if word in self.positive_words)
        negative_count = sum(1 for word in words if word in self.negative_words)
        
        total_sentiment_words = positive_count + negative_count
        
        if total_sentiment_words == 0:
            return "neutral", 0.0
        
        # Calcular score baseado na proporção
        if positive_count > negative_count:
            score = positive_count / len(words) * 2  # Normalizar
            return "positive", min(score, 1.0)
        elif negative_count > positive_count:
            score = negative_count / len(words) * 2  # Normalizar
            return "negative", min(score, 1.0)
        else:
            return "neutral", 0.0
    
    async def process_text_from_backend(self):
        """Busca textos reais do backend para análise"""
        async with aiohttp.ClientSession() as session:
            try:
                # Verificar se há dados pendentes para análise
                async with session.get("http://localhost:8000/api/v1/status") as response:
                    if response.status == 200:
                        status = await response.json()
                        if status.get('total_analyses', 0) == 0:
                            # Se não há dados, retornar lista vazia para não processar dados simulados
                            return []
            except:
                pass
        return []  # Não processar dados simulados
    
    async def run(self):
        async with MCPClient(self.agent_id) as mcp:
            await mcp.register_agent("analyzer")
            print(f"Agente {self.agent_id} registrado")
            print("Aguardando dados do coletor para análise...")
            
            while True:
                # Aguardar dados reais do coletor
                await asyncio.sleep(15)  # Verificar a cada 15 segundos
                print("Aguardando posts do Reddit para analisar...")

if __name__ == "__main__":
    analyzer = SimpleSentimentAnalyzer()
    asyncio.run(analyzer.run())