<div align="center">
  <h1>🚀 SAMARA</h1>
  <h3>Sistema de Análise e Monitoramento em Tempo Real Baseado em Agentes</h3>
  
  <p>
    <strong>Monitore o sentimento da internet sobre qualquer tópico em tempo real!</strong>
  </p>
  
  <p>
    <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
    <img src="https://img.shields.io/badge/React-18+-61DAFB.svg" alt="React">
    <img src="https://img.shields.io/badge/FastAPI-Latest-009688.svg" alt="FastAPI">
    <img src="https://img.shields.io/badge/GraphQL-E10098.svg" alt="GraphQL">
    <img src="https://img.shields.io/badge/WebSocket-Real--time-orange.svg" alt="WebSocket">
  </p>
</div>

---

## 🎯 O que é o SAMARA?

O SAMARA é um sistema inteligente que monitora **automaticamente** o que as pessoas estão falando sobre qualquer assunto no Reddit, analisando se os comentários são **positivos**, **negativos** ou **neutros**.

### 🌟 Por que usar?
- 📊 **Monitore sua marca** - Veja o que falam sobre sua empresa
- ⚽ **Acompanhe seu time** - Saiba o sentimento da torcida
- 🎬 **Analise produtos** - Descubra a opinião sobre filmes, jogos, etc.
- 📈 **Tome decisões** - Use dados reais para estratégias
- ⚠️ **Gestão de Risco** - Detecte crises reputacionais antes que se espalhem

---

## ✨ Funcionalidades

| Recurso | Descrição |
|---------|-----------|
| 🔍 **Coleta Inteligente** | Busca posts no Reddit sobre suas palavras-chave |
| 🧠 **Análise Avançada** | IA que entende português, gírias e emojis |
| 📊 **Dashboard Interativo** | Gráficos bonitos e fáceis de entender |
| ⚡ **Tempo Real** | Atualizações instantâneas via WebSocket |
| 🎯 **Filtros Precisos** | Configure palavras positivas e negativas |
| 🔗 **Links Diretos** | Acesse os posts originais no Reddit |
| ⚠️ **Análise de Risco** | Classificação automática de risco reputacional |

---

## ⚠️ Gestão de Risco Reputacional

O SAMARA não apenas monitora sentimentos, mas **classifica automaticamente o risco reputacional** baseado na proporção de comentários negativos:

### 🟢 **Risco Baixo** 
- Situação favorável com poucos sentimentos negativos
- Reputação estável, continue monitorando

### 🟡 **Risco Médio**
- Aumento de sentimentos negativos detectado
- **Ação recomendada:** Investigar causas e ajustar estratégia

### 🔴 **Risco Alto**
- Situação crítica com alta concentração de negatividade
- **Ação urgente:** Implementar plano de gestão de crise

> **💡 Por que isso importa?** Crises reputacionais podem causar perdas financeiras significativas. O SAMARA permite detectar problemas **antes** que se tornem virais, dando tempo para ação preventiva.

---

## 🚀 Instalação Rápida

### Pré-requisitos
- Python 3.8+
- Node.js 16+

### 1️⃣ Clone o projeto
```bash
git clone https://github.com/felipecouto0101/SAMARA.git
cd SAMARA
```

### 2️⃣ Instale as dependências Python
```bash
pip install -r requirements.txt
```

### 3️⃣ Instale as dependências do Frontend
```bash
cd frontend
npm install
cd ..
```

### 4️⃣ Execute o sistema

**Terminal 1 - Backend:**
```bash
cd backend
python main.py
```

**Terminal 2 - Coletor:**
```bash
cd agents/collector
python reddit_collector.py
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm start
```

### 5️⃣ Acesse o sistema
🌐 **Interface:** http://localhost:3000

---

## 🎮 Como Usar

### 1. Configure suas palavras-chave
- Acesse a aba **"⚙️ Configuração"**
- Adicione palavras que quer monitorar (ex: "Flamengo", "iPhone")
- Escolha os subreddits (ex: "futebol", "brasil", "technology")
- Adicione palavras negativas para filtrar (opcional)

### 2. Monitore os resultados
- **📊 Dashboard:** Veja gráficos e estatísticas
- **📄 Posts:** Leia os posts coletados com análise
- **🔗 Links:** Clique para ver o post original no Reddit

### 3. Analise os dados
- **Verde** 🟢 = Sentimento Positivo
- **Vermelho** 🔴 = Sentimento Negativo  
- **Cinza** ⚪ = Sentimento Neutro

---

## 🧠 Como Funciona a IA

Nossa IA analisa textos usando:

### 📝 Palavras-chave
- **Positivas:** incrível, ótimo, show, foda, top, etc.
- **Negativas:** terrível, ruim, ódio, merda, etc.

### 😀 Emojis
- **Positivos:** 😀😍🔥👍⭐
- **Negativos:** 😢😭😠💔👎

### 🔥 Intensificadores
- "muito bom" = mais positivo
- "super ruim" = mais negativo

### 🚫 Negações
- "não gostei" = negativo
- "não é ruim" = positivo

---

## 🏗️ Arquitetura Técnica

O SAMARA utiliza uma **arquitetura baseada em agentes** com separação clara de responsabilidades:

```
🌐 Frontend (React)     ←→     🔧 Backend (FastAPI)
                                      ↕️
🤖 Agente Coletor      ←→     🧠 Agente Analisador
        ↓                            ↓
   📱 Reddit API              💾 Banco de Dados
```

### 🎯 Princípios Arquiteturais
- **Modularidade:** Cada componente tem responsabilidade específica
- **Comunicação Assíncrona:** WebSocket para tempo real, GraphQL para consultas
- **Agentes Especializados:** Coleta e análise independentes
- **Interface Reativa:** React com atualizações em tempo real

### 🔧 Tecnologias
- **Backend:** FastAPI + WebSocket + GraphQL
- **Frontend:** React.js + Apollo Client + Recharts
- **Agentes:** Python + Protocolo MCP
- **Dados:** Reddit API (gratuita)

> 📖 **Documentação completa:** Veja [ARCHITECTURE.md](ARCHITECTURE.md) para detalhes técnicos

---

## 📁 Estrutura do Projeto

```
projeto_samara/
├── 🔧 backend/              # Servidor principal
│   ├── main.py             # API FastAPI
│   └── keywords_config.json # Configurações
├── 🤖 agents/              # Agentes inteligentes
│   ├── collector/          # Coleta dados do Reddit
│   └── analyzer/           # Analisa sentimentos
├── 🌐 frontend/            # Interface web
│   ├── src/components/     # Componentes React
│   └── public/            # Arquivos estáticos
├── 🔗 shared/             # Código compartilhado
│   └── mcp/               # Protocolo de comunicação
└── 📋 requirements.txt     # Dependências Python
```

---

## 🌐 Endpoints da API

| Endpoint | Descrição |
|----------|-----------|
| `http://localhost:3000` | 🌐 Interface principal |
| `http://localhost:8000` | 🔧 API Backend |
| `http://localhost:8000/graphql` | 📊 GraphQL Playground |
| `ws://localhost:8000/ws` | ⚡ WebSocket tempo real |

---




