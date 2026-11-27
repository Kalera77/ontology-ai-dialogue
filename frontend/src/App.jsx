// ✅ App.jsx — адаптированный под философский анализ
import React, { useState, useEffect } from 'react';
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  Container,
  Box,
  Typography,
  Paper,
  Chip,
  IconButton,
  Alert
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Analytics as AnalyticsIcon,
  Lightbulb as LightbulbIcon,
  Info as InfoIcon,
  GitHub as GitHubIcon
} from '@mui/icons-material';

import OntologyChat from './components/OntologyChat';
import AnalysisDashboard from './components/AnalysisDashboard';
import Navigation from './components/Navigation';
import StatusIndicator from './components/StatusIndicator';
import { OntologyProvider } from './contexts/OntologyContext';

// Создание темы
const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
      light: '#42a5f5',
      dark: '#1565c0',
    },
    secondary: {
      main: '#9c27b0',
      light: '#ba68c8',
      dark: '#7b1fa2',
    },
    background: {
      default: '#f5f5f5',
      paper: '#ffffff',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 600,
    },
    h5: {
      fontWeight: 500,
    },
  },
  shape: {
    borderRadius: 8,
  },
});

function App() {
  const [activeView, setActiveView] = useState('chat');
  const [systemStatus, setSystemStatus] = useState({
    api: 'unknown',
    analyzer: 'unknown',
    dialogueEngine: 'unknown'
  });

  // Проверка здоровья системы
  useEffect(() => {
    const checkSystemStatus = async () => {
      try {
        const response = await fetch('http://localhost:8000/health');
        const data = await response.json();
        
        const components = data.components || {};
        const isActive = (value) => value === 'ready' || value === 'active';
        setSystemStatus({
          api: 'healthy',
          analyzer: isActive(components.ontology_analyzer ?? components.analyzer) ? 'healthy' : 'unhealthy',
          dialogueEngine: isActive(components.dialogue_engine) ? 'healthy' : 'unhealthy'
        });
      } catch (error) {
        setSystemStatus({
          api: 'unhealthy',
          analyzer: 'unknown',
          dialogueEngine: 'unknown'
        });
      }
    };

    checkSystemStatus();
    const interval = setInterval(checkSystemStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  // Вычисляем общий статус системы
  const allHealthy = Object.values(systemStatus).every(status => status === 'healthy');
  const systemStatusText = allHealthy
    ? 'Система работает нормально'
    : 'Есть проблемы с компонентами';

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <OntologyProvider>
        <Box sx={{ minHeight: '100vh', bgcolor: 'background.default', display: 'flex', flexDirection: 'column' }}>
          {/* Хедер */}
          <Box sx={{ bgcolor: 'primary.main', color: 'white', py: 2, px: 3, boxShadow: 2 }}>
            <Container maxWidth="lg">
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <PsychologyIcon sx={{ fontSize: 32 }} />
                  <Typography variant="h4" component="h1">
                    Прагматичный зануда
                  </Typography>
                  <Chip
                    label="Бета"
                    size="small"
                    sx={{
                      bgcolor: 'white',
                      color: 'primary.main',
                      fontWeight: 'bold'
                    }}
                  />
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <StatusIndicator status={systemStatus.api} label="API" />
                  <StatusIndicator status={systemStatus.analyzer} label="Анализатор" />
                  <StatusIndicator status={systemStatus.dialogueEngine} label="Диалог" />
                  <Typography variant="body2" sx={{ opacity: 0.9 }}>
                    {systemStatusText}
                  </Typography>
                </Box>
              </Box>
            </Container>
          </Box>

          {/* Навигация */}
          <Navigation
            activeView={activeView}
            onViewChange={setActiveView}
          />

          {/* Основное содержимое */}
          <Container maxWidth="lg" sx={{ flex: 1, py: 4 }}>
            {activeView === 'chat' && <OntologyChat />}
            {activeView === 'dashboard' && <AnalysisDashboard />}
            {activeView === 'insights' && (
              <Box sx={{ textAlign: 'center', py: 8 }}>
                <LightbulbIcon sx={{ fontSize: 80, color: 'primary.light', mb: 2 }} />
                <Typography variant="h5" gutterBottom>
                  Инсайты и аналитика
                </Typography>
                <Typography variant="body1" color="text.secondary">
                  Этот раздел в разработке. Здесь будут отображаться долгосрочные тренды и инсайты.
                </Typography>
              </Box>
            )}
          </Container>

          {/* Футер */}
          <Box sx={{ bgcolor: 'grey.100', py: 3, px: 3, borderTop: '1px solid', borderColor: 'grey.300' }}>
            <Container maxWidth="lg">
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Прагматичный зануда • Версия 1.0 • {new Date().getFullYear()}
                </Typography>
                <Box sx={{ display: 'flex', gap: 3 }}>
                  <Typography variant="body2" color="text.secondary">
                    Уровни: <Chip size="small" label="Материя" /> <Chip size="small" label="Жизнь" />
                    <Chip size="small" label="Разум" /> <Chip size="small" label="Культура" />
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Принципы: <Chip size="small" label="Скромность" /> <Chip size="small" label="Автономия" />
                    <Chip size="small" label="Архитектор" /> <Chip size="small" label="Ставка" />
                  </Typography>
                  <IconButton
                    href="https://github.com/yourusername/pragmatic-pedant"
                    target="_blank"
                    rel="noopener noreferrer"
                    size="small"
                  >
                    <GitHubIcon />
                  </IconButton>
                </Box>
              </Box>
            </Container>
          </Box>
        </Box>
      </OntologyProvider>
    </ThemeProvider>
  );
}

export default App;