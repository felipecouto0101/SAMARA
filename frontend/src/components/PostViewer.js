import React, { useState, useEffect } from 'react';

function PostViewer() {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({ total: 0, positive: 0, negative: 0, neutral: 0 });

  useEffect(() => {
    fetchPosts();
    
    // WebSocket para atualizações em tempo real
    const ws = new WebSocket('ws://localhost:8000/ws');
    
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type !== 'reload_config' && data.text) {
          setPosts(prev => [data, ...prev.slice(0, 49)]);
        }
      } catch (error) {
        console.error('Erro ao processar mensagem WebSocket:', error);
      }
    };

    return () => ws.close();
  }, []);

  const fetchPosts = async () => {
    try {
      const query = `
        query {
          getRecentSentiments(limit: 50) {
            id
            text
            sentiment
            score
            source
            keyword
            redditUrl
            timestamp
          }
        }
      `;
      
      const response = await fetch('http://localhost:8000/graphql', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query }),
      });
      
      const result = await response.json();
      if (result.data && result.data.getRecentSentiments) {
        setPosts(result.data.getRecentSentiments);
        
        // Calcular estatísticas
        const postsData = result.data.getRecentSentiments;
        const total = postsData.length;
        const positive = postsData.filter(p => p.sentiment === 'positive').length;
        const negative = postsData.filter(p => p.sentiment === 'negative').length;
        const neutral = total - positive - negative;
        setStats({ total, positive, negative, neutral });
      }
      setLoading(false);
    } catch (error) {
      console.error('Erro ao buscar posts:', error);
      setLoading(false);
    }
  };

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleString('pt-BR');
  };

  const getProfessionalVerdict = () => {
    const { total, positive, negative, neutral } = stats;
    
    if (total === 0) return null;
    
    const positivePercent = (positive / total) * 100;
    const negativePercent = (negative / total) * 100;
    const neutralPercent = (neutral / total) * 100;
    
    let analysis, recommendation, riskLevel, color, icon;
    
    if (positivePercent >= 70) {
      analysis = `Análise indica percepção altamente favorável com ${positivePercent.toFixed(1)}% de sentimentos positivos. O engajamento demonstra alta satisfação e aprovação do público-alvo.`;
      recommendation = "Recomenda-se manter a estratégia atual e amplificar as ações que geram essa percepção positiva. Momento ideal para expansão de campanhas.";
      riskLevel = "Baixo";
      color = "#4CAF50";
      icon = "📈";
    } else if (positivePercent >= 50) {
      analysis = `Cenário favorável identificado com ${positivePercent.toFixed(1)}% de sentimentos positivos. A percepção geral mantém-se em território positivo com engajamento satisfatório.`;
      recommendation = "Continuar monitoramento ativo e implementar melhorias incrementais para elevar ainda mais a percepção positiva.";
      riskLevel = "Baixo";
      color = "#8BC34A";
      icon = "📊";
    } else if (negativePercent >= 60) {
      analysis = `Situação crítica detectada com ${negativePercent.toFixed(1)}% de sentimentos negativos. Requer intervenção imediata para mitigar impactos reputacionais.`;
      recommendation = "Implementar plano de gestão de crise, identificar causas raiz dos sentimentos negativos e desenvolver estratégia de recuperação da imagem.";
      riskLevel = "Alto";
      color = "#F44336";
      icon = "⚠️";
    } else if (negativePercent >= 40) {
      analysis = `Tendência negativa preocupante com ${negativePercent.toFixed(1)}% de sentimentos negativos. Situação demanda atenção e ação corretiva.`;
      recommendation = "Investigar fatores contribuintes, ajustar estratégia de comunicação e implementar medidas preventivas para reversão do quadro.";
      riskLevel = "Médio";
      color = "#FF9800";
      icon = "📉";
    } else {
      analysis = `Percepção equilibrada observada com distribuição: ${positivePercent.toFixed(1)}% positivos, ${negativePercent.toFixed(1)}% negativos, ${neutralPercent.toFixed(1)}% neutros.`;
      recommendation = "Manter monitoramento contínuo e implementar ações para converter sentimentos neutros em positivos através de engajamento direcionado.";
      riskLevel = "Baixo";
      color = "#2196F3";
      icon = "⚖️";
    }
    
    return { analysis, recommendation, riskLevel, color, icon, positivePercent, negativePercent, neutralPercent };
  };

  if (loading) {
    return <div className="loading">Carregando posts...</div>;
  }

  return (
    <div className="posts-viewer">
      <div className="posts-header">
        <h2>📄 Posts Analisados</h2>
        <div className="posts-counter">
          <span className="counter-label">Total coletado:</span>
          <span className="counter-number">{stats.total}</span>
          <span className="counter-text">posts</span>
        </div>
      </div>
      
      {getProfessionalVerdict() && (
        <div className="professional-verdict">
          <div className="verdict-header-pro">
            <span className="verdict-icon">{getProfessionalVerdict().icon}</span>
            <h3>Relatório de Análise de Sentimentos</h3>
            <span className={`risk-badge risk-${getProfessionalVerdict().riskLevel.toLowerCase()}`} title="Risco Reputacional: Indica o nível de atenção necessário baseado na proporção de sentimentos negativos">
              Risco: {getProfessionalVerdict().riskLevel}
            </span>
          </div>
          
          <div className="verdict-content">
            <div className="analysis-section">
              <h4>📋 Análise Técnica</h4>
              <p>{getProfessionalVerdict().analysis}</p>
              
              <div className="risk-explanation">
                <h5>ℹ️ Sobre o Risco Reputacional:</h5>
                <p><strong>Baixo:</strong> Situação favorável, poucos sentimentos negativos detectados.</p>
                <p><strong>Médio:</strong> Atenção necessária, aumento de sentimentos negativos pode impactar a reputação.</p>
                <p><strong>Alto:</strong> Situação crítica, ação imediata recomendada para evitar danos reputacionais.</p>
              </div>
            </div>
            

            
            <div className="metrics-summary">
              <div className="metric">
                <span className="metric-label">Positivos:</span>
                <span className="metric-value positive">{getProfessionalVerdict().positivePercent.toFixed(1)}%</span>
              </div>
              <div className="metric">
                <span className="metric-label">Negativos:</span>
                <span className="metric-value negative">{getProfessionalVerdict().negativePercent.toFixed(1)}%</span>
              </div>
              <div className="metric">
                <span className="metric-label">Neutros:</span>
                <span className="metric-value neutral">{getProfessionalVerdict().neutralPercent.toFixed(1)}%</span>
              </div>
            </div>
          </div>
        </div>
      )}
      
      {posts.length === 0 ? (
        <div style={{ 
          background: 'white', 
          padding: '30px', 
          borderRadius: '8px', 
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
          textAlign: 'center'
        }}>
          <h3>📭 Nenhum post encontrado</h3>
          <p>Configure suas palavras-chave e inicie o coletor para ver posts aqui.</p>
          <p>Os posts aparecerão automaticamente conforme forem coletados e analisados.</p>
        </div>
      ) : (
        <div className="posts-list">
          {posts.map((post, index) => (
            <div key={index} className={`post-item ${post.sentiment}`}>
              <div className="post-text">
                {post.text}
              </div>
              
              <div className="post-meta">
                <div className="meta-row">
                  <span className={`sentiment-badge ${post.sentiment}`}>
                    {post.sentiment === 'positive' ? '😊 Positivo' : 
                     post.sentiment === 'negative' ? '😞 Negativo' : 
                     '😐 Neutro'}
                  </span>
                  
                  <span className="score-badge">
                    Score: {post.score?.toFixed(2) || '0.00'}
                  </span>
                </div>
                
                <div className="meta-row">
                  {post.keyword && (
                    <span className="keyword-badge">
                      🏷️ {post.keyword}
                    </span>
                  )}
                  
                  <span className="source-badge">
                    📱 {post.source}
                  </span>
                </div>
                
                <div className="meta-row">
                  <span className="time-badge">
                    🕰️ {formatTimestamp(post.timestamp)}
                  </span>
                  
                  {post.redditUrl && (
                    <a 
                      href={post.redditUrl} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="reddit-link"
                    >
                      🔗 Ver no Reddit
                    </a>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default PostViewer;