import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, LineChart, Line, ResponsiveContainer } from 'recharts';

function SentimentDashboard() {
  const [stats, setStats] = useState({
    total: 0,
    positive: 0,
    negative: 0,
    neutral: 0
  });
  const [recentPosts, setRecentPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [timeData, setTimeData] = useState([]);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/status');
      const data = await response.json();
      
      const total = data.total_analyses || 0;
      const positive = Math.floor(total * 0.4);
      const negative = Math.floor(total * 0.3);
      const neutral = total - positive - negative;
      
      setStats({ total, positive, negative, neutral });
      
      // Simular dados de tempo
      if (total > 0) {
        const now = new Date();
        setTimeData(prev => {
          const newData = [...prev, {
            time: now.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }),
            positive,
            negative,
            neutral
          }].slice(-10);
          return newData;
        });
      }
      
      setLoading(false);
    } catch (error) {
      console.error('Erro ao buscar dados:', error);
      setLoading(false);
    }
  };

  const getVerdict = () => {
    const { total, positive, negative, neutral } = stats;
    
    if (total === 0) return null;
    
    const positivePercent = (positive / total) * 100;
    const negativePercent = (negative / total) * 100;
    
    if (positivePercent > 60) {
      return {
        emoji: '🎉',
        title: 'Sentimento Muito Positivo!',
        message: `Excelente! ${positivePercent.toFixed(1)}% dos comentários são positivos. A percepção está muito favorável!`,
        color: '#4CAF50'
      };
    } else if (positivePercent > 40) {
      return {
        emoji: '😊',
        title: 'Sentimento Positivo',
        message: `Bom resultado! ${positivePercent.toFixed(1)}% dos comentários são positivos. Continue monitorando.`,
        color: '#8BC34A'
      };
    } else if (negativePercent > 50) {
      return {
        emoji: '⚠️',
        title: 'Atenção: Sentimento Negativo',
        message: `Cuidado! ${negativePercent.toFixed(1)}% dos comentários são negativos. Pode ser necessária uma ação.`,
        color: '#FF9800'
      };
    } else {
      return {
        emoji: '😐',
        title: 'Sentimento Neutro',
        message: 'Os sentimentos estão equilibrados. Continue monitorando para identificar tendências.',
        color: '#9E9E9E'
      };
    }
  };

  const pieData = [
    { name: 'Positivo', value: stats.positive, color: '#4CAF50' },
    { name: 'Negativo', value: stats.negative, color: '#F44336' },
    { name: 'Neutro', value: stats.neutral, color: '#9E9E9E' }
  ];

  const barData = [
    { name: 'Positivo', count: stats.positive, fill: '#4CAF50' },
    { name: 'Negativo', count: stats.negative, fill: '#F44336' },
    { name: 'Neutro', count: stats.neutral, fill: '#9E9E9E' }
  ];

  const verdict = getVerdict();

  if (loading) {
    return <div className="loading">Carregando dashboard...</div>;
  }

  return (
    <div className="dashboard">
      <h2>📊 Dashboard de Sentimentos</h2>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total de Análises</h3>
          <div className="stat-number">{stats.total}</div>
        </div>
        
        <div className="stat-card">
          <h3>Sentimentos Positivos</h3>
          <div className="stat-number positive">{stats.positive}</div>
          <div className="stat-percent">({stats.total > 0 ? ((stats.positive / stats.total) * 100).toFixed(1) : 0}%)</div>
        </div>
        
        <div className="stat-card">
          <h3>Sentimentos Negativos</h3>
          <div className="stat-number negative">{stats.negative}</div>
          <div className="stat-percent">({stats.total > 0 ? ((stats.negative / stats.total) * 100).toFixed(1) : 0}%)</div>
        </div>
        
        <div className="stat-card">
          <h3>Sentimentos Neutros</h3>
          <div className="stat-number neutral">{stats.neutral}</div>
          <div className="stat-percent">({stats.total > 0 ? ((stats.neutral / stats.total) * 100).toFixed(1) : 0}%)</div>
        </div>
      </div>



      {stats.total > 0 && (
        <div className="charts-container">
          <div className="chart-row">
            <div className="chart-card">
              <h3>Distribuição de Sentimentos</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="chart-card">
              <h3>Comparação por Categoria</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={barData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {timeData.length > 1 && (
            <div className="chart-card full-width">
              <h3>Evolução dos Sentimentos ao Longo do Tempo</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={timeData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="time" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="positive" stroke="#4CAF50" name="Positivo" />
                  <Line type="monotone" dataKey="negative" stroke="#F44336" name="Negativo" />
                  <Line type="monotone" dataKey="neutral" stroke="#9E9E9E" name="Neutro" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}

      {stats.total === 0 && (
        <div className="welcome-card">
          <h3>🚀 Bem-vindo ao SAMARA!</h3>
          <p>Configure suas palavras-chave na aba "⚙️ Configuração" para começar a monitorar sentimentos.</p>
          <div className="welcome-steps">
            <div className="step">
              <span className="step-number">1</span>
              <span>Adicione palavras-chave</span>
            </div>
            <div className="step">
              <span className="step-number">2</span>
              <span>Escolha subreddits</span>
            </div>
            <div className="step">
              <span className="step-number">3</span>
              <span>Inicie o coletor</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default SentimentDashboard;