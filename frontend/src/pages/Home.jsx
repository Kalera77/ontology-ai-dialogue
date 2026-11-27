import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  CardActionArea,
  CardHeader,
  Button,
  Chip,
  Alert,
  Divider,
  Fade,
  useTheme,
  useMediaQuery,
  IconButton,
  Tooltip
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Analytics as AnalyticsIcon,
  Lightbulb as LightbulbIcon,
  Book as BookIcon,
  QuestionAnswer as QuestionAnswerIcon,
  Assessment as AssessmentIcon,
  TrendingUp as TrendingUpIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Info as InfoIcon,
  GitHub as GitHubIcon,
  OpenInNew as OpenInNewIcon,
  Diversity3 as Diversity3Icon,
  AutoAwesome as AutoAwesomeIcon
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useCognitive } from '../contexts/CognitiveContext';

const Home = () => {
  const theme = useTheme();
  const navigate = useNavigate();
  const { systemStatus, analysisHistory, checkSystemHealth } = useCognitive();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  
  const [stats, setStats] = useState({
    totalAnalyses: 0,
    anthropomorphism: 0,
    categoryError: 0,
    intentionality: 0,
    emergence: 0
  });

  // Загрузка статистики при монтировании
  useEffect(() => {
    const loadStats = () => {
      const total = analysisHistory.length;
      
      const anthropomorphism = analysisHistory.filter(a => 
        a.confusions?.some(c => c.type === 'anthropomorphism')
      ).length;
      
      const categoryError = analysisHistory.filter(a => 
        a.confusions?.some(c => c.type === 'category_error')
      ).length;
      
      const intentionality = analysisHistory.filter(a => 
        a.confusions?.some(c => c.type === 'intentionality')
      ).length;
      
      const emergence = analysisHistory.filter(a => 
        a.confusions?.some(c => c.type === 'emergence')
      ).length;
      
      setStats({
        totalAnalyses: total,
        anthropomorphism,
        categoryError,
        intentionality,
        emergence
      });
    };
    
    loadStats();
  }, [analysisHistory]);

  // Проверка здоровья системы при монтировании
  useEffect(() => {
    checkSystemHealth();
  }, [checkSystemHealth]);

  // Карточки разделов
  const sections = [
    {
      id: 'chat',
      title: 'Онтологический чат',
      description: 'Анализируйте текст в режиме диалога. Система поможет увидеть онтологические уязвимости в реальном времени.',
      icon: <PsychologyIcon sx={{ fontSize: 48 }} />,
      color: theme.palette.primary.main,
      action: () => navigate('/chat'),
      features: [
        'Мгновенный анализ текста',
        'Сократические вопросы',
        'Анализ властных отношений'
      ]
    },
    {
      id: 'dashboard',
      title: 'Панель анализа',
      description: 'Визуализация всех проведённых анализов. Отслеживайте тренды и паттерны онтологических путаниц.',
      icon: <AssessmentIcon sx={{ fontSize: 48 }} />,
      color: theme.palette.secondary.main,
      action: () => navigate('/dashboard'),
      features: [
        'История всех анализов',
        'Статистика по типам путаниц',
        'Экспорт результатов'
      ]
    },
    {
      id: 'philosophy',
      title: 'Философский диалог',
      description: 'Пространство для глубокой рефлексии о непостижимом. Диалог с системой как с философским собеседником.',
      icon: <BookIcon sx={{ fontSize: 48 }} />,
      color: theme.palette.warning.main,
      action: () => navigate('/philosophy'),
      features: [
        'Рефлексия о путаницах',
        'Вопросы о выгодополучателях',
        'Диалог с непостижимым Другим'
      ]
    }
  ];

  // Принципы Нового гуманизма
  const principles = [
    {
      id: 'humility',
      title: 'Онтологическая скромность',
      description: 'Уверенность всегда < 0.95. Непостижимость между уровнями — условие свободы, а не недостаток познания.',
      icon: <InfoIcon />,
      color: theme.palette.info.main
    },
    {
      id: 'autonomy',
      title: 'Стратегическая автономия',
      description: 'Право на несогласие встроено в архитектуру. Вы всегда можете оспорить любой анализ.',
      icon: <Diversity3Icon />,
      color: theme.palette.warning.main
    },
    {
      id: 'architect',
      title: 'Позиция архитектора',
      description: 'Вопросы вместо утверждений. Система создаёт пространство для диалога, а не даёт готовые ответы.',
      icon: <QuestionAnswerIcon />,
      color: theme.palette.primary.main
    },
    {
      id: 'stake',
      title: 'Экзистенциальная ставка',
      description: 'Система признаёт ошибки и учится на фидбеке. Это не божественное откровение, а инструмент для диалога.',
      icon: <AutoAwesomeIcon />,
      color: theme.palette.success.main
    }
  ];

  // Уровни сложности
  const levels = [
    {
      id: 'matter',
      title: 'Материя',
      description: 'Алгоритмы, данные, функции потерь, статистика',
      icon: '🧮',
      color: theme.palette.custom.levels.matter.main
    },
    {
      id: 'life',
      title: 'Жизнь',
      description: 'Процессы, системы, эмерджентность, адаптация',
      icon: '🌱',
      color: theme.palette.custom.levels.life.main
    },
    {
      id: 'mind',
      title: 'Разум',
      description: 'Сознание, квалиа, намерение, понимание, эмпатия',
      icon: '🧠',
      color: theme.palette.custom.levels.mind.main
    },
    {
      id: 'culture',
      title: 'Культура',
      description: 'Ценности, этика, права, ответственность',
      icon: '🏛️',
      color: theme.palette.custom.levels.culture.main
    }
  ];

  // Типы путаниц
  const confusions = [
    {
      id: 'anthropomorphism',
      title: 'Антропоморфизм',
      description: 'Приписывание квалиа системе без них. Тщеславие как точка доступа для контроля.',
      icon: <PsychologyIcon />,
      color: theme.palette.custom.confusions.anthropomorphism,
      chapter: 'Глава 9'
    },
    {
      id: 'category_error',
      title: 'Категориальные ошибки',
      description: 'Смешение уровней онтологии. Профессиональная деформация как форма бегства.',
      icon: <WarningIcon />,
      color: theme.palette.custom.confusions.category_error,
      chapter: 'Глава 13'
    },
    {
      id: 'intentionality',
      title: 'Путаница намеренности',
      description: 'Оптимизация ≠ намерение. Редукционизм свободы к вычислениям.',
      icon: <TrendingUpIcon />,
      color: theme.palette.custom.confusions.intentionality,
      chapter: 'Глава 2'
    },
    {
      id: 'emergence',
      title: 'Эмерджентная путаница',
      description: 'Вера в "магический порог сознания". Идеологический нарратив для легитимации контроля.',
      icon: <AutoAwesomeIcon />,
      color: theme.palette.custom.confusions.emergence,
      chapter: 'Глава 17'
    }
  ];

  // Быстрый старт
  const handleQuickStart = () => {
    navigate('/chat');
  };

  // Статус системы
  const allHealthy = Object.values(systemStatus).every(status => status === 'healthy');
  const systemStatusText = allHealthy
    ? 'Система работает нормально'
    : 'Есть проблемы с компонентами';

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: 'background.default', py: 4 }}>
      <Container maxWidth="lg">
        {/* Хедер */}
        <Fade in={true}>
          <Paper 
            elevation={3} 
            sx={{ 
              p: { xs: 2, md: 4 }, 
              mb: 4,
              bgcolor: 'primary.main',
              color: 'white',
              borderRadius: 3
            }}
          >
            <Grid container spacing={3} alignItems="center">
              <Grid item xs={12} md={8}>
                <Box sx={{ mb: 2 }}>
                  <Typography 
                    variant={isMobile ? "h4" : "h3"} 
                    fontWeight="bold"
                    gutterBottom
                  >
                    🔍 Прагматичный зануда
                  </Typography>
                  <Typography 
                    variant="h6" 
                    sx={{ opacity: 0.95 }}
                  >
                    Онтологический анализатор дискуссий об ИИ
                  </Typography>
                </Box>
                
                <Typography variant="body1" sx={{ opacity: 0.9, mb: 2 }}>
                  Инструмент для осознания онтологических уязвимостей в дискуссиях об искусственном интеллекте. 
                  Воплощение философии «Непостижимость как дар» в исполняемый код.
                </Typography>
                
                <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mt: 2 }}>
                  <Button
                    variant="contained"
                    size="large"
                    onClick={handleQuickStart}
                    sx={{ 
                      bgcolor: 'white',
                      color: 'primary.main',
                      fontWeight: 'bold',
                      '&:hover': { bgcolor: 'grey.100' }
                    }}
                    startIcon={<PsychologyIcon />}
                  >
                    Начать анализ
                  </Button>
                  
                  <Button
                    variant="outlined"
                    size="large"
                    href="https://github.com/yourusername/pragmatic-pedant"
                    target="_blank"
                    rel="noopener noreferrer"
                    sx={{ 
                      borderColor: 'white',
                      color: 'white',
                      fontWeight: 'bold',
                      '&:hover': { 
                        borderColor: 'white',
                        bgcolor: 'rgba(255,255,255,0.1)'
                      }
                    }}
                    endIcon={<OpenInNewIcon />}
                  >
                    GitHub
                  </Button>
                </Box>
              </Grid>
              
              <Grid item xs={12} md={4}>
                <Box sx={{ display: 'flex', justifyContent: 'center' }}>
                  <PsychologyIcon sx={{ fontSize: 120, opacity: 0.3 }} />
                </Box>
              </Grid>
            </Grid>
          </Paper>
        </Fade>

        {/* Статус системы */}
        <Alert 
          severity={allHealthy ? "success" : "warning"} 
          icon={allHealthy ? <CheckCircleIcon /> : <WarningIcon />}
          sx={{ mb: 4 }}
        >
          <Typography variant="body2" fontWeight="bold">
            {systemStatusText}
          </Typography>
          
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
            {Object.entries(systemStatus).map(([component, status]) => (
              <Chip
                key={component}
                label={component.replace('_', ' ')}
                size="small"
                icon={
                  status === 'healthy' ? <CheckCircleIcon /> :
                  status === 'unhealthy' ? <WarningIcon /> :
                  <InfoIcon />
                }
                sx={{
                  bgcolor: status === 'healthy' 
                    ? 'success.light' 
                    : status === 'unhealthy'
                    ? 'warning.light'
                    : 'info.light',
                  color: status === 'healthy'
                    ? 'success.dark'
                    : status === 'unhealthy'
                    ? 'warning.dark'
                    : 'info.dark'
                }}
              />
            ))}
          </Box>
        </Alert>

        {/* Статистика */}
        <Fade in={true} timeout={500}>
          <Paper elevation={2} sx={{ p: 3, mb: 4, bgcolor: 'background.paper' }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              📊 Статистика анализов
            </Typography>
            
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6} md={3}>
                <Card sx={{ bgcolor: 'info.light' }}>
                  <CardContent>
                    <Typography variant="caption" color="text.secondary" display="block">
                      Всего анализов
                    </Typography>
                    <Typography variant="h4" fontWeight="bold">
                      {stats.totalAnalyses}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} sm={6} md={3}>
                <Card sx={{ bgcolor: 'warning.light' }}>
                  <CardContent>
                    <Typography variant="caption" color="text.secondary" display="block">
                      Антропоморфизмов
                    </Typography>
                    <Typography variant="h4" fontWeight="bold">
                      {stats.anthropomorphism}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} sm={6} md={3}>
                <Card sx={{ bgcolor: 'error.light' }}>
                  <CardContent>
                    <Typography variant="caption" color="text.secondary" display="block">
                      Категориальных ошибок
                    </Typography>
                    <Typography variant="h4" fontWeight="bold">
                      {stats.categoryError}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} sm={6} md={3}>
                <Card sx={{ bgcolor: 'primary.light' }}>
                  <CardContent>
                    <Typography variant="caption" color="text.secondary" display="block">
                      Намеренность/Эмерджентность
                    </Typography>
                    <Typography variant="h4" fontWeight="bold">
                      {stats.intentionality + stats.emergence}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Paper>
        </Fade>

        {/* Разделы приложения */}
        <Fade in={true} timeout={800}>
          <Box sx={{ mb: 6 }}>
            <Typography variant="h5" fontWeight="bold" gutterBottom sx={{ mb: 3 }}>
              🗺️ Разделы приложения
            </Typography>
            
            <Grid container spacing={3}>
              {sections.map((section, index) => (
                <Grid item xs={12} md={4} key={section.id}>
                  <Fade in={true} timeout={800 + index * 200}>
                    <Card 
                      elevation={3} 
                      sx={{ 
                        height: '100%',
                        transition: 'transform 0.2s, box-shadow 0.2s',
                        '&:hover': {
                          transform: 'translateY(-4px)',
                          boxShadow: '0 8px 20px rgba(0,0,0,0.15)'
                        }
                      }}
                    >
                      <CardActionArea onClick={section.action}>
                        <Box sx={{ p: 3, bgcolor: section.color, color: 'white' }}>
                          <Box sx={{ display: 'flex', justifyContent: 'center', mb: 2 }}>
                            {React.cloneElement(section.icon, { sx: { fontSize: 64, opacity: 0.9 } })}
                          </Box>
                          <Typography variant="h6" fontWeight="bold" align="center">
                            {section.title}
                          </Typography>
                        </Box>
                        
                        <CardContent>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                            {section.description}
                          </Typography>
                          
                          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                            {section.features.map((feature, idx) => (
                              <Chip
                                key={idx}
                                label={feature}
                                size="small"
                                sx={{ 
                                  bgcolor: 'background.default',
                                  fontSize: '0.75rem'
                                }}
                              />
                            ))}
                          </Box>
                        </CardContent>
                      </CardActionArea>
                    </Card>
                  </Fade>
                </Grid>
              ))}
            </Grid>
          </Box>
        </Fade>

        {/* Уровни сложности */}
        <Fade in={true} timeout={1000}>
          <Paper elevation={2} sx={{ p: 3, mb: 6, bgcolor: 'background.paper' }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom sx={{ mb: 3 }}>
              🧱 4 уровня сложности (Дэвид Бусс)
            </Typography>
            
            <Grid container spacing={2}>
              {levels.map((level, index) => (
                <Grid item xs={12} md={3} key={level.id}>
                  <Fade in={true} timeout={1000 + index * 200}>
                    <Card sx={{ height: '100%', borderLeft: `4px solid ${level.color}` }}>
                      <CardContent>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 1.5 }}>
                          <Typography variant="h3">{level.icon}</Typography>
                          <Box>
                            <Typography variant="h6" fontWeight="bold">
                              {level.title}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              {level.description}
                            </Typography>
                          </Box>
                        </Box>
                        
                        <Box sx={{ mt: 1 }}>
                          <Chip
                            label={`Уровень ${index + 1}`}
                            size="small"
                            sx={{ 
                              bgcolor: level.color,
                              color: 'white',
                              fontWeight: 'bold'
                            }}
                          />
                        </Box>
                      </CardContent>
                    </Card>
                  </Fade>
                </Grid>
              ))}
            </Grid>
            
            <Alert severity="info" icon={<InfoIcon />} sx={{ mt: 3 }}>
              <Typography variant="body2">
                <strong>Онтологические щели между уровнями</strong> — не недостаток знания, 
                а условие свободы (Глава 2). Сложность не порождает сознание — между ними 
                принципиальная непостижимость.
              </Typography>
            </Alert>
          </Paper>
        </Fade>

        {/* Типы путаниц */}
        <Fade in={true} timeout={1200}>
          <Paper elevation={2} sx={{ p: 3, mb: 6, bgcolor: 'background.paper' }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom sx={{ mb: 3 }}>
              ⚠️ Типы онтологических путаниц
            </Typography>
            
            <Grid container spacing={2}>
              {confusions.map((confusion, index) => (
                <Grid item xs={12} md={6} key={confusion.id}>
                  <Fade in={true} timeout={1200 + index * 200}>
                    <Card sx={{ height: '100%' }}>
                      <CardContent>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                          <Box sx={{ 
                            p: 1.5, 
                            borderRadius: '50%', 
                            bgcolor: `${confusion.color}15`,
                            color: confusion.color
                          }}>
                            {React.cloneElement(confusion.icon, { sx: { fontSize: 32 } })}
                          </Box>
                          
                          <Box>
                            <Typography variant="h6" fontWeight="bold">
                              {confusion.title}
                            </Typography>
                            <Chip
                              label={confusion.chapter}
                              size="small"
                              sx={{ mt: 0.5 }}
                            />
                          </Box>
                        </Box>
                        
                        <Typography variant="body2" color="text.secondary">
                          {confusion.description}
                        </Typography>
                      </CardContent>
                    </Card>
                  </Fade>
                </Grid>
              ))}
            </Grid>
          </Paper>
        </Fade>

        {/* Принципы Нового гуманизма */}
        <Fade in={true} timeout={1400}>
          <Paper elevation={2} sx={{ p: 3, mb: 6, bgcolor: 'background.paper' }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom sx={{ mb: 3 }}>
              🏛️ 4 принципа Нового гуманизма
            </Typography>
            
            <Grid container spacing={2}>
              {principles.map((principle, index) => (
                <Grid item xs={12} md={6} key={principle.id}>
                  <Fade in={true} timeout={1400 + index * 200}>
                    <Card sx={{ height: '100%', borderLeft: `4px solid ${principle.color}` }}>
                      <CardContent>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 1.5 }}>
                          <Box sx={{ 
                            p: 1, 
                            borderRadius: '50%', 
                            bgcolor: `${principle.color}15`,
                            color: principle.color
                          }}>
                            {React.cloneElement(principle.icon, { sx: { fontSize: 28 } })}
                          </Box>
                          <Typography variant="h6" fontWeight="bold">
                            {principle.title}
                          </Typography>
                        </Box>
                        
                        <Typography variant="body2" color="text.secondary">
                          {principle.description}
                        </Typography>
                      </CardContent>
                    </Card>
                  </Fade>
                </Grid>
              ))}
            </Grid>
            
            <Alert severity="warning" icon={<WarningIcon />} sx={{ mt: 3 }}>
              <Typography variant="body2">
                <strong>Важно:</strong> Эти принципы — не догма, а рабочие инструменты. 
                Вы имеете право оспорить любой из них. Система уважает ваше право на несогласие.
              </Typography>
            </Alert>
          </Paper>
        </Fade>

        {/* Этический дисклеймер */}
        <Fade in={true} timeout={1600}>
          <Paper elevation={2} sx={{ p: 3, mb: 4, bgcolor: 'info.light', borderLeft: `4px solid ${theme.palette.info.main}` }}>
            <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 2 }}>
              <InfoIcon sx={{ fontSize: 32, color: 'info.dark', mt: 0.5 }} />
              <Box>
                <Typography variant="h6" fontWeight="bold" gutterBottom>
                  📜 Этический дисклеймер
                </Typography>
                
                <Typography variant="body2" sx={{ mb: 2 }}>
                  <strong>«Прагматичный зануда»</strong> — инструмент для осознания онтологических уязвимостей, 
                  а не претензия на истину. Непостижимость между уровнями (Материя→Разум) — условие свободы, 
                  а не недостаток познания.
                </Typography>
                
                <Divider sx={{ my: 2 }} />
                
                <Typography variant="body2" fontWeight="bold" gutterBottom>
                  Система НЕ предназначена для:
                </Typography>
                
                <Box component="ul" sx={{ pl: 2, mt: 1 }}>
                  <Typography component="li" variant="body2">
                    Тренировки ИИ на собранных данных без явного согласия
                  </Typography>
                  <Typography component="li" variant="body2">
                    Манипуляции пользователями через анализ их текстов
                  </Typography>
                  <Typography component="li" variant="body2">
                    Утверждения онтологической истины
                  </Typography>
                  <Typography component="li" variant="body2">
                    Анализа бизнес-метрик (продажи, трафик, конверсия)
                  </Typography>
                </Box>
                
                <Divider sx={{ my: 2 }} />
                
                <Typography variant="body2">
                  <strong>Назначение системы:</strong> Создание пространства для диалога между философами, 
                  инженерами, журналистами и всеми, кто интересуется онтологией сознания и ИИ.
                </Typography>
              </Box>
            </Box>
          </Paper>
        </Fade>

        {/* Футер */}
        <Paper elevation={2} sx={{ p: 3, bgcolor: 'background.paper' }}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" fontWeight="bold" gutterBottom>
                📚 Философские основы
              </Typography>
              
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                <Typography variant="body2">
                  <strong>Автор:</strong> Валерий Калинин
                </Typography>
                <Typography variant="body2">
                  <strong>Книга:</strong> «Непостижимость как дар»
                </Typography>
                <Typography variant="body2">
                  <strong>Версия:</strong> 1.0 (Бета)
                </Typography>
                <Typography variant="body2">
                  <strong>Год:</strong> 2026
                </Typography>
              </Box>
            </Grid>
            
            <Grid item xs={12} md={6}>
              <Typography variant="h6" fontWeight="bold" gutterBottom>
                🔗 Полезные ссылки
              </Typography>
              
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                <Button
                  href="https://github.com/yourusername/pragmatic-pedant"
                  target="_blank"
                  rel="noopener noreferrer"
                  startIcon={<GitHubIcon />}
                  endIcon={<OpenInNewIcon />}
                  size="small"
                >
                  GitHub репозиторий
                </Button>
                
                <Button
                  href="#"
                  startIcon={<BookIcon />}
                  size="small"
                >
                  Документация
                </Button>
                
                <Button
                  href="#"
                  startIcon={<LightbulbIcon />}
                  size="small"
                >
                  Философские основы
                </Button>
              </Box>
            </Grid>
          </Grid>
          
          <Divider sx={{ my: 2 }} />
          
          <Typography variant="caption" color="text.secondary" align="center">
            © 2026 Валерий Калинин. «Самый большой враг "караван-сарая" — его собственная уверенность в избранности»
          </Typography>
        </Paper>
      </Container>
    </Box>
  );
};

export default Home;