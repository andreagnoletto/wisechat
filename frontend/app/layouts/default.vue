<script setup lang="ts">
const authStore = useAuthStore();
const route = useRoute();

const navigation = [
  { label: "Dashboard", icon: "i-lucide-layout-dashboard", to: "/" },
  { label: "Conversas", icon: "i-lucide-message-square", to: "/conversations" },
  { label: "Contatos", icon: "i-lucide-users", to: "/contacts" },
  { label: "Canais", icon: "i-lucide-plug", to: "/channels" },
  { label: "Agentes", icon: "i-lucide-user-cog", to: "/agents" },
  { label: "Automações", icon: "i-lucide-zap", to: "/automation" },
  { label: "Relatórios", icon: "i-lucide-bar-chart-3", to: "/reports" },
  { label: "Base de Conhecimento", icon: "i-lucide-brain", to: "/ai" },
  { label: "Configurações", icon: "i-lucide-settings", to: "/settings" },
];
</script>

<template>
  <div class="flex h-screen bg-gray-50 dark:bg-gray-950">
    <!-- Sidebar -->
    <aside class="flex w-64 flex-col border-r border-gray-200 bg-white dark:border-gray-800 dark:bg-gray-900">
      <!-- Logo -->
      <div class="flex h-16 items-center gap-2 border-b border-gray-200 px-6 dark:border-gray-800">
        <UIcon name="i-lucide-message-circle" class="size-7 text-primary" />
        <span class="text-lg font-bold">Chatwoot</span>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 space-y-1 p-4">
        <NuxtLink
          v-for="item in navigation"
          :key="item.to"
          :to="item.to"
          class="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors"
          :class="
            route.path === item.to || (item.to !== '/' && route.path.startsWith(item.to))
              ? 'bg-primary/10 text-primary'
              : 'text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800'
          "
        >
          <UIcon :name="item.icon" class="size-5" />
          {{ item.label }}
        </NuxtLink>
      </nav>

      <!-- User footer -->
      <div class="border-t border-gray-200 p-4 dark:border-gray-800">
        <div class="flex items-center gap-3">
          <UAvatar
            :alt="authStore.user?.display_name || authStore.user?.username || '?'"
            size="sm"
          />
          <div class="min-w-0 flex-1">
            <p class="truncate text-sm font-medium">
              {{ authStore.user?.display_name || authStore.user?.username }}
            </p>
            <p class="truncate text-xs text-gray-500">
              {{ authStore.user?.email }}
            </p>
          </div>
          <UButton
            icon="i-lucide-log-out"
            variant="ghost"
            color="neutral"
            size="xs"
            @click="authStore.logout()"
          />
        </div>
      </div>
    </aside>

    <!-- Main content -->
    <div class="flex flex-1 flex-col overflow-hidden">
      <main class="flex-1 overflow-auto p-6">
        <slot />
      </main>
    </div>
  </div>
</template>
