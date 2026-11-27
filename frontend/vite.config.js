import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Адрес API можно переопределить переменной окружения VITE_API_URL.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': 'http://localhost:8000',
      '/health': 'http://localhost:8000',
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
  },
});
