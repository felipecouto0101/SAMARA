import React, { useState, useEffect } from 'react';

function ConfigPanel() {
  const [config, setConfig] = useState({
    keywords: [],
    subreddits: [],
    negative_keywords: [],
    collection_interval: 60,
    posts_per_keyword: 10
  });
  const [keywordInput, setKeywordInput] = useState('');
  const [subredditInput, setSubredditInput] = useState('');
  const [negativeKeywordInput, setNegativeKeywordInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [modal, setModal] = useState({ show: false, type: '', title: '', message: '' });

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/config');
      const data = await response.json();
      setConfig(data);
    } catch (error) {
      console.error('Erro ao carregar configuração:', error);
    }
  };

  const addKeyword = () => {
    if (keywordInput.trim() && !config.keywords.includes(keywordInput.trim())) {
      setConfig(prev => ({
        ...prev,
        keywords: [...prev.keywords, keywordInput.trim()]
      }));
      setKeywordInput('');
    }
  };

  const removeKeyword = (keyword) => {
    setConfig(prev => ({
      ...prev,
      keywords: prev.keywords.filter(k => k !== keyword)
    }));
  };

  const addSubreddit = () => {
    if (subredditInput.trim() && !config.subreddits.includes(subredditInput.trim())) {
      setConfig(prev => ({
        ...prev,
        subreddits: [...prev.subreddits, subredditInput.trim()]
      }));
      setSubredditInput('');
    }
  };

  const removeSubreddit = (subreddit) => {
    setConfig(prev => ({
      ...prev,
      subreddits: prev.subreddits.filter(s => s !== subreddit)
    }));
  };

  const addNegativeKeyword = () => {
    if (negativeKeywordInput.trim() && !config.negative_keywords.includes(negativeKeywordInput.trim())) {
      setConfig(prev => ({
        ...prev,
        negative_keywords: [...prev.negative_keywords, negativeKeywordInput.trim()]
      }));
      setNegativeKeywordInput('');
    }
  };

  const removeNegativeKeyword = (keyword) => {
    setConfig(prev => ({
      ...prev,
      negative_keywords: prev.negative_keywords.filter(k => k !== keyword)
    }));
  };

  const saveConfig = async () => {
    setLoading(true);
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/config', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });
      
      const result = await response.json();
      
      if (result.status === 'updated') {
        setModal({
          show: true,
          type: 'success',
          title: 'Configuração Salva!',
          message: 'Suas alterações foram salvas com sucesso. O sistema já está usando as novas configurações.'
        });
      } else {
        setModal({
          show: true,
          type: 'error',
          title: 'Erro ao Salvar',
          message: result.message || 'Ocorreu um erro inesperado ao salvar a configuração.'
        });
      }
    } catch (error) {
      setModal({
        show: true,
        type: 'error',
        title: 'Erro de Conexão',
        message: 'Não foi possível conectar ao servidor. Verifique se o backend está rodando.'
      });
      console.error('Erro:', error);
    }
    
    setLoading(false);
  };

  const closeModal = () => {
    setModal({ show: false, type: '', title: '', message: '' });
  };

  return (
    <div className="config-panel">
      <h2>⚙️ Configuração do Sistema</h2>
      
      <div className="config-section">
        <h3>🔍 Palavras-chave para Monitorar</h3>
        <p>Adicione palavras ou frases que deseja monitorar no Reddit</p>
        
        <div className="input-group">
          <div style={{ display: 'flex', gap: '10px' }}>
            <input
              type="text"
              value={keywordInput}
              onChange={(e) => setKeywordInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && addKeyword()}
              placeholder="Ex: Bitcoin, Flamengo, iPhone..."
            />
            <button className="btn btn-primary" onClick={addKeyword}>
              Adicionar
            </button>
          </div>
        </div>
        
        <div className="tag-input">
          {config.keywords.map((keyword, index) => (
            <div key={index} className="tag">
              {keyword}
              <button onClick={() => removeKeyword(keyword)}>×</button>
            </div>
          ))}
          {config.keywords.length === 0 && (
            <span style={{ color: '#999', fontStyle: 'italic' }}>
              Nenhuma palavra-chave configurada
            </span>
          )}
        </div>
      </div>

      <div className="config-section">
        <h3>🚫 Palavras Negativas (Opcional)</h3>
        <p>Adicione palavras que devem ser filtradas ou excluídas da análise</p>
        
        <div className="input-group">
          <div style={{ display: 'flex', gap: '10px' }}>
            <input
              type="text"
              value={negativeKeywordInput}
              onChange={(e) => setNegativeKeywordInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && addNegativeKeyword()}
              placeholder="Ex: spam, bot, fake..."
            />
            <button className="btn btn-primary" onClick={addNegativeKeyword}>
              Adicionar
            </button>
          </div>
        </div>
        
        <div className="tag-input">
          {config.negative_keywords.map((keyword, index) => (
            <div key={index} className="tag negative-tag">
              {keyword}
              <button onClick={() => removeNegativeKeyword(keyword)}>×</button>
            </div>
          ))}
          {config.negative_keywords.length === 0 && (
            <span style={{ color: '#999', fontStyle: 'italic' }}>
              Nenhuma palavra negativa configurada
            </span>
          )}
        </div>
      </div>

      <div className="config-section">
        <h3>📱 Subreddits</h3>
        <p>Escolha onde buscar as palavras-chave</p>
        
        <div className="input-group">
          <div style={{ display: 'flex', gap: '10px' }}>
            <input
              type="text"
              value={subredditInput}
              onChange={(e) => setSubredditInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && addSubreddit()}
              placeholder="Ex: brasil, futebol, technology..."
            />
            <button className="btn btn-primary" onClick={addSubreddit}>
              Adicionar
            </button>
          </div>
        </div>
        
        <div className="tag-input">
          {config.subreddits.map((subreddit, index) => (
            <div key={index} className="tag">
              r/{subreddit}
              <button onClick={() => removeSubreddit(subreddit)}>×</button>
            </div>
          ))}
          {config.subreddits.length === 0 && (
            <span style={{ color: '#999', fontStyle: 'italic' }}>
              Nenhum subreddit configurado
            </span>
          )}
        </div>
      </div>

      <div className="config-section">
        <h3>⚙️ Configurações Avançadas</h3>
        
        <div className="input-group">
          <label>Intervalo de Coleta (segundos)</label>
          <input
            type="number"
            value={config.collection_interval}
            onChange={(e) => setConfig(prev => ({
              ...prev,
              collection_interval: parseInt(e.target.value) || 60
            }))}
            min="30"
            max="3600"
          />
        </div>
        
        <div className="input-group">
          <label>Posts por Palavra-chave</label>
          <input
            type="number"
            value={config.posts_per_keyword}
            onChange={(e) => setConfig(prev => ({
              ...prev,
              posts_per_keyword: parseInt(e.target.value) || 10
            }))}
            min="1"
            max="100"
          />
        </div>
      </div>

      <div style={{ textAlign: 'center', marginTop: '20px' }}>
        <button 
          className="btn btn-primary" 
          onClick={saveConfig}
          disabled={loading || config.keywords.length === 0 || config.subreddits.length === 0}
          style={{ fontSize: '16px', padding: '12px 30px' }}
        >
          {loading ? 'Salvando...' : '💾 Salvar Configuração'}
        </button>
        

      </div>

      {modal.show && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className={`modal-header ${modal.type}`}>
              <h3>{modal.title}</h3>
              <button className="modal-close" onClick={closeModal}>×</button>
            </div>
            <div className="modal-body">
              <p>{modal.message}</p>
            </div>
            <div className="modal-footer">
              <button className="btn btn-primary" onClick={closeModal}>
                OK
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ConfigPanel;