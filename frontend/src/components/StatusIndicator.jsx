import React from 'react';
import {
  Box,
  Typography,
  Chip,
  Tooltip,
  useTheme
} from '@mui/material';
import {
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Help as HelpIcon,
  Warning as WarningIcon
} from '@mui/icons-material';

const StatusIndicator = ({ status, label, size = 'medium' }) => {
  const theme = useTheme();
  
  const statusConfig = {
    healthy: {
      color: 'success',
      icon: <CheckCircleIcon />,
      label: 'Работает',
      bgcolor: theme.palette.success.light,
      colorText: theme.palette.success.dark
    },
    unhealthy: {
      color: 'error',
      icon: <ErrorIcon />,
      label: 'Ошибка',
      bgcolor: theme.palette.error.light,
      colorText: theme.palette.error.dark
    },
    unknown: {
      color: 'warning',
      icon: <HelpIcon />,
      label: 'Неизвестно',
      bgcolor: theme.palette.warning.light,
      colorText: theme.palette.warning.dark
    },
    warning: {
      color: 'warning',
      icon: <WarningIcon />,
      label: 'Предупреждение',
      bgcolor: theme.palette.warning.light,
      colorText: theme.palette.warning.dark
    }
  };
  
  const config = statusConfig[status] || statusConfig.unknown;
  
  return (
    <Tooltip title={`Статус: ${config.label}`}>
      <Chip
        icon={config.icon}
        label={size === 'small' ? '' : label}
        size={size}
        sx={{
          bgcolor: config.bgcolor,
          color: config.colorText,
          fontWeight: 'bold',
          height: size === 'small' ? 24 : 32,
          '& .MuiChip-icon': {
            color: config.colorText,
            fontSize: size === 'small' ? 16 : 20
          }
        }}
      />
    </Tooltip>
  );
};

export default StatusIndicator;