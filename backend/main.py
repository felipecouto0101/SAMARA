from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import strawberry
from strawberry.fastapi import GraphQLRouter
import asyncio
import json
from typing import List, Dict, Any, Optional
from datetime import datetime

app = FastAPI(title="SAMARA - Sistema de Análise de Sentimento")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Armazenamento em memória para dados de sentimento
sentiment_data: List[Dict[str, Any]] = []
connected_clients: List[WebSocket] = []
registered_agents: Dict[str, Dict] = {}

@strawberry.type
class SentimentResult:
    id: str
    text: str
    sentiment: str
    score: float
    source: str
    keyword: Optional[str] = None
    reddit_url: Optional[str] = None
    timestamp: str

@strawberry.type
class Query:
    @strawberry.field
    def get_recent_sentiments(self, limit: int = 50) -> List[SentimentResult]:
        return [
            SentimentResult(
                id=str(i),
                text=item["text"][:100],
                sentiment=item["sentiment"],
                score=item["score"],
                source=item["source"],
                keyword=item.get("keyword", ""),
                reddit_url=item.get("reddit_url", ""),
                timestamp=item["timestamp"]
            )
            for i, item in enumerate(sentiment_data[-limit:])
        ]

schema = strawberry.Schema(query=Query)
graphql_app = GraphQLRouter(schema)

app.include_router(graphql_app, prefix="/graphql")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connected_clients.remove(websocket)

@app.post("/agents/register")
async def register_agent(agent_data: dict):
    agent_id = agent_data.get("id")
    registered_agents[agent_id] = {
        "type": agent_data.get("type"),
        "status": "active",
        "registered_at": datetime.now().isoformat()
    }
    return {"status": "registered", "agent_id": agent_id}

@app.post("/data/sentiment")
async def receive_sentiment_data(data: dict):
    # Extrair informações do contexto para construir URL do Reddit
    context = data.get("context", {})
    post_id = context.get("post_id", "")
    subreddit = context.get("subreddit", "")
    reddit_url = f"https://www.reddit.com/r/{subreddit}/comments/{post_id}/" if post_id and subreddit else ""
    
    sentiment_entry = {
        "text": data.get("text", ""),
        "sentiment": data.get("sentiment", "neutral"),
        "score": data.get("score", 0.0),
        "source": data.get("source", "unknown"),
        "keyword": data.get("keyword", ""),
        "reddit_url": reddit_url,
        "timestamp": datetime.now().isoformat()
    }
    
    sentiment_data.append(sentiment_entry)
    
    # Enviar para clientes WebSocket conectados
    for client in connected_clients:
        try:
            await client.send_text(json.dumps(sentiment_entry))
        except:
            connected_clients.remove(client)
    
    return {"status": "received"}

@app.get("/api/v1/status")
async def get_status():
    # Mostrar palavras-chave únicas dos dados atuais
    keywords_in_data = list(set(item.get("keyword", "") for item in sentiment_data if item.get("keyword")))
    return {
        "active_agents": len(registered_agents),
        "total_analyses": len(sentiment_data),
        "connected_clients": len(connected_clients),
        "keywords_in_data": keywords_in_data
    }

@app.get("/api/v1/config")
async def get_config():
    import json
    import os
    # Usar caminho absoluto
    config_path = os.path.join(os.getcwd(), "keywords_config.json")
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            print(f"Configuração carregada: {config}")
            return config
    except FileNotFoundError:
        default_config = {
            "keywords": [],
            "subreddits": [],
            "negative_keywords": [],
            "collection_interval": 60,
            "posts_per_keyword": 10
        }
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2)
        return default_config

@app.post("/api/v1/config")
async def update_config(config: dict):
    import json
    import os
    # Usar caminho absoluto
    config_path = os.path.join(os.getcwd(), "keywords_config.json")
    try:
        print(f"Recebendo configuração: {config}")
        
        # Validação 1: Deve ter pelo menos uma palavra-chave
        if not config.get('keywords', []):
            return {
                "status": "error", 
                "message": "Adicione pelo menos uma palavra-chave para monitorar"
            }
        
        # Validação 2: Deve ter pelo menos um subreddit
        if not config.get('subreddits', []):
            return {
                "status": "error", 
                "message": "Adicione pelo menos um subreddit onde buscar as palavras-chave"
            }
        
        # Validação 3: palavras-chave não podem ser iguais aos subreddits
        keywords = [k.lower() for k in config.get('keywords', [])]
        subreddits = [s.lower() for s in config.get('subreddits', [])]
        
        conflicts = set(keywords) & set(subreddits)
        if conflicts:
            return {
                "status": "error", 
                "message": f"Palavras-chave não podem ser iguais aos subreddits: {', '.join(conflicts)}"
            }
        
        print(f"Salvando em: {config_path}")
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        # Verificar se foi salvo
        with open(config_path, 'r', encoding='utf-8') as f:
            saved_config = json.load(f)
            print(f"Verificação - configuração salva: {saved_config}")
        
        # Limpar dados antigos quando configuração muda
        global sentiment_data
        old_count = len(sentiment_data)
        sentiment_data.clear()
        print(f"Dados antigos limpos: {old_count} registros removidos")
        
        return {"status": "updated", "config": config, "cleared_data": old_count}
    except Exception as e:
        print(f"Erro ao salvar configuração: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/api/v1/reload-config")
async def force_reload():
    """Força todos os agentes a recarregarem a configuração"""
    reload_message = {"type": "reload_config"}
    for client in connected_clients:
        try:
            await client.send_text(json.dumps(reload_message))
        except:
            pass
    return {"status": "reload_requested"}

@app.post("/api/v1/clear-data")
async def clear_old_data():
    """Limpa dados antigos de sentimento"""
    global sentiment_data
    old_count = len(sentiment_data)
    sentiment_data.clear()
    return {"status": "cleared", "removed_count": old_count}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)