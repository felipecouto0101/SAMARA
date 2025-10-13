from dataclasses import dataclass
from typing import Any, Dict, Optional
import json
import asyncio
import aiohttp

@dataclass
class MCPMessage:
    model: Dict[str, Any]
    context: Dict[str, Any]
    agent_id: str
    message_type: str
    timestamp: str

class MCPClient:
    def __init__(self, agent_id: str, backend_url: str = "http://localhost:8000"):
        self.agent_id = agent_id
        self.backend_url = backend_url
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def register_agent(self, agent_type: str):
        async with self.session.post(
            f"{self.backend_url}/agents/register",
            json={"id": self.agent_id, "type": agent_type}
        ) as response:
            return await response.json()
    
    async def send_message(self, message: MCPMessage):
        if message.message_type == "raw_text":
            import re
            
            # Análise avançada de sentimento com múltiplas camadas
            original_text = message.model["text"]
            text = original_text.lower()
            
            # Emojis com pesos
            emoji_patterns = {
                # Positivos
                r'😀|😃|😄|😁|😊|🙂|😍|🥰|😘|🤩|🥳|😎|🤗|🙌|👏|👍|💪|🔥|⭐|🏆|🎉': 2,
                r'😂|🤣|😹': 1.5,
                r'❤️|💖|💕|💯|✨|🌟': 2.5,
                
                # Negativos
                r'😢|😭|😞|😔|😟|😕|🙁|☹️|😣|😖|😫|😩|😤|😠|😡|🤬|💔|😰|😨|😱': -2,
                r'🤮|🤢|😷|🤒|🤕': -2.5,
                r'👎|💩|🗑️': -1.5
            }
            
            # Palavras positivas em português com pesos
            positive_words = {
                # Muito positivas (peso 3)
                'incrível': 3, 'excelente': 3, 'fantástico': 3, 'maravilhoso': 3, 'espetacular': 3,
                'sensacional': 3, 'extraordinário': 3, 'excepcional': 3, 'adoro': 3, 'campeão': 3,
                'genial': 3, 'magnífico': 3, 'brilhante': 3, 'empolgado': 3, 'apaixonado': 3,
                'foda': 3, 'fodástico': 3, 'sinistro': 3, 'brabo': 3, 'mitou': 3, 'craque': 3,
                
                # Moderadamente positivas (peso 2)
                'ótimo': 2, 'bom': 2, 'show': 2, 'top': 2, 'perfeito': 2, 'melhor': 2,
                'amor': 2, 'gosto': 2, 'curto': 2, 'aprovo': 2, 'admiro': 2, 'respeito': 2,
                'vitória': 2, 'ganhou': 2, 'venceu': 2, 'sucesso': 2, 'vencedor': 2,
                'feliz': 2, 'animado': 2, 'contente': 2, 'satisfeito': 2, 'alegre': 2, 'orgulhoso': 2,
                'dahora': 2, 'maneiro': 2, 'irado': 2, 'demais': 2, 'showzaço': 2, 'golaço': 2,
                
                # Levemente positivas (peso 1)
                'legal': 1, 'bacana': 1, 'massa': 1, 'beleza': 1, 'tranquilo': 1, 'suave': 1,
                'ok': 1, 'bem': 1, 'fino': 1, 'decente': 1, 'sólido': 1, 'aprovado': 1,
                'firmeza': 1, 'valeu': 1, 'joia': 1
            }
            
            # Palavras negativas em português com pesos
            negative_words = {
                # Muito negativas (peso 3)
                'terrível': 3, 'horrível': 3, 'péssimo': 3, 'nojento': 3, 'patético': 3,
                'ódio': 3, 'odeio': 3, 'detesto': 3, 'pior': 3, 'desprezo': 3, 'abomino': 3,
                'asqueroso': 3, 'repugnante': 3, 'destruído': 3, 'devastado': 3, 'arrasado': 3,
                'merda': 3, 'bosta': 3, 'lixo': 3, 'podre': 3, 'vergonha': 3, 'humilhação': 3,
                
                # Moderadamente negativas (peso 2)
                'ruim': 2, 'fraco': 2, 'decepcionante': 2, 'frustrante': 2, 'pobre': 2,
                'fracasso': 2, 'falha': 2, 'falhei': 2, 'perdeu': 2, 'derrota': 2, 'derrotado': 2,
                'triste': 2, 'bravo': 2, 'irritado': 2, 'decepcionado': 2, 'chateado': 2,
                'zangado': 2, 'perturbado': 2, 'revoltado': 2, 'indignado': 2, 'furioso': 2,
                'vacilo': 2, 'mancada': 2, 'cagada': 2, 'furada': 2, 'roubada': 2,
                
                # Levemente negativas (peso 1)
                'chato': 1, 'irritante': 1, 'desagradável': 1, 'incômodo': 1, 'enjoado': 1,
                'problemático': 1, 'difícil': 1, 'complicado': 1, 'tenso': 1, 'estranho': 1
            }
            
            # Intensificadores expandidos
            intensifiers = {
                'muito': 1.5, 'super': 1.8, 'extremamente': 2.0, 'incrivelmente': 2.0,
                'bastante': 1.3, 'bem': 1.2, 'demais': 1.6, 'totalmente': 1.8, 'pra': 1.4,
                'completamente': 1.9, 'absurdamente': 2.0, 'profundamente': 1.7, 'puta': 2.2,
                'mega': 1.9, 'ultra': 2.0, 'hiper': 1.8, 'máximo': 1.7, 'total': 1.6
            }
            
            # Negadores expandidos
            negators = {'não', 'nao', 'nem', 'jamais', 'nunca', 'nenhum', 'nenhuma', 'zero', 'nada'}
            
            # Padrões contextuais
            context_patterns = {
                r'que (.*?) mais (incrível|fantástico|legal)': 2.0,
                r'melhor (.*?) do mundo': 2.5,
                r'pior (.*?) da vida': -2.5,
                r'que (.*?) horrível': -2.0,
                r'(.*?) é uma merda': -3.0,
                r'(.*?) é foda': 3.0,
                r'amo (.*)': 2.5,
                r'odeio (.*)': -2.5
            }
            
            # Análise de emojis
            emoji_score = 0
            for pattern, weight in emoji_patterns.items():
                matches = len(re.findall(pattern, original_text))
                emoji_score += matches * weight
            
            # Análise de padrões contextuais
            context_score = 0
            for pattern, weight in context_patterns.items():
                if re.search(pattern, text):
                    context_score += weight
            
            words = text.split()
            positive_score = 0
            negative_score = 0
            
            for i, word in enumerate(words):
                # Verificar intensificadores
                multiplier = 1.0
                if i > 0 and words[i-1] in intensifiers:
                    multiplier = intensifiers[words[i-1]]
                
                # Verificar negadores
                is_negated = False
                if i > 0 and words[i-1] in negators:
                    is_negated = True
                elif i > 1 and words[i-2] in negators:
                    is_negated = True
                
                # Calcular scores
                if word in positive_words:
                    score = positive_words[word] * multiplier
                    if is_negated:
                        negative_score += score  # Negação inverte sentimento
                    else:
                        positive_score += score
                        
                elif word in negative_words:
                    score = negative_words[word] * multiplier
                    if is_negated:
                        positive_score += score  # Negação inverte sentimento
                    else:
                        negative_score += score
            
            # Combinar todas as análises
            total_positive = positive_score + max(0, emoji_score) + max(0, context_score)
            total_negative = negative_score + abs(min(0, emoji_score)) + abs(min(0, context_score))
            
            # Determinar sentimento final
            total_sentiment_score = total_positive + total_negative
            
            if total_sentiment_score == 0:
                sentiment, score = "neutral", 0.0
            elif total_positive > total_negative:
                confidence = (total_positive - total_negative) / total_sentiment_score
                sentiment, score = "positive", min(confidence, 1.0)
            else:
                confidence = (total_negative - total_positive) / total_sentiment_score
                sentiment, score = "negative", min(confidence, 1.0)
            
            # Enviar resultado da análise com contexto
            sentiment_data = {
                "text": message.model["text"],
                "sentiment": sentiment,
                "score": score,
                "source": message.model["source"],
                "keyword": message.model.get("keyword", ""),
                "context": message.context
            }
            
            async with self.session.post(
                f"{self.backend_url}/data/sentiment",
                json=sentiment_data
            ) as response:
                return await response.json()
        
        return {"status": "sent"}