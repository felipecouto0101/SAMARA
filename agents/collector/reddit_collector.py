import asyncio
import aiohttp
import sys
import os
import json
import re
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.mcp.protocol import MCPClient, MCPMessage

class RedditCollector:
    def __init__(self, agent_id: str = "reddit_collector"):
        self.agent_id = agent_id
        self.reddit_url = "https://www.reddit.com/r/{}/search.json?q={}&restrict_sr=1&sort=new&limit={}"
        self.last_collection = {}
        self.load_config()
    
    def contains_exact_word(self, text: str, keyword: str) -> bool:
        """Verifica se o texto contém a palavra-chave como palavra completa"""
        pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
        return bool(re.search(pattern, text.lower()))
    
    def contains_negative_keywords(self, text: str) -> bool:
        """Verifica se o texto contém alguma palavra-chave negativa"""
        for neg_keyword in self.negative_keywords:
            if self.contains_exact_word(text, neg_keyword):
                return True
        return False
    
    def load_config(self):
        # Tentar primeiro na pasta backend, depois na raiz
        backend_path = os.path.join(os.path.dirname(__file__), '..', '..', 'backend', 'keywords_config.json')
        root_path = os.path.join(os.path.dirname(__file__), '..', '..', 'keywords_config.json')
        
        config_path = backend_path if os.path.exists(backend_path) else root_path
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.keywords = config.get("keywords", [])
                self.negative_keywords = config.get("negative_keywords", [])
                self.subreddits = config.get("subreddits", [])
                self.collection_interval = config.get("collection_interval", 60)
                self.posts_per_keyword = config.get("posts_per_keyword", 10)
        except FileNotFoundError:
            # Configuração vazia - usuário deve configurar tudo
            self.keywords = []
            self.negative_keywords = []
            self.subreddits = []
            self.collection_interval = 60
            self.posts_per_keyword = 10
    
    async def collect_posts_by_keyword(self, subreddit: str, keyword: str, limit: int = 5):
        # Tentar busca por palavra-chave primeiro
        search_url = self.reddit_url.format(subreddit, keyword, limit)
        # Fallback: posts recentes do subreddit
        fallback_url = f"https://www.reddit.com/r/{subreddit}/new.json?limit={limit}"
        
        headers = {"User-Agent": "SAMARA/1.0"}
        
        async with aiohttp.ClientSession() as session:
            for url_type, url in [("search", search_url), ("recent", fallback_url)]:
                try:
                    print(f"Tentando {url_type} em r/{subreddit} para '{keyword}'")
                    async with session.get(url, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            posts = []
                            
                            for post in data["data"]["children"]:
                                post_data = post["data"]
                                post_id = post_data["id"]
                                post_subreddit = post_data["subreddit"].lower()
                                title = post_data["title"].lower()
                                text = post_data.get("selftext", "").lower()
                                
                                # Com restrict_sr=1, todos os posts já são do subreddit correto
                                
                                # Verificar se contém a palavra-chave como palavra completa
                                full_content = title + " " + text
                                if not self.contains_exact_word(full_content, keyword):
                                    continue
                                
                                # Verificar se contém palavras-chave negativas
                                if self.contains_negative_keywords(full_content):
                                    print(f"Post rejeitado por palavra negativa: {full_content[:50]}...")
                                    continue
                                
                                # Evitar posts duplicados
                                if len(self.last_collection) > 50:
                                    self.last_collection.clear()
                                    print("Cache de duplicados limpo")
                                
                                if post_id not in self.last_collection:
                                    posts.append({
                                        "id": post_id,
                                        "title": post_data["title"],
                                        "text": post_data.get("selftext", ""),
                                        "score": post_data["score"],
                                        "subreddit": subreddit,  # Usar subreddit configurado
                                        "keyword": keyword,
                                        "created_utc": post_data["created_utc"]
                                    })
                                    self.last_collection[post_id] = True
                                    print(f"Post aceito de r/{subreddit}: {post_data['title'][:50]}...")
                            
                            print(f"Encontrados {len(posts)} posts em r/{subreddit} ({url_type})")
                            if posts:  # Se encontrou posts, retornar
                                return posts
                        else:
                            print(f"Erro HTTP {response.status} em r/{subreddit}")
                except Exception as e:
                    print(f"Erro ao coletar de r/{subreddit} ({url_type}): {e}")
            
            return []  # Retornar vazio se ambas as tentativas falharam
    
    def set_keywords(self, keywords: list):
        """Permite definir palavras-chave personalizadas"""
        self.keywords = keywords
        print(f"Palavras-chave atualizadas: {keywords}")
    
    async def run(self):
        async with MCPClient(self.agent_id) as mcp:
            await mcp.register_agent("collector")
            
            # Forçar reload da configuração na inicialização
            self.load_config()
            print(f"Agente {self.agent_id} registrado")
            print(f"Configuração carregada: {self.keywords}")
            print(f"Subreddits: {self.subreddits}")
            
            while True:
                # Recarregar configuração a cada ciclo
                old_keywords = self.keywords.copy()
                self.load_config()
                
                # Se não há palavras-chave, aguardar
                if not self.keywords:
                    print("⚠️  Nenhuma palavra-chave configurada. Aguardando configuração...")
                    print("   Configure palavras-chave em: http://localhost:3000")
                    await asyncio.sleep(2)  # Verificar a cada 2 segundos
                    continue
                
                # Se não há subreddits, aguardar
                if not self.subreddits:
                    print("⚠️  Nenhum subreddit configurado. Aguardando configuração...")
                    print("   Configure subreddits em: http://localhost:3000")
                    await asyncio.sleep(2)  # Verificar a cada 2 segundos
                    continue
                
                if old_keywords != self.keywords:
                    print(f"*** CONFIGURAÇÃO ALTERADA IMEDIATAMENTE ***")
                    print(f"Antes: {old_keywords}")
                    print(f"Agora: {self.keywords}")
                    # Limpar cache quando configuração muda
                    self.last_collection.clear()
                    print("Iniciando coleta imediata com nova configuração...")
                    # Pular o sleep para coletar imediatamente
                    collected_count = 0
                    for keyword in self.keywords:
                        for subreddit in self.subreddits:
                            posts = await self.collect_posts_by_keyword(subreddit, keyword, self.posts_per_keyword)
                            for post in posts:
                                full_text = f"{post['title']} {post['text']}".strip()
                                
                                # Verificar se contém a palavra-chave como palavra completa
                                if not self.contains_exact_word(full_text, keyword):
                                    continue
                                
                                # Verificar se contém palavras-chave negativas
                                if self.contains_negative_keywords(full_text):
                                    continue
                                
                                if len(full_text) > 10:
                                    message = MCPMessage(
                                        model={
                                            "text": full_text,
                                            "source": f"reddit_r_{subreddit}_{keyword}",
                                            "original_score": post["score"],
                                            "keyword": keyword
                                        },
                                        context={
                                            "post_id": post["id"],
                                            "subreddit": subreddit,
                                            "keyword": keyword,
                                            "created_utc": post["created_utc"]
                                        },
                                        agent_id=self.agent_id,
                                        message_type="raw_text",
                                        timestamp=datetime.now().isoformat()
                                    )
                                    await mcp.send_message(message)
                                    print(f"[{keyword}] Coletado imediatamente: {full_text[:60]}...")
                                    collected_count += 1
                            await asyncio.sleep(1)
                    print(f"Coleta imediata concluída: {collected_count} posts")
                    continue  # Pular para próximo ciclo
                
                print(f"Coletando para: {self.keywords}")
                print(f"Subreddits alvo: {self.subreddits}")
                print(f"Palavras negativas: {self.negative_keywords}")
                
                # Limpar cache de duplicados periodicamente
                if len(self.last_collection) > 20:
                    self.last_collection.clear()
                    print("Cache de duplicados limpo - coletando posts novamente")
                
                collected_count = 0
                
                for keyword in self.keywords:
                    for subreddit in self.subreddits:
                        posts = await self.collect_posts_by_keyword(subreddit, keyword, self.posts_per_keyword)
                        
                        for post in posts:
                            # Combinar título e texto para análise
                            full_text = f"{post['title']} {post['text']}".strip()
                            
                            # Verificar novamente se contém a palavra-chave como palavra completa
                            if not self.contains_exact_word(full_text, keyword):
                                continue
                            
                            # Verificar se contém palavras-chave negativas
                            if self.contains_negative_keywords(full_text):
                                continue
                            
                            if len(full_text) > 10:
                                message = MCPMessage(
                                    model={
                                        "text": full_text,
                                        "source": f"reddit_r_{subreddit}_{keyword}",
                                        "original_score": post["score"],
                                        "keyword": keyword
                                    },
                                    context={
                                        "post_id": post["id"],
                                        "subreddit": subreddit,
                                        "keyword": keyword,
                                        "created_utc": post["created_utc"]
                                    },
                                    agent_id=self.agent_id,
                                    message_type="raw_text",
                                    timestamp=datetime.now().isoformat()
                                )
                                
                                # Enviar dados coletados para análise
                                await mcp.send_message(message)
                                print(f"[{keyword}] Coletado: {full_text[:60]}...")
                                collected_count += 1
                        
                        # Pequena pausa entre requisições para não sobrecarregar a API
                        await asyncio.sleep(3)  # Mais tempo entre requisições
                
                print(f"Ciclo completo: {collected_count} posts coletados")
                print(f"Próximo ciclo em {self.collection_interval} segundos (verificando configuração a cada 2s)...")
                
                # Verificar configuração a cada 2 segundos durante o intervalo
                for i in range(0, self.collection_interval, 2):
                    await asyncio.sleep(2)
                    # Verificar se configuração mudou
                    old_config = self.keywords.copy()
                    self.load_config()
                    if old_config != self.keywords:
                        print("*** CONFIGURAÇÃO MUDOU - INTERROMPENDO ESPERA ***")
                        break  # Sair do loop de espera e iniciar novo ciclo imediatamente

if __name__ == "__main__":
    collector = RedditCollector()
    asyncio.run(collector.run())