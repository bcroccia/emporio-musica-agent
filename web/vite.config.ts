import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// Em desenvolvimento o Vite repassa a API e as fotos para o servidor Python (emporio-api, porta 8000).
const API = 'http://127.0.0.1:8000';

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { proxy: { '/api': API, '/media': API } },
});
