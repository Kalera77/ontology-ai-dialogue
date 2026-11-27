import { createTheme } from '@mui/material/styles';

/**
 * Тема приложения «Прагматичный зануда»
 * ======================================
 * 
 * Философские принципы темизации:
 * 1. Скромность — нейтральные, не агрессивные цвета
 * 2. Ясность — читаемый текст, понятная структура
 * 3. Доступность — контрастность, поддержка разных устройств
 * 4. Сосредоточенность — минимум отвлекающих элементов
 * 
 * Цветовая палитра основана на:
 * • Синий (#1976d2) — интеллект, анализ, доверие
 * • Фиолетовый (#9c27b0) — философия, глубина, рефлексия
 * • Серый (#607d8b) — нейтральность, объективность
 * • Зелёный (#4caf50) — рост, понимание, гармония
 * • Оранжевый (#ff9800) — предупреждение, внимание, уязвимость
 */

const theme = createTheme({
  // ==================== ПАЛИТРА ЦВЕТОВ ====================
  palette: {
    // Основные цвета
    primary: {
      main: '#1976d2',      // Глубокий синий — интеллект и анализ
      light: '#42a5f5',     // Светлый синий — ясность
      dark: '#1565c0',      // Тёмный синий — глубина
      contrastText: '#ffffff'
    },
    
    secondary: {
      main: '#9c27b0',      // Фиолетовый — философия и рефлексия
      light: '#ba68c8',     // Светлый фиолетовый — творчество
      dark: '#7b1fa2',      // Тёмный фиолетовый — глубина мысли
      contrastText: '#ffffff'
    },
    
    // Цвета для состояний
    error: {
      main: '#f44336',      // Красный — ошибки, критические уязвимости
      light: '#e57373',
      dark: '#d32f2f',
      contrastText: '#ffffff'
    },
    
    warning: {
      main: '#ff9800',      // Оранжевый — предупреждения, уязвимости
      light: '#ffb74d',
      dark: '#f57c00',
      contrastText: '#ffffff'
    },
    
    info: {
      main: '#2196f3',      // Голубой — информация, анализ
      light: '#64b5f6',
      dark: '#1976d2',
      contrastText: '#ffffff'
    },
    
    success: {
      main: '#4caf50',      // Зелёный — успех, понимание
      light: '#81c784',
      dark: '#388e3c',
      contrastText: '#ffffff'
    },
    
    // Фон и поверхности
    background: {
      default: '#f5f5f5',   // Светло-серый фон — нейтральность
      paper: '#ffffff',     // Белый для карточек — чистота
      level: '#e8f4fd',     // Светло-голубой для уровней — иерархия
      principle: '#f3e5f5'  // Светло-фиолетовый для принципов — философия
    },
    
    // Текст
    text: {
      primary: '#212121',   // Почти чёрный — читаемость
      secondary: '#757575', // Серый — дополнительная информация
      disabled: '#bdbdbd'   // Светло-серый — неактивные элементы
    },
    
    // Действия
    action: {
      active: '#757575',
      hover: 'rgba(25, 118, 210, 0.08)',
      hoverOpacity: 0.08,
      selected: 'rgba(25, 118, 210, 0.16)',
      selectedOpacity: 0.16,
      disabled: '#bdbdbd',
      disabledBackground: '#f5f5f5',
      disabledOpacity: 0.38,
      focus: 'rgba(25, 118, 210, 0.12)',
      focusOpacity: 0.12,
      activatedOpacity: 0.24
    },
    
    // Границы
    divider: 'rgba(0, 0, 0, 0.12)'
  },
  
  // ==================== ТИПОГРАФИКА ====================
  typography: {
    fontFamily: [
      '"Roboto"',
      '"Helvetica"',
      '"Arial"',
      'sans-serif'
    ].join(','),
    
    fontSize: 14,
    
    // Заголовки
    h1: {
      fontSize: '2.5rem',
      fontWeight: 700,
      lineHeight: 1.2,
      letterSpacing: '-0.01562em'
    },
    
    h2: {
      fontSize: '2rem',
      fontWeight: 700,
      lineHeight: 1.3,
      letterSpacing: '-0.00833em'
    },
    
    h3: {
      fontSize: '1.75rem',
      fontWeight: 600,
      lineHeight: 1.3,
      letterSpacing: '0em'
    },
    
    h4: {
      fontSize: '1.5rem',
      fontWeight: 600,
      lineHeight: 1.4,
      letterSpacing: '0.00735em'
    },
    
    h5: {
      fontSize: '1.25rem',
      fontWeight: 500,
      lineHeight: 1.5,
      letterSpacing: '0em'
    },
    
    h6: {
      fontSize: '1rem',
      fontWeight: 500,
      lineHeight: 1.6,
      letterSpacing: '0.0075em'
    },
    
    // Тело текста
    body1: {
      fontSize: '1rem',
      fontWeight: 400,
      lineHeight: 1.6,
      letterSpacing: '0.00938em'
    },
    
    body2: {
      fontSize: '0.875rem',
      fontWeight: 400,
      lineHeight: 1.6,
      letterSpacing: '0.01071em'
    },
    
    // Подписи
    caption: {
      fontSize: '0.75rem',
      fontWeight: 400,
      lineHeight: 1.6,
      letterSpacing: '0.03333em'
    },
    
    // Кнопки
    button: {
      fontSize: '0.875rem',
      fontWeight: 500,
      lineHeight: 1.75,
      letterSpacing: '0.02857em',
      textTransform: 'uppercase'
    },
    
    // Подзаголовки
    subtitle1: {
      fontSize: '1rem',
      fontWeight: 400,
      lineHeight: 1.75,
      letterSpacing: '0.00938em'
    },
    
    subtitle2: {
      fontSize: '0.875rem',
      fontWeight: 500,
      lineHeight: 1.57,
      letterSpacing: '0.00714em'
    },
    
    // Старые стили (для совместимости)
    overline: {
      fontSize: '0.75rem',
      fontWeight: 500,
      lineHeight: 2.66,
      letterSpacing: '0.08333em',
      textTransform: 'uppercase'
    }
  },
  
  // ==================== ФОРМЫ ====================
  shape: {
    borderRadius: 8  // Скруглённые углы для дружелюбия
  },
  
  // ==================== КОМПОНЕНТЫ ====================
  components: {
    // Кнопки
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          textTransform: 'none',
          fontWeight: 500,
          padding: '8px 16px'
        },
        contained: {
          boxShadow: '0 3px 5px rgba(0,0,0,0.1)',
          '&:hover': {
            boxShadow: '0 5px 8px rgba(0,0,0,0.15)'
          }
        }
      }
    },
    
    // Карточки
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
          transition: 'box-shadow 0.2s ease-in-out',
          '&:hover': {
            boxShadow: '0 4px 12px rgba(0,0,0,0.12)'
          }
        }
      }
    },
    
    // Бумага (фон для компонентов)
    MuiPaper: {
      styleOverrides: {
        root: {
          borderRadius: 12
        },
        elevation1: {
          boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
        }
      }
    },
    
    // Поля ввода
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 8,
            '& fieldset': {
              borderColor: '#e0e0e0'
            },
            '&:hover fieldset': {
              borderColor: '#90caf9'
            },
            '&.Mui-focused fieldset': {
              borderColor: '#1976d2',
              borderWidth: 2
            }
          }
        }
      }
    },
    
    // Чипы (теги)
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 16,
          fontWeight: 500
        },
        sizeSmall: {
          height: 24,
          fontSize: '0.75rem'
        }
      }
    },
    
    // Диалоги
    MuiDialog: {
      styleOverrides: {
        paper: {
          borderRadius: 16
        }
      }
    },
    
    // Таблицы
    MuiTable: {
      styleOverrides: {
        root: {
          '& .MuiTableCell-head': {
            fontWeight: 600,
            backgroundColor: '#f5f5f5'
          }
        }
      }
    },
    
    // Тултипы
    MuiTooltip: {
      styleOverrides: {
        tooltip: {
          fontSize: '0.875rem',
          backgroundColor: 'rgba(0, 0, 0, 0.87)',
          borderRadius: 8
        }
      }
    },
    
    // Снекбары (уведомления)
    MuiSnackbarContent: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          boxShadow: '0 3px 5px rgba(0,0,0,0.2)',
          minWidth: 300
        }
      }
    }
  },
  
  // ==================== КАСТОМНЫЕ ЦВЕТА ====================
  custom: {
    // Цвета для уровней сложности
    levels: {
      matter: {
        main: '#2196f3',      // Синий — алгоритмы, данные
        light: '#bbdefb',
        dark: '#0d47a1',
        contrastText: '#ffffff'
      },
      life: {
        main: '#4caf50',      // Зелёный — процессы, системы
        light: '#c8e6c9',
        dark: '#1b5e20',
        contrastText: '#ffffff'
      },
      mind: {
        main: '#ff9800',      // Оранжевый — сознание, квалиа
        light: '#ffe0b2',
        dark: '#e65100',
        contrastText: '#ffffff'
      },
      culture: {
        main: '#9c27b0',      // Фиолетовый — ценности, этика
        light: '#e1bee7',
        dark: '#4a148c',
        contrastText: '#ffffff'
      }
    },
    
    // Цвета для типов путаниц
    confusions: {
      anthropomorphism: '#ff9800',      // Оранжевый — антропоморфизм
      category_error: '#f44336',        // Красный — категориальные ошибки
      intentionality: '#ff5722',        // Глубокий оранжевый — намеренность
      emergence: '#673ab7'              // Глубокий фиолетовый — эмерджентность
    },
    
    // Цвета для статусов
    status: {
      healthy: '#4caf50',       // Зелёный — работает
      unhealthy: '#f44336',     // Красный — ошибка
      unknown: '#9e9e9e',       // Серый — неизвестно
      warning: '#ff9800'        // Оранжевый — предупреждение
    }
  }
});

export default theme;