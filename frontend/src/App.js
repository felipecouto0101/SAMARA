import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import './App.css';
import SentimentDashboard from './components/SentimentDashboard';
import ConfigPanel from './components/ConfigPanel';
import PostViewer from './components/PostViewer';

function AppContent() {
  const [wsConnected, setWsConnected] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws');
    
    ws.onopen = () => setWsConnected(true);
    ws.onclose = () => setWsConnected(false);
    ws.onerror = () => setWsConnected(false);

    return () => ws.close();
  }, []);

  return (
    <div className="App">
      <header className="App-header">
        <div>
          <h1>🚀 SAMARA</h1>
          <p>Sistema de Análise de Sentimento</p>
        </div>
        
        <nav className="nav-tabs">
          <Link 
            to="/" 
            className={location.pathname === '/' ? 'active' : ''}
          >
            📊 Dashboard
          </Link>
          <Link 
            to="/posts" 
            className={location.pathname === '/posts' ? 'active' : ''}
          >
            📄 Posts
          </Link>
          <Link 
            to="/config" 
            className={location.pathname === '/config' ? 'active' : ''}
          >
            ⚙️ Configuração
          </Link>
        </nav>

        <div className="status-indicator">
          <div className={`status-dot ${wsConnected ? 'connected' : 'disconnected'}`}></div>
          <span>{wsConnected ? 'Conectado' : 'Desconectado'}</span>
        </div>
      </header>

      <main>
        <Routes>
          <Route path="/" element={<SentimentDashboard />} />
          <Route path="/posts" element={<PostViewer />} />
          <Route path="/config" element={<ConfigPanel />} />
        </Routes>
      </main>
    </div>
  );
}

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;