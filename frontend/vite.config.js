import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

// En desarrollo (y en `vite preview`), las llamadas a /api se envían a la API indicada en
// VITE_API_URL (variable de entorno o archivo .env de frontend/); por defecto, http://localhost:8000
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'VITE_');
  const destino = process.env.VITE_API_URL || env.VITE_API_URL || 'http://localhost:8000';
  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: { '/api': destino },
    },
    preview: {
      proxy: { '/api': destino },
    },
  };
});
