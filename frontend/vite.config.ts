import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'

// To prevent hardcoding of backend server URL, we set up a proxy in Vite configuration.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      // The chatbot (rag-service). Must stay before "/api": Vite uses the first rule that matches.
      "/api/chat": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
      "/api": {
        target: "http://localhost:8080",
        changeOrigin: true,
      },
    },
  },
});