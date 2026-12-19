import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Vite configuration for the WarmthLoop React frontend.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
});
