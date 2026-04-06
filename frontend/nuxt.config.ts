// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: "2025-01-01",

  future: {
    compatibilityVersion: 4,
  },

  modules: ["@nuxt/ui", "@pinia/nuxt", "@vueuse/nuxt", "@nuxt/eslint"],

  css: ["~/assets/css/main.css"],

  runtimeConfig: {
    public: {
      apiBase: "http://localhost:8000",
      wsBase: "ws://localhost:8000",
    },
  },

  devtools: { enabled: false },

  // Disable SSR in dev to avoid vite-node IPC issues in Docker.
  // Production build uses SSR via `nuxt build`.
  ssr: process.env.NODE_ENV === "development" ? false : true,

  // Force HTTP transport for vite-node SSR (avoids IPC issues in Docker)
  experimental: {
    renderJsonPayloads: true,
  },

  nitro: {
    preset: "node-server",
  },

  vite: {
    server: {
      watch: {
        usePolling: true,
        interval: 1000,
      },
      hmr: {
        protocol: "ws",
        host: "localhost",
        port: 3000,
        clientPort: 3000,
      },
    },
  },

  // Proxy API calls in dev to avoid CORS
  routeRules: {
    "/api/**": {
      proxy: { to: "http://backend:8000/api/**" },
    },
  },

  typescript: {
    strict: true,
    shim: false,
  },

  app: {
    head: {
      title: "Chatwoot",
      meta: [
        { charset: "utf-8" },
        { name: "viewport", content: "width=device-width, initial-scale=1" },
        { name: "description", content: "Chatwoot — Plataforma de atendimento ao cliente" },
      ],
    },
  },
});
