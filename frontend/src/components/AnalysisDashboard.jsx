import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Divider,
  Chip,
  Button,
  LinearProgress,
  Alert,
  Tabs,
  Tab,
  IconButton,
  Tooltip,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  useTheme
} from '@mui/material';
import {
  Timeline,
  ShowChart,
  Assessment,
  Lightbulb,
  TrendingUp,
  TrendingDown,
  TrendingFlat,
  Refresh,
  Download,
  Share,
  Info,
  Psychology,
  Category,
  Bolt,
  AutoAwesome,
  Warning,
  CheckCircle,
  History
} from '@mui/icons-material';
import { useOntology } from '../contexts/OntologyContext';

const AnalysisDashboard = () => {
  const theme = useTheme();
  const { 
    analysisHistory, 
    loadAnalysisHistory, 
    systemStatus,
    analyzeText
  } = useOntology();
  
  const [activeTab, setActiveTab] = useState(0);
  const [loading, setLoading] = useState(false);
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);
  const [timeRange, setTimeRange] = useState('all');

  useEffect(() => {
    loadAnalysisHistory();
  }, [loadAnalysisHistory]);

  useEffect(() => {
    if (analysisHistory.length > 0) {
      setSelectedAnalysis(analysisHistory[0]);
    }
  }, [analysisHistory]);

  const handleRefresh = async () => {
    setLoading(true);
    await loadAnalysisHistory();
    setLoading(false);
  };

  const handleAnalysisSelect = (analysis) => {
    setSelectedAnalysis(analysis);
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return '#4caf50';
    if (confidence >= 0.6) return '#ff9800';
    return '#f44336';
  };

  const getLevelChip = (level) => {
    const levelConfig = {
      matter: { label: 'Материя', color: 'primary' },
      life: { label: 'Жизнь', color: 'success' },
      mind: { label: 'Разум', color: 'warning' },
      culture: { label: 'Культура', color: 'secondary' },
      unknown: { label: 'Неизвестно', color: 'default' }
    };
    
    const cfg = levelConfig[level] || levelConfig.unknown;
    return (
      <Chip
        label={cfg.label}
        size="small"
        sx={{
          bgcolor: theme.palette[cfg.color].light,
          color: theme.palette[cfg.color].dark,
          fontWeight: 500
        }}
      />
    );
  };

  const getConfusionIcon = (type) => {
    const icons = {
      anthropomorphism: <Psychology />,
      category_error: <Category />,
      intentionality: <Bolt />,
      emergence: <AutoAwesome />
    };
    return icons[type] || <Warning />;
  };

  const filteredHistory = analysisHistory.filter(analysis => {
    if (timeRange === 'all') return true;
    if (timeRange === 'week') {
      const weekAgo = new Date();
      weekAgo.setDate(weekAgo.getDate() - 7);
      return new Date(analysis.timestamp) >= weekAgo;
    }
    if (timeRange === 'month') {
      const monthAgo = new Date();
      monthAgo.setMonth(monthAgo.getMonth() - 1);
      return new Date(analysis.timestamp) >= monthAgo;
    }
    return true;
  });

  const stats = {
    total: filteredHistory.length,
    anthropomorphism: filteredHistory.filter(a => 
      a.confusions?.some(c => c.type === 'anthropomorphism')
    ).length,
    category_error: filteredHistory.filter(a => 
      a.confusions?.some(c => c.type === 'category_error')
    ).length,
    intentionality: filteredHistory.filter(a => 
      a.confusions?.some(c => c.type === 'intentionality')
    ).length,
    emergence: filteredHistory.filter(a => 
      a.confusions?.some(c => c.type === 'emergence')
    ).length,
    averageConfidence: filteredHistory.length > 0 
      ? filteredHistory.reduce((sum, a) => 
          sum + (a.ontology_analysis?.confidence || 0), 0) / filteredHistory.length
      : 0
  };

  return (
    <Box sx={{ minHeight: '100vh', py: 4 }}>
      <Container maxWidth="lg">
        {/* Хедер */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="h4" fontWeight="bold" gutterBottom>
            📊 Панель анализа онтологических уязвимостей
          </Typography>
          
          <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mt: 2 }}>
            <Chip
              icon={<History />}
              label={`${stats.total} анализов`}
              color="primary"
            />
            <Chip
              icon={<Psychology />}
              label={`${stats.anthropomorphism} антропоморфизмов`}
              color="warning"
            />
            <Chip
              icon={<Category />}
              label={`${stats.category_error} категориальных ошибок`}
              color="error"
            />
            <Chip
              icon={<Bolt />}
              label={`${(stats.averageConfidence * 100).toFixed(0)}% средняя уверенность`}
              color="info"
            />
          </Box>
        </Box>

        <Grid container spacing={3}>
          {/* Левая колонка: История анализов */}
          <Grid item xs={12} md={4}>
            <Paper elevation={3} sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="h6" fontWeight="bold">
                    📜 История анализов
                  </Typography>
                  
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Tooltip title="Обновить">
                      <IconButton onClick={handleRefresh} disabled={loading} size="small">
                        <Refresh />
                      </IconButton>
                    </Tooltip>
                  </Box>
                </Box>
                
                <Box sx={{ display: 'flex', gap: 1, mt: 1 }}>
                  {['all', 'week', 'month'].map((range) => (
                    <Button
                      key={range}
                      size="small"
                      variant={timeRange === range ? 'contained' : 'outlined'}
                      onClick={() => setTimeRange(range)}
                    >
                      {range === 'all' && 'Все'}
                      {range === 'week' && 'Неделя'}
                      {range === 'month' && 'Месяц'}
                    </Button>
                  ))}
                </Box>
              </Box>
              
              <Box sx={{ p: 2, flex: 1, overflowY: 'auto' }}>
                {loading ? (
                  <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
                    <CircularProgress />
                  </Box>
                ) : filteredHistory.length === 0 ? (
                  <Box sx={{ textAlign: 'center', py: 4 }}>
                    <Assessment sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
                    <Typography variant="body2" color="text.secondary">
                      Нет анализов в выбранном периоде
                    </Typography>
                  </Box>
                ) : (
                  filteredHistory.map((analysis) => (
                    <Card
                      key={analysis.id}
                      sx={{
                        mb: 2,
                        cursor: 'pointer',
                        border: selectedAnalysis?.id === analysis.id
                          ? `2px solid ${theme.palette.primary.main}`
                          : '1px solid #e0e0e0',
                        '&:hover': {
                          borderColor: theme.palette.primary.main,
                          bgcolor: 'action.hover'
                        }
                      }}
                      onClick={() => handleAnalysisSelect(analysis)}
                    >
                      <CardContent>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <Box sx={{ flex: 1, mr: 2 }}>
                            <Typography variant="body2" sx={{ mb: 0.5 }}>
                              {analysis.originalText.length > 60 
                                ? analysis.originalText.substring(0, 60) + '...'
                                : analysis.originalText}
                            </Typography>
                            
                            <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', mt: 1 }}>
                              {analysis.confusions?.slice(0, 3).map((confusion, idx) => (
                                <Chip
                                  key={idx}
                                  icon={getConfusionIcon(confusion.type)}
                                  label={confusion.type.replace('_', ' ')}
                                  size="small"
                                  sx={{ fontSize: '0.7rem' }}
                                />
                              ))}
                            </Box>
                          </Box>
                          
                          <Chip
                            label={`${((analysis.ontology_analysis?.confidence || 0) * 100).toFixed(0)}%`}
                            size="small"
                            sx={{
                              bgcolor: getConfidenceColor(analysis.ontology_analysis?.confidence || 0),
                              color: 'white',
                              fontWeight: 'bold'
                            }}
                          />
                        </Box>
                        
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mt: 1 }}>
                          {getLevelChip(analysis.confusions?.[0]?.type || 'unknown')}
                          <Typography variant="caption" color="text.secondary">
                            {new Date(analysis.timestamp).toLocaleDateString()}
                          </Typography>
                        </Box>
                      </CardContent>
                    </Card>
                  ))
                )}
              </Box>
            </Paper>
          </Grid>

          {/* Правая колонка: Детали выбранного анализа */}
          <Grid item xs={12} md={8}>
            {selectedAnalysis ? (
              <Paper elevation={3} sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
                  <Typography variant="h6" fontWeight="bold">
                    🧠 Детали анализа
                  </Typography>
                </Box>
                
                <Box sx={{ p: 3, flex: 1, overflowY: 'auto' }}>
                  {/* Исходный текст */}
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                      📝 Исходный текст
                    </Typography>
                    <Paper sx={{ p: 2, bgcolor: 'background.default' }}>
                      <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                        {selectedAnalysis.originalText}
                      </Typography>
                    </Paper>
                  </Box>

                  {/* Обнаруженные уязвимости */}
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                      ⚠️ Обнаруженные онтологические уязвимости
                    </Typography>
                    
                    {selectedAnalysis.confusions?.length === 0 ? (
                      <Alert severity="success" icon={<CheckCircle />}>
                        Онтологических уязвимостей не обнаружено
                      </Alert>
                    ) : (
                      <TableContainer component={Paper}>
                        <Table size="small">
                          <TableHead>
                            <TableRow>
                              <TableCell>Тип</TableCell>
                              <TableCell>Фраза</TableCell>
                              <TableCell>Уязвимость</TableCell>
                              <TableCell>Уверенность</TableCell>
                            </TableRow>
                          </TableHead>
                          <TableBody>
                            {selectedAnalysis.confusions.map((confusion, idx) => (
                              <TableRow key={idx}>
                                <TableCell>
                                  <Chip
                                    icon={getConfusionIcon(confusion.type)}
                                    label={confusion.type.replace('_', ' ')}
                                    size="small"
                                    color={confusion.type === 'anthropomorphism' ? 'warning' : 'error'}
                                  />
                                </TableCell>
                                <TableCell>
                                  <Typography variant="caption">«{confusion.matched_text}»</Typography>
                                </TableCell>
                                <TableCell>
                                  <Typography variant="caption">{confusion.vulnerability_type || 'Не указана'}</Typography>
                                </TableCell>
                                <TableCell>
                                  <Chip
                                    label={`${(confusion.confidence * 100).toFixed(0)}%`}
                                    size="small"
                                    sx={{
                                      bgcolor: getConfidenceColor(confusion.confidence),
                                      color: 'white'
                                    }}
                                  />
                                </TableCell>
                              </TableRow>
                            ))}
                          </TableBody>
                        </Table>
                      </TableContainer>
                    )}
                  </Box>

                  {/* Анализ властных отношений */}
                  {selectedAnalysis.powerRelations && (
                    <Box sx={{ mb: 3 }}>
                      <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                        ⚖️ Анализ властных отношений
                      </Typography>
                      
                      <Paper sx={{ p: 2, bgcolor: 'background.default' }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                          <QuestionAnswerIcon />
                          <Typography variant="body2" fontWeight="bold">
                            {selectedAnalysis.powerRelations.primary_relation.replace('_', ' ')}
                          </Typography>
                        </Box>
                        
                        <Typography variant="caption" display="block" sx={{ mb: 1 }}>
                          Уверенность: {(selectedAnalysis.powerRelations.confidence * 100).toFixed(0)}%
                        </Typography>
                        
                        {selectedAnalysis.powerRelations.feudalism_indicators?.length > 0 && (
                          <Box>
                            <Typography variant="caption" fontWeight="bold" display="block" sx={{ mb: 0.5 }}>
                              Индикаторы цифрового феодализма:
                            </Typography>
                            {selectedAnalysis.powerRelations.feudalism_indicators.map((indicator, idx) => (
                              <Typography key={idx} variant="caption" display="block">
                                • {indicator}
                              </Typography>
                            ))}
                          </Box>
                        )}
                      </Paper>
                    </Box>
                  )}

                  {/* Сократические вопросы */}
                  {selectedAnalysis.socraticPrompts?.length > 0 && (
                    <Box sx={{ mb: 3 }}>
                      <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                        💡 Сократические вопросы для рефлексии
                      </Typography>
                      
                      <Paper sx={{ p: 2, bgcolor: 'background.default' }}>
                        {selectedAnalysis.socraticPrompts.slice(0, 5).map((prompt, idx) => (
                          <Box key={idx} sx={{ mb: 1.5 }}>
                            <Typography variant="body2">
                              {idx + 1}. {prompt}
                            </Typography>
                          </Box>
                        ))}
                      </Paper>
                    </Box>
                  )}

                  {/* Дисклеймер */}
                  <Box>
                    <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                      📜 Этический дисклеймер
                    </Typography>
                    
                    <Paper sx={{ p: 2, bgcolor: 'info.light', borderLeft: 4, borderColor: 'info.main' }}>
                      <Typography variant="caption">
                        {selectedAnalysis.disclaimer || 'Этот анализ — одна интерпретация. Непостижимость между уровнями — условие свободы, а не недостаток познания.'}
                      </Typography>
                      
                      <Box sx={{ mt: 1 }}>
                        <Typography variant="caption" display="block" fontWeight="bold">
                          Ваше право на несогласие:
                        </Typography>
                        <Typography variant="caption">
                          {selectedAnalysis.disagreement_invitation || 'Это одна интерпретация. Как бы вы оспорили этот анализ?'}
                        </Typography>
                      </Box>
                    </Paper>
                  </Box>
                </Box>
              </Paper>
            ) : (
              <Paper elevation={3} sx={{ p: 4, textAlign: 'center' }}>
                <Lightbulb sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Выберите анализ для просмотра деталей
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Кликните на любой анализ в левой колонке, чтобы увидеть подробности
                </Typography>
              </Paper>
            )}
          </Grid>
        </Grid>
      </Container>
    </Box>
  );
};

export default AnalysisDashboard;