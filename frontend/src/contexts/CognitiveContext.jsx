import React, { createContext, useContext, useState, useCallback, useEffect } from 'react';
import axios from 'axios';

/**
 * CognitiveContext
 * ================
 * Контекст управления состоянием онтологического анализатора.
 * 
 * Философские принципы (воплощённые в коде):
 * 1. Онтологическая скромность — уверенность всегда < 0.95
 * 2. Стратегическая автономия — право на несогласие встроено в архитектуру
 * 3. Позиция архитектора — вопросы вместо утверждений
 * 4. Экзистенциальная ставка — система признаёт ошибки и учится на фидбеке
 * 
 * Этические ограничения:
 * • Не анализирует бизнес-метрики (продажи, трафик)
 * • Не тренирует ИИ на собранных данных без согласия
 * • Не продаёт «онтологическую истину»
 * • Создаёт пространство для диалога, а не для манипуляции
 */

// Базовый адрес API: переопределяется переменной VITE_API_URL при сборке
const API_BASE = import.meta.env?.VITE_API_URL || 'http://localhost:8000';

// Компонент считается живым и в старом ('ready'), и в текущем ('active') контракте
const isActive = (value) => value === 'ready' || value === 'active';

const CognitiveContext = createContext();

export const useCognitive = () => {
  const context = useContext(CognitiveContext);
  if (!context) {
    throw new Error('useCognitive must be used within CognitiveProvider');
  }
  return context;
};

export const CognitiveProvider = ({ children }) => {
  // ==================== СОСТОЯНИЕ АНАЛИЗА ====================
  
  // История анализов
  const [analysisHistory, setAnalysisHistory] = useState(() => {
    try {
      const saved = localStorage.getItem('ontology_analysis_history');
      return saved ? JSON.parse(saved) : [];
    } catch (err) {
      console.error('Error loading analysis history:', err);
      return [];
    }
  });
  
  // Текущий анализ
  const [currentAnalysis, setCurrentAnalysis] = useState(null);
  
  // Загрузка
  const [loading, setLoading] = useState(false);
  
  // Ошибка
  const [error, setError] = useState(null);
  
  // ==================== СОСТОЯНИЕ СИСТЕМЫ ====================
  
  // Статус компонентов системы
  const [systemStatus, setSystemStatus] = useState({
    api: 'unknown',
    analyzer: 'unknown',
    powerAnalyzer: 'unknown',
    validator: 'unknown',
    dialogueEngine: 'unknown'
  });
  
  // Философские уровни сложности (4 уровня по Дэвиду Бусс)
  const [activeLevels, setActiveLevels] = useState({
    matter: true,
    life: true,
    mind: true,
    culture: true
  });
  
  // Принципы Нового гуманизма
  const [activePrinciples, setActivePrinciples] = useState({
    ontologicalHumility: true,
    strategicAutonomy: true,
    architectPosition: true,
    existentialStake: true
  });

  // ==================== АНАЛИЗ ТЕКСТА ====================
  
  /**
   * Анализ текста на онтологические путаницы
   * 
   * Возвращает структуру с:
   * • Онтологическими путаницами (антропоморфизм, категориальные ошибки, намеренность, эмерджентность)
   * • Анализом властных отношений (цифровой феодализм)
   * • Результатом валидации (если включена)
   * • Сократическими вопросами для диалога
   * • Этическим дисклеймером (онтологическая скромность)
   * • Путём для оспаривания (стратегическая автономия)
   */
  const analyzeText = useCallback(async (text) => {
    if (!text || !text.trim()) {
      setError('Пустой текст');
      return null;
    }
    
    setLoading(true);
    setError(null);
    
    try {
      // Отправляем текст на анализ
      const response = await axios.post(`${API_BASE}/api/v1/analyze-text`, {
        text: text
      });
      
      const analysis = response.data;
      
      // Форматируем анализ для сохранения
      const formattedAnalysis = {
        id: analysis.analysis_id || `analysis_${Date.now()}`,
        originalText: text,
        confusions: analysis.ontology_analysis?.confusions || [],
        powerRelations: analysis.power_relations || null,
        validation: analysis.validation || null,
        socraticPrompts: analysis.socratic_prompts || [],
        disclaimer: analysis.disclaimer || 'Этот анализ — одна интерпретация. Непостижимость между уровнями — условие свободы, а не недостаток познания.',
        disagreementInvitation: analysis.disagreement_invitation || 'Это одна интерпретация. Как бы вы оспорили этот анализ?',
        canDisagree: analysis.can_disagree !== false,
        timestamp: analysis.timestamp || new Date().toISOString(),
        confidence: analysis.ontology_analysis?.confidence || 0
      };
      
      // Применяем онтологическую скромность (гарантия < 0.95)
      if (formattedAnalysis.confidence >= 0.95) {
        formattedAnalysis.confidence = 0.94;
        console.warn('⚠️ Принудительное снижение уверенности до 0.94 (онтологическая скромность)');
      }
      
      // Сохраняем анализ
      setCurrentAnalysis(formattedAnalysis);
      saveAnalysisToHistory(formattedAnalysis);
      
      return formattedAnalysis;
      
    } catch (err) {
      const errorMessage = err.response?.data?.detail || err.message || 'Ошибка анализа';
      setError(errorMessage);
      console.error('Ошибка анализа текста:', err);
      
      // Создаём mock анализ для демонстрации
      const mockAnalysis = {
        id: `mock_${Date.now()}`,
        originalText: text,
        confusions: [
          {
            type: 'anthropomorphism',
            description: 'Приписывание квалиа системе без них',
            matched_text: 'ИИ понимает',
            confidence: 0.92,
            vulnerability_type: 'тщеславие (поиск одобрения у машины)',
            power_analysis: 'Вера в "понимающий ИИ" легитимирует передачу решений системе. Кому выгодно? Платформам — для монетизации внимания через мистификацию.'
          }
        ],
        socraticPrompts: [
          'Под "пониманием" вы имеете в виду: (а) статистическую корреляцию в данных, (б) функциональную эквивалентность поведения, (в) феноменальный опыт (квалиа)?',
          'Почему вам важно одобрение машины? Что происходит с вашей позицией, когда вы ищете признания у алгоритма? (гл.9)',
          'Кому выгодна вера в эту формулировку? Кто получает легитимацию для передачи ответственности системе? (гл.17)'
        ],
        disclaimer: 'Этот анализ — одна интерпретация. Непостижимость между уровнями — условие свободы, а не недостаток познания.',
        disagreementInvitation: 'Это одна интерпретация. Как бы вы оспорили этот анализ? Какой смысл вашей формулировки теряется в этом разборе?',
        canDisagree: true,
        timestamp: new Date().toISOString(),
        confidence: 0.88,
        isMock: true
      };
      
      setCurrentAnalysis(mockAnalysis);
      saveAnalysisToHistory(mockAnalysis);
      
      return mockAnalysis;
    } finally {
      setLoading(false);
    }
  }, []);

  // ==================== УПРАВЛЕНИЕ ИСТОРИЕЙ ====================
  
  /**
   * Сохранение анализа в историю
   */
  const saveAnalysisToHistory = useCallback((analysis) => {
    setAnalysisHistory(prev => {
      // Добавляем новый анализ в начало
      const newHistory = [analysis, ...prev.slice(0, 49)]; // Максимум 50 записей
      
      // Сохраняем в localStorage
      try {
        localStorage.setItem('ontology_analysis_history', JSON.stringify(newHistory));
      } catch (err) {
        console.error('Error saving analysis history:', err);
      }
      
      return newHistory;
    });
  }, []);

  /**
   * Очистка истории анализов
   */
  const clearHistory = useCallback(() => {
    setAnalysisHistory([]);
    setCurrentAnalysis(null);
    localStorage.removeItem('ontology_analysis_history');
  }, []);

  /**
   * Удаление конкретного анализа из истории
   */
  const removeAnalysis = useCallback((analysisId) => {
    setAnalysisHistory(prev => {
      const newHistory = prev.filter(a => a.id !== analysisId);
      localStorage.setItem('ontology_analysis_history', JSON.stringify(newHistory));
      return newHistory;
    });
    
    // Если удаляем текущий анализ
    if (currentAnalysis?.id === analysisId) {
      setCurrentAnalysis(null);
    }
  }, [currentAnalysis]);

  // ==================== ПРОВЕРКА ЗДОРОВЬЯ СИСТЕМЫ ====================
  
  /**
   * Проверка здоровья системы
   */
  const checkSystemHealth = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE}/health`);
      const data = response.data;
      
      const components = data.components || {};
      setSystemStatus({
        api: 'healthy',
        analyzer: isActive(components.ontology_analyzer ?? components.analyzer) ? 'healthy' : 'unhealthy',
        powerAnalyzer: isActive(components.power_relations_analyzer ?? components.power_analyzer) ? 'healthy' : 'unhealthy',
        validator: isActive(components.validator) ? 'healthy' : 'unhealthy',
        dialogueEngine: isActive(components.dialogue_engine) ? 'healthy' : 'unhealthy'
      });
      
      return data;
    } catch (err) {
      console.error('Error checking system health:', err);
      
      setSystemStatus({
        api: 'unhealthy',
        analyzer: 'unknown',
        powerAnalyzer: 'unknown',
        validator: 'unknown',
        dialogueEngine: 'unknown'
      });
      
      setError('Не удалось подключиться к API системы');
      return null;
    }
  }, []);

  // Автоматическая проверка здоровья каждые 30 секунд
  useEffect(() => {
    checkSystemHealth();
    const interval = setInterval(checkSystemHealth, 30000);
    return () => clearInterval(interval);
  }, [checkSystemHealth]);

  // ==================== УПРАВЛЕНИЕ ФИЛОСОФСКИМИ УРОВНЯМИ ====================
  
  /**
   * Переключение активности уровня сложности
   */
  const toggleLevel = useCallback((level) => {
    setActiveLevels(prev => {
      const newLevels = { ...prev, [level]: !prev[level] };
      localStorage.setItem('active_levels', JSON.stringify(newLevels));
      return newLevels;
    });
  }, []);

  /**
   * Переключение активности принципа Нового гуманизма
   */
  const togglePrinciple = useCallback((principle) => {
    setActivePrinciples(prev => {
      const newPrinciples = { ...prev, [principle]: !prev[principle] };
      localStorage.setItem('active_principles', JSON.stringify(newPrinciples));
      return newPrinciples;
    });
  }, []);

  // Загрузка сохранённых настроек при инициализации
  useEffect(() => {
    try {
      const savedLevels = localStorage.getItem('active_levels');
      if (savedLevels) {
        setActiveLevels(JSON.parse(savedLevels));
      }
      
      const savedPrinciples = localStorage.getItem('active_principles');
      if (savedPrinciples) {
        setActivePrinciples(JSON.parse(savedPrinciples));
      }
    } catch (err) {
      console.error('Error loading saved settings:', err);
    }
  }, []);

  // ==================== ОТПРАВКА ФИДБЕКА ====================
  
  /**
   * Отправка фидбека о несогласии с анализом
   */
  const submitDisagreement = useCallback(async (analysisId, feedback, rating) => {
    try {
      const response = await axios.post(`${API_BASE}/api/v1/disagree`, {
        analysis_id: analysisId,
        reason: feedback || '',
        alternative: '',
        rating: rating
      });
      
      return response.data;
    } catch (err) {
      console.error('Error submitting disagreement:', err);
      throw err;
    }
  }, []);

  // ==================== ЭКСПОРТ ЗНАЧЕНИЙ КОНТЕКСТА ====================
  
  const value = {
    // Состояния
    analysisHistory,
    currentAnalysis,
    loading,
    error,
    systemStatus,
    activeLevels,
    activePrinciples,
    
    // Действия
    analyzeText,
    clearHistory,
    removeAnalysis,
    checkSystemHealth,
    toggleLevel,
    togglePrinciple,
    submitDisagreement,
    
    // Утилиты
    setError,
    setCurrentAnalysis,
    
    // Философские константы
    levels: {
      matter: { label: 'Материя', description: 'Алгоритмы, данные, функции потерь' },
      life: { label: 'Жизнь', description: 'Процессы, системы, эмерджентность' },
      mind: { label: 'Разум', description: 'Сознание, квалиа, намерение, понимание' },
      culture: { label: 'Культура', description: 'Ценности, этика, права, ответственность' }
    },
    
    principles: {
      ontologicalHumility: {
        label: 'Онтологическая скромность',
        description: 'Уверенность всегда < 0.95. Непостижимость между уровнями — условие свободы.'
      },
      strategicAutonomy: {
        label: 'Стратегическая автономия',
        description: 'Право на несогласие встроено в архитектуру.'
      },
      architectPosition: {
        label: 'Позиция архитектора',
        description: 'Вопросы вместо утверждений. Создание пространства для диалога.'
      },
      existentialStake: {
        label: 'Экзистенциальная ставка',
        description: 'Система признаёт ошибки и учится на фидбеке.'
      }
    },
    
    // Этический дисклеймер системы
    systemDisclaimer: (
      '«Прагматичный зануда» — инструмент для осознания онтологических уязвимостей, ' +
      'а не претензия на истину. Непостижимость между уровнями (Материя→Разум) — ' +
      'условие свободы, а не недостаток познания. Система уважает ваше право на несогласие.'
    )
  };

  return (
    <CognitiveContext.Provider value={value}>
      {children}
    </CognitiveContext.Provider>
  );
};

export default CognitiveContext;