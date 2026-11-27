import React, { useState } from 'react';
import {
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Typography,
  Box,
  Chip,
  useTheme,
  Alert,
  Divider
} from '@mui/material';
import {
  ThumbDownAlt as ThumbDownAltIcon,
  Close as CloseIcon,
  Send as SendIcon,
  Psychology as PsychologyIcon,
  Lightbulb as LightbulbIcon,
  Diversity3 as Diversity3Icon
} from '@mui/icons-material';

const DisagreementButton = ({ analysis, size = 'medium' }) => {
  const theme = useTheme();
  const [open, setOpen] = useState(false);
  const [feedback, setFeedback] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleClickOpen = () => {
    setOpen(true);
  };

  const handleClose = () => {
    setOpen(false);
    setFeedback('');
    setSubmitted(false);
  };

  const handleSubmit = () => {
    // Здесь будет отправка фидбека на сервер
    console.log('Отправка фидбека:', {
      analysisId: analysis?.analysis_id,
      feedback: feedback,
      timestamp: new Date().toISOString()
    });
    
    setSubmitted(true);
    
    // Закрываем через 2 секунды
    setTimeout(() => {
      handleClose();
    }, 2000);
  };

  return (
    <>
      <Button
        variant="outlined"
        size={size}
        startIcon={<ThumbDownAltIcon />}
        onClick={handleClickOpen}
        sx={{
          borderColor: theme.palette.warning.main,
          color: theme.palette.warning.dark,
          '&:hover': {
            borderColor: theme.palette.warning.dark,
            bgcolor: theme.palette.warning.light
          }
        }}
      >
        {size !== 'small' && 'Оспорить'}
      </Button>

      <Dialog
        open={open}
        onClose={handleClose}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle sx={{ pb: 1 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <ThumbDownAltIcon sx={{ color: theme.palette.warning.main }} />
            <Typography variant="h6" fontWeight="bold">
              Ваше право на несогласие
            </Typography>
          </Box>
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
            📜 Это одна интерпретация. Вы имеете право оспорить этот анализ.
          </Typography>
        </DialogTitle>

        <DialogContent dividers>
          {!submitted ? (
            <>
              <Alert severity="info" icon={<PsychologyIcon />} sx={{ mb: 2 }}>
                <Typography variant="body2">
                  <strong>Стратегическая автономия</strong> — один из 4 принципов Нового гуманизма. 
                  Ваше несогласие не ошибка, а необходимая часть диалога.
                </Typography>
              </Alert>

              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" gutterBottom>
                  🎯 <strong>Что именно вас не устраивает в этом анализе?</strong>
                </Typography>
                <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
                  Выберите или опишите свой вариант:
                </Typography>
                
                <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 2 }}>
                  <Chip label="Анализ слишком жёсткий" variant="outlined" size="small" />
                  <Chip label="Упущены нюансы" variant="outlined" size="small" />
                  <Chip label="Другая интерпретация" variant="outlined" size="small" />
                  <Chip label="Техническая ошибка" variant="outlined" size="small" />
                </Box>
              </Box>

              <TextField
                autoFocus
                margin="dense"
                label="Ваша аргументация"
                fullWidth
                multiline
                rows={4}
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                placeholder="Например: «Я имел в виду не буквальное понимание, а метафору для поведенческой эквивалентности...»"
                helperText="Чем подробнее вы опишете свою позицию, тем полезнее будет диалог"
              />

              <Box sx={{ mt: 2, p: 2, bgcolor: 'background.default', borderRadius: 1 }}>
                <Typography variant="caption" fontWeight="bold" display="block" sx={{ mb: 1 }}>
                  📚 Принципы конструктивного несогласия:
                </Typography>
                <Typography variant="caption" display="block">
                  • Сосредоточьтесь на содержании, а не на форме
                </Typography>
                <Typography variant="caption" display="block">
                  • Предложите альтернативную интерпретацию
                </Typography>
                <Typography variant="caption" display="block">
                  • Укажите на упущенные контексты
                </Typography>
              </Box>
            </>
          ) : (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <LightbulbIcon sx={{ fontSize: 64, color: theme.palette.success.main, mb: 2 }} />
              <Typography variant="h6" fontWeight="bold" gutterBottom>
                Спасибо за ваш фидбек!
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Ваше несогласие помогает системе учиться и становиться лучше.
              </Typography>
              
              <Box sx={{ mt: 3, p: 2, bgcolor: 'success.light', borderRadius: 1 }}>
                <Typography variant="caption" display="block">
                  🏛️ <strong>Экзистенциальная ставка:</strong> Система признаёт свои ошибки 
                  и учится на обратной связи. Ваш фидбек будет рассмотрен экспертами.
                </Typography>
              </Box>
            </Box>
          )}
        </DialogContent>

        {!submitted && (
          <DialogActions sx={{ p: 2 }}>
            <Button 
              onClick={handleClose} 
              startIcon={<CloseIcon />}
              color="inherit"
            >
              Отмена
            </Button>
            <Button 
              onClick={handleSubmit} 
              variant="contained" 
              startIcon={<SendIcon />}
              disabled={!feedback.trim()}
              sx={{ 
                bgcolor: theme.palette.warning.main,
                '&:hover': { bgcolor: theme.palette.warning.dark }
              }}
            >
              Отправить фидбек
            </Button>
          </DialogActions>
        )}
      </Dialog>
    </>
  );
};

export default DisagreementButton;