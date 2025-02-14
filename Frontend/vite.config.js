import path from "path";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    proxy: {
      '/livre': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        ws: true,
      },
    },
  },
  // Ajout des options pour le développement
  build: {
    sourcemap: true,
  },
  define: {
    'process.env': {},
  },
  // Configuration des ports
  preview: {
    port: 5173,
    strictPort: true,
  },
  // Configuration CORS
  cors: true,
});