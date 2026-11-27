import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  TextField,
  Button,
  CircularProgress,
  Paper,
  Typography,
  Alert,
  Chip,
  IconButton,
  Divider,
  Fade,
  Collapse,
  useTheme
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Send as SendIcon,
  Clear as ClearIcon,
  Info as InfoIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Lightbulb as LightbulbIcon,
  QuestionAnswer as QuestionAnswerIcon
} from '@mui/icons-material';
import axios from 'axios';
import { useOntology } from '../contexts/OntologyContext';
import DisagreementButton from './DisagreementButton';
import StatusIndicator from './StatusIndicator';

const CognitiveChat = () => {
  const theme = useTheme();
  const { 
    analyzeText, 
    currentAnalysis, 
    loading, 
    error, 
    systemStatus,
    clearHistory 
  } = useOntology();
  
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [expandedAnalysis, setExpandedAnalysis] = useState(null);
  const messagesEndRef = useRef(null);

  // Приветственное сообщение
  useEffect(() => {
    const welcomeMessage = {
      id: 'welcome',
      text: `🔍 Добро пожаловать в «Прагматичного зануду»\n\nЭто инструмент для осознания онтологических уязвимостей в дискуссиях об ИИ.\n\nВведите текст, и система поможет увидеть:\n• Антропоморфные путаницы\n• Категориальные ошибки\n• Путаницы намеренности\n• Эмерджентные заблуждения`,
      sender: 'system',
      timestamp: new Date().toISOString()
    };
    setMessages([welcomeMessage]);
  }, []);

  // Прокрутка вниз при новых сообщениях
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, currentAnalysis]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!input.trim()) return;
    
    // Добавляем сообщение пользователя
    const userMessage = {
      id: Date.now(),
      text: input,
      sender: 'user',
      timestamp: new Date().toISOString()
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    
    // Анализируем текст
    try {
      const result = await analyzeText(input);
      
      if (result.error) {
        const errorMessage = {
          id: Date.now() + 1,
          text: result.error,
          sender: 'error',
          timestamp: new Date().toISOString()
        };
        setMessages(prev => [...prev, errorMessage]);
        return;
      }
      
      // Форматируем анализ для отображения
      const analysisMessage = {
        id: Date.now() + 1,
        text: formatAnalysisSummary(result),
        sender: 'system',
        timestamp: new Date().toISOString(),
        data: result,
        isAnalysis: true
      };
      
      setMessages(prev => [...prev, analysisMessage]);
      setExpandedAnalysis(result);
      
    } catch (err) {
      console.error('Ошибка анализа:', err);
      const errorMessage = {
        id: Date.now() + 1,
        text: 'Произошла ошибка при анализе. Попробуйте ещё раз.',
        sender: 'error',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    }
  };

  const formatAnalysisSummary = (analysis) => {
    if (!analysis) return '';
    
    let summary = '🧠 **Онтологический анализ завершён**\n\n';
    
    // Статистика
    const confusionsCount = analysis.confusions?.length || 0;
    const confidence = (analysis.ontology_analysis?.confidence || 0) * 100;
    
    summary += `**Обнаружено уязвимостей:** ${confusionsCount}\n`;
    summary += `**Уверенность анализа:** ${confidence.toFixed(0)}%\n\n`;
    
    // Сократические вопросы
    if (analysis.socraticPrompts?.length > 0) {
      summary += '💡 **Вопросы для рефлексии:**\n';
      analysis.socraticPrompts.slice(0, 3).forEach((prompt, idx) => {
        summary += `${idx + 1}. ${prompt}\n`;
      });
      summary += '\n';
    }
    
    // Дисклеймер
    summary += `📜 ${analysis.disclaimer}\n\n`;
    
    summary += '❓ **Ваше право на несогласие:**\n';
    summary += analysis.disagreement_invitation || 'Это одна интерпретация. Как бы вы оспорили этот анализ?';
    
    return summary;
  };

  const handleClearChat = () => {
    setMessages([]);
    setExpandedAnalysis(null);
    clearHistory();
  };

  const renderMessage = (message) => {
    const timestamp = new Date(message.timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });

    return (
      <Box
        key={message.id}
        sx={{
          mb: 2,
          display: 'flex',
          justifyContent: message.sender === 'user' ? 'flex-end' : 'flex-start',
          animation: 'fadeIn 0.3s ease-in'
        }}
      >
        <Paper
          elevation={3}
          sx={{
            maxWidth: '80%',
            p: 2,
            bgcolor: message.sender === 'user' 
              ? theme.palette.primary.main 
              : message.sender === 'error'
              ? theme.palette.error.light
              : theme.palette.grey[100],
            color: message.sender === 'user' 
              ? 'white' 
              : message.sender === 'error'
              ? theme.palette.error.dark
              : 'inherit',
            borderRadius: message.sender === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px'
          }}
        >
          {message.isAnalysis && message.data && (
            <Box sx={{ mb: 2 }}>
              <AnalysisPreview analysis={message.data} />
            </Box>
          )}
          
          <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>
            {message.text}
          </Typography>
          
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1, opacity: 0.7 }}>
            <Typography variant="caption">
              {timestamp}
            </Typography>
            {message.isAnalysis && (
              <DisagreementButton analysis={message.data} />
            )}
          </Box>
        </Paper>
      </Box>
    );
  };

  const AnalysisPreview = ({ analysis }) => {
    const confusionsCount = analysis.confusions?.length || 0;
    const confidence = (analysis.ontology_analysis?.confidence || 0) * 100;
    
    return (
      <Box sx={{ mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
          <PsychologyIcon sx={{ fontSize: 20 }} />
          <Typography variant="subtitle2" fontWeight="bold">
            Онтологический анализ
          </Typography>
        </Box>
        
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 1 }}>
          <Chip
            icon={<WarningIcon />}
            label={`${confusionsCount} уязвимостей`}
            size="small"
            color={confusionsCount > 0 ? 'warning' : 'success'}
          />
          <Chip
            icon={<InfoIcon />}
            label={`${confidence.toFixed(0)}% уверенности`}
            size="small"
            color="info"
          />
          {analysis.powerRelations && (
            <Chip
              icon={<QuestionAnswerIcon />}
              label="Анализ власти"
              size="small"
              color="secondary"
            />
          )}
        </Box>
        
        {analysis.confusions?.slice(0, 2).map((confusion, idx) => (
          <Box key={idx} sx={{ mb: 1, p: 1, bgcolor: 'background.paper', borderRadius: 1 }}>
            <Typography variant="caption" fontWeight="bold" color="primary">
              {confusion.type.toUpperCase()}
            </Typography>
            <Typography variant="caption" display="block" sx={{ mt: 0.5 }}>
              «{confusion.matched_text}»
            </Typography>
          </Box>
        ))}
        
        {confusionsCount > 2 && (
          <Typography variant="caption" color="text.secondary">
            +{confusionsCount - 2} дополнительных уязвимостей...
          </Typography>
        )}
      </Box>
    );
  };

  return (
    <Box sx={{ maxWidth: 900, margin: '0 auto', p: 2, height: '100%' }}>
      <Paper 
        elevation={3} 
        sx={{ 
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          bgcolor: 'background.paper'
        }}
      >
        {/* Хедер */}
        <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
              <PsychologyIcon sx={{ fontSize: 28 }} />
              <Typography variant="h6" fontWeight="bold">
                Онтологический чат
              </Typography>
              <Chip
                label="Бета"
                size="small"
                sx={{
                  bgcolor: 'primary.light',
                  color: 'primary.contrastText',
                  fontWeight: 'bold'
                }}
              />
            </Box>
            
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <StatusIndicator status={systemStatus.api} label="API" size="small" />
              <StatusIndicator status={systemStatus.analyzer} label="Анализатор" size="small" />
              <IconButton onClick={handleClearChat} size="small">
                <ClearIcon />
              </IconButton>
            </Box>
          </Box>
          
          <Box sx={{ mt: 1, p: 1.5, bgcolor: 'info.light', borderRadius: 1 }}>
            <Typography variant="caption" color="text.secondary">
              💡 Подсказка: Введите текст дискуссии об ИИ, и система поможет увидеть онтологические уязвимости
            </Typography>
          </Box>
        </Box>

        {/* Сообщения */}
        <Box 
          sx={{ 
            flex: 1, 
            overflowY: 'auto', 
            p: 2,
            display: 'flex',
            flexDirection: 'column'
          }}
          id="messages-container"
        >
          {messages.map(renderMessage)}
          
          {loading && (
            <Box sx={{ display: 'flex', justifyContent: 'center', my: 2 }}>
              <CircularProgress size={24} />
              <Typography variant="caption" sx={{ ml: 1 }}>
                Анализирую уязвимости...
              </Typography>
            </Box>
          )}
          
          <div ref={messagesEndRef} />
        </Box>

        {/* Форма ввода */}
        <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
          <form onSubmit={handleSubmit}>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <TextField
                fullWidth
                multiline
                maxRows={4}
                placeholder="Введите текст для анализа..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={loading}
                variant="outlined"
                sx={{
                  '& .MuiOutlinedInput-root': {
                    borderRadius: 2
                  }
                }}
              />
              
              <Button
                type="submit"
                variant="contained"
                disabled={loading || !input.trim()}
                sx={{ 
                  minWidth: 56,
                  borderRadius: 2,
                  bgcolor: 'primary.main',
                  '&:hover': { bgcolor: 'primary.dark' }
                }}
              >
                {loading ? (
                  <CircularProgress size={24} sx={{ color: 'white' }} />
                ) : (
                  <SendIcon />
                )}
              </Button>
            </Box>
            
            <Box sx={{ mt: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="caption" color="text.secondary">
                📜 {expandedAnalysis?.disclaimer || 'Этот анализ — одна интерпретация. Непостижимость между уровнями — условие свободы.'}
              </Typography>
              
              {expandedAnalysis && (
                <DisagreementButton analysis={expandedAnalysis} size="small" />
              )}
            </Box>
          </form>
        </Box>
      </Paper>
    </Box>
  );
};

export default CognitiveChat;