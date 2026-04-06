<script setup lang="ts">
import type { PaginatedResponse, ConversationListItem, ContactListItem } from "~/shared/types";

const { apiFetch } = useApi();

const { data: convStats } = await useAsyncData("conv-stats", async () => {
  const [open, pending, snoozed] = await Promise.all([
    apiFetch<PaginatedResponse<ConversationListItem>>("/api/v1/conversations/?status=open&limit=1"),
    apiFetch<PaginatedResponse<ConversationListItem>>("/api/v1/conversations/?status=pending&limit=1"),
    apiFetch<PaginatedResponse<ConversationListItem>>("/api/v1/conversations/?status=snoozed&limit=1"),
  ]);
  return {
    open: open.count,
    pending: pending.count,
    snoozed: snoozed.count,
  };
});

const { data: contactCount } = await useAsyncData("contacts-count", async () => {
  const res = await apiFetch<PaginatedResponse<ContactListItem>>("/api/v1/contacts/?limit=1");
  return res.count;
});

const stats = computed(() => [
  { label: "Conversas abertas", value: convStats.value?.open ?? 0, icon: "i-lucide-message-square", color: "text-blue-500" },
  { label: "Pendentes", value: convStats.value?.pending ?? 0, icon: "i-lucide-clock", color: "text-yellow-500" },
  { label: "Pausadas", value: convStats.value?.snoozed ?? 0, icon: "i-lucide-moon", color: "text-purple-500" },
  { label: "Contatos", value: contactCount.value ?? 0, icon: "i-lucide-users", color: "text-green-500" },
]);
</script>

<template>
  <div>
    <h1 class="mb-6 text-2xl font-bold">Dashboard</h1>

    <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <UCard v-for="stat in stats" :key="stat.label">
        <div class="flex items-center gap-4">
          <UIcon :name="stat.icon" class="size-10" :class="stat.color" />
          <div>
            <p class="text-2xl font-bold">{{ stat.value }}</p>
            <p class="text-sm text-gray-500">{{ stat.label }}</p>
          </div>
        </div>
      </UCard>
    </div>

    <div class="mt-8 grid gap-6 lg:grid-cols-2">
      <UCard>
        <template #header>
          <h2 class="font-semibold">Ações rápidas</h2>
        </template>
        <div class="flex flex-wrap gap-3">
          <UButton to="/conversations" label="Ver conversas" icon="i-lucide-message-square" />
          <UButton to="/contacts" label="Ver contatos" icon="i-lucide-users" variant="outline" />
          <UButton to="/settings" label="Configurações" icon="i-lucide-settings" variant="ghost" />
        </div>
      </UCard>
    </div>
  </div>
</template>
