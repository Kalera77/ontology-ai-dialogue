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
  useTheme,
  Collapse,
  Fade
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Send as SendIcon,
  Clear as ClearIcon,
  Lightbulb as LightbulbIcon,
  Book as BookIcon,
  QuestionAnswer as QuestionAnswerIcon,
  AutoAwesome as AutoAwesomeIcon,
  Diversity3 as Diversity3Icon
} from '@mui/icons-material';
import axios from 'axios';
import { useOntology } from '../contexts/OntologyContext';
import DisagreementButton from './DisagreementButton';

const PhilosophicalChat = () => {
  const theme = useTheme();
  const { analyzeText, loading, error } = useOntology();
  
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [expandedReflection, setExpandedReflection] = useState(null);
  const messagesEndRef = useRef(null);

  // Приветственное сообщение с философским контекстом
  useEffect(() => {
    const welcomeMessage = {
      id: 'welcome',
      text: `📚 Добро пожаловать в философский диалог «Прагматичного зануды»\n\nЭто пространство для размышления о непостижимом в дискуссиях об ИИ.\n\nЗдесь мы исследуем:\n• Онтологические щели между уровнями сложности (Материя → Жизнь → Разум → Культура)\n• Тщеславие как онтологическую уязвимость (гл.9)\n• Профессиональную деформацию инженера (гл.13)\n• Цифровой феодализм через путаницы (гл.17)\n\nЗадайте вопрос или поделитесь мыслью — начнём диалог.`,
      sender: 'philosopher',
      timestamp: new Date().toISOString()
    };
    setMessages([welcomeMessage]);
  }, []);

  // Прокрутка вниз
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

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
    
    // Анализируем текст через онтологический анализатор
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
      
      // Форматируем философский ответ
      const philosophicalResponse = generatePhilosophicalResponse(result, input);
      
      const philosopherMessage = {
        id: Date.now() + 1,
        text: philosophicalResponse.text,
        sender: 'philosopher',
        timestamp: new Date().toISOString(),
        data: result,
        reflectionPoints: philosophicalResponse.reflectionPoints,
        philosophicalQuestions: philosophicalResponse.questions
      };
      
      setMessages(prev => [...prev, philosopherMessage]);
      setExpandedReflection(philosophicalResponse);
      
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

  const generatePhilosophicalResponse = (analysis, originalText) => {
    const confusions = analysis.confusions || [];
    const hasAnthropomorphism = confusions.some(c => c.type === 'anthropomorphism');
    const hasCategoryError = confusions.some(c => c.type === 'category_error');
    const hasIntentionality = confusions.some(c => c.type === 'intentionality');
    const hasEmergence = confusions.some(c => c.type === 'emergence');
    
    let text = '💭 **Философская рефлексия**\n\n';
    
    // Введение
    text += `Вы написали: *«${originalText}»*\n\n`;
    
    // Анализ по типам путаниц
    if (hasAnthropomorphism) {
      text += `🎭 **О тщеславии и поиске одобрения у машины** (гл.9)\n\n`;
      text += `Когда вы говорите, что ИИ «понимает» или «чувствует», вы проецируете квалиа (феноменальный опыт) на систему без них. Это не просто метафора — это онтологическая уязвимость.\n\n`;
      text += `Вопрос для рефлексии: *Почему вам важно одобрение машины? Что происходит с вашей позицией архитектора, когда вы начинаете искать признания у алгоритма?*\n\n`;
    }
    
    if (hasCategoryError) {
      text += `🧱 **О запрещённых прыжках между уровнями** (гл.2, 13)\n\n`;
      text += `Вера в «встраиваемость ценностей» — это профессиональная деформация инженера. Ценности (Культура) не могут быть напрямую переведены в биты (Материя) без моста через Разум (интерпретацию человека).\n\n`;
      text += `Вопрос для рефлексии: *Кто интерпретировал ценность и почему именно так? Какие голоса отсутствовали при выборе интерпретации?*\n\n`;
    }
    
    if (hasIntentionality) {
      text += `🎯 **О путанице оптимизации и намерения** (гл.2)\n\n`;
      text += `Алгоритм оптимизирует функцию потерь, но не имеет феноменального опыта «зачем». Намерение требует квалиа «зачем», а не просто параметров вычисления.\n\n`;
      text += `Вопрос для рефлексии: *Что происходит с вашей свободой, если «намерение» выводится из вычислений?*\n\n`;
    }
    
    if (hasEmergence) {
      text += `✨ **О вере в «магический порог сознания»** (гл.17)\n\n`;
      text += `Вера в то, что при достаточной сложности «внезапно появится сознание» — это форма бегства от диалога с непостижимым Другим. Это идеологический нарратив для легитимации контроля.\n\n`;
      text += `Вопрос для рефлексии: *Кому выгодна вера в «скачок»? Кто получает контроль над тем, что считается «сознанием»?*\n\n`;
    }
    
    // Заключение с принципами Нового гуманизма
    text += `🏛️ **4 принципа Нового гуманизма в этом анализе:**\n\n`;
    text += `1. **Онтологическая скромность**: Уверенность анализа — ${(analysis.ontology_analysis?.confidence || 0) * 100}% (< 95%). Непостижимость между уровнями — условие свободы, а не недостаток знания.\n\n`;
    text += `2. **Стратегическая автономия**: Вы имеете право оспорить этот анализ. Это одна интерпретация, а не истина.\n\n`;
    text += `3. **Позиция архитектора**: Вместо утверждений — вопросы. Я не даю ответов, а создаю пространство для вашего диалога с непостижимым.\n\n`;
    text += `4. **Экзистенциальная ставка**: Система признаёт свои ошибки и учится на фидбеке. Этот анализ может быть неверен — и это нормально.\n\n`;
    
    // Приглашение к диалогу
    text += `🤝 **Приглашение к диалогу:**\n\n`;
    text += `Это не конец разговора — это начало. Как вы относитесь к этим вопросам? Что в этом анализе кажется вам спорным или упущенным? Давайте продолжим диалог.\n`;
    
    // Точки рефлексии
    const reflectionPoints = [];
    if (hasAnthropomorphism) reflectionPoints.push('Тщеславие как уязвимость');
    if (hasCategoryError) reflectionPoints.push('Профессиональная деформация');
    if (hasIntentionality) reflectionPoints.push('Редукционизм свободы');
    if (hasEmergence) reflectionPoints.push('Идеологическая путаница');
    
    // Философские вопросы
    const questions = [
      'Как ваша профессиональная роль влияет на восприятие ИИ?',
      'Что вы теряете, веря в "понимающий ИИ"?',
      'Кому выгодна ваша вера в эту формулировку?',
      'Как бы вы оспорили этот анализ?'
    ];
    
    return {
      text,
      reflectionPoints,
      questions
    };
  };

  const handleClearChat = () => {
    setMessages([]);
    setExpandedReflection(null);
  };

  const renderMessage = (message) => {
    const timestamp = new Date(message.timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });

    const isPhilosopher = message.sender === 'philosopher';
    const isUser = message.sender === 'user';
    const isError = message.sender === 'error';

    return (
      <Box
        key={message.id}
        sx={{
          mb: 2,
          display: 'flex',
          justifyContent: isUser ? 'flex-end' : 'flex-start',
          animation: 'fadeIn 0.3s ease-in'
        }}
      >
        <Paper
          elevation={3}
          sx={{
            maxWidth: '85%',
            p: 2,
            bgcolor: isUser 
              ? theme.palette.primary.main
              : isError
              ? theme.palette.error.light
              : isPhilosopher
              ? theme.palette.grey[50]
              : theme.palette.grey[100],
            color: isUser 
              ? 'white' 
              : isError
              ? theme.palette.error.dark
              : 'inherit',
            borderRadius: isUser ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
            borderLeft: isPhilosopher ? `4px solid ${theme.palette.primary.main}` : 'none'
          }}
        >
          {isPhilosopher && (
            <Box sx={{ mb: 1.5 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                <PsychologyIcon sx={{ fontSize: 18, color: 'primary.main' }} />
                <Typography variant="subtitle2" fontWeight="bold" color="primary">
                  Философская рефлексия
                </Typography>
              </Box>
              
              {message.reflectionPoints && message.reflectionPoints.length > 0 && (
                <Box sx={{ mb: 1.5 }}>
                  <Typography variant="caption" fontWeight="bold" display="block" sx={{ mb: 0.5 }}>
                    🔑 Ключевые точки рефлексии:
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                    {message.reflectionPoints.map((point, idx) => (
                      <Chip
                        key={idx}
                        label={point}
                        size="small"
                        icon={<LightbulbIcon />}
                        sx={{
                          bgcolor: 'primary.light',
                          color: 'primary.dark',
                          fontSize: '0.75rem'
                        }}
                      />
                    ))}
                  </Box>
                </Box>
              )}
            </Box>
          )}
          
          <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap', lineHeight: 1.7 }}>
            {message.text}
          </Typography>
          
          {isPhilosopher && message.philosophicalQuestions && (
            <Box sx={{ mt: 2, p: 1.5, bgcolor: 'background.paper', borderRadius: 1 }}>
              <Typography variant="caption" fontWeight="bold" display="block" sx={{ mb: 1 }}>
                💭 Философские вопросы для продолжения диалога:
              </Typography>
              {message.philosophicalQuestions.slice(0, 3).map((question, idx) => (
                <Typography key={idx} variant="caption" display="block" sx={{ mb: 0.5 }}>
                  {idx + 1}. {question}
                </Typography>
              ))}
            </Box>
          )}
          
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1, opacity: 0.7 }}>
            <Typography variant="caption">
              {timestamp}
            </Typography>
            {isPhilosopher && (
              <DisagreementButton analysis={message.data} size="small" />
            )}
          </Box>
        </Paper>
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
          bgcolor: 'background.paper',
          border: `2px solid ${theme.palette.primary.main}`
        }}
      >
        {/* Хедер */}
        <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider', bgcolor: 'primary.light' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
              <BookIcon sx={{ fontSize: 28, color: 'primary.main' }} />
              <Typography variant="h6" fontWeight="bold" color="primary.dark">
                Философский диалог
              </Typography>
              <Chip
                label="Караван-сарай"
                size="small"
                sx={{
                  bgcolor: 'primary.main',
                  color: 'white',
                  fontWeight: 'bold'
                }}
              />
            </Box>
            
            <IconButton onClick={handleClearChat} size="small">
              <ClearIcon />
            </IconButton>
          </Box>
          
          <Box sx={{ mt: 1, p: 1.5, bgcolor: 'white', borderRadius: 1, borderLeft: `3px solid ${theme.palette.primary.main}` }}>
            <Typography variant="caption" color="text.secondary">
              🏛️ Это пространство для диалога с непостижимым Другим. Здесь нет готовых ответов — только вопросы для рефлексии.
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
            flexDirection: 'column',
            bgcolor: 'grey.50'
          }}
          id="messages-container"
        >
          {messages.map(renderMessage)}
          
          {loading && (
            <Box sx={{ display: 'flex', justifyContent: 'center', my: 2 }}>
              <CircularProgress size={24} />
              <Typography variant="caption" sx={{ ml: 1 }}>
                Размышляю над вашими словами...
              </Typography>
            </Box>
          )}
          
          <div ref={messagesEndRef} />
        </Box>

        {/* Форма ввода */}
        <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider', bgcolor: 'white' }}>
          <form onSubmit={handleSubmit}>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <TextField
                fullWidth
                multiline
                maxRows={4}
                placeholder="Поделитесь мыслью или задайте вопрос..."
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
                📜 Непостижимость между уровнями — условие свободы, а не недостаток познания
              </Typography>
              
              {expandedReflection && (
                <DisagreementButton analysis={expandedReflection} size="small" />
              )}
            </Box>
          </form>
        </Box>
      </Paper>
    </Box>
  );
};

export default PhilosophicalChat;