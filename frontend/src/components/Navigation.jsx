import React from 'react';
import { Box, Tabs, Tab } from '@mui/material';
import {
  Forum as ForumIcon,
  Analytics as AnalyticsIcon,
  Lightbulb as LightbulbIcon,
} from '@mui/icons-material';

/**
 * Навигация по разделам. Отдельный компонент, чтобы App.jsx не зависел от вёрстки.
 */
export default function Navigation({ activeView, onViewChange }) {
  const views = [
    { id: 'chat', label: 'Онтологический чат', icon: <ForumIcon fontSize="small" /> },
    { id: 'dashboard', label: 'Панель анализа', icon: <AnalyticsIcon fontSize="small" /> },
    { id: 'insights', label: 'Инсайты', icon: <LightbulbIcon fontSize="small" /> },
  ];

  const current = Math.max(0, views.findIndex(v => v.id === activeView));

  return (
    <Box sx={{ bgcolor: 'background.paper', borderBottom: 1, borderColor: 'divider' }}>
      <Tabs
        value={current}
        onChange={(event, index) => onViewChange(views[index].id)}
        variant="fullWidth"
        textColor="primary"
        indicatorColor="primary"
      >
        {views.map(view => (
          <Tab key={view.id} icon={view.icon} iconPosition="start" label={view.label} />
        ))}
      </Tabs>
    </Box>
  );
}
