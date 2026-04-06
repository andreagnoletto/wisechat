<script setup lang="ts">
import type { PaginatedResponse, ConversationListItem, ConversationStatus } from "~/shared/types";

const { apiFetch } = useApi();
const router = useRouter();

const statusFilter = ref<ConversationStatus | "all">("all");
const search = ref("");

const { data: conversations, refresh, status: fetchStatus } = await useAsyncData(
  "conversations",
  () => {
    const params = new URLSearchParams();
    if (statusFilter.value && statusFilter.value !== "all") params.set("status", statusFilter.value);
    if (search.value) params.set("search", search.value);
    const qs = params.toString();
    return apiFetch<PaginatedResponse<ConversationListItem>>(
      `/api/v1/conversations/${qs ? `?${qs}` : ""}`,
    );
  },
  { watch: [statusFilter] },
);

const statusOptions = [
  { label: "Todos", value: "all" },
  { label: "Abertas", value: "open" },
  { label: "Pendentes", value: "pending" },
  { label: "Resolvidas", value: "resolved" },
  { label: "Pausadas", value: "snoozed" },
];

const statusColor: Record<string, string> = {
  open: "info",
  pending: "warning",
  resolved: "success",
  snoozed: "neutral",
};

function onSearch() {
  refresh();
}

function timeAgo(date: string) {
  const diff = Date.now() - new Date(date).getTime();
  const minutes = Math.floor(diff / 60000);
  if (minutes < 1) return "agora";
  if (minutes < 60) return `${minutes}m`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h`;
  const days = Math.floor(hours / 24);
  return `${days}d`;
}
</script>

<template>
  <div>
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-2xl font-bold">Conversas</h1>
    </div>

    <!-- Filters -->
    <div class="mb-4 flex flex-wrap items-center gap-3">
      <USelect
        v-model="statusFilter"
        :items="statusOptions"
        placeholder="Filtrar por status"
        class="w-40"
      />
      <form class="flex gap-2" @submit.prevent="onSearch">
        <UInput v-model="search" placeholder="Buscar..." icon="i-lucide-search" class="w-64" />
        <UButton type="submit" label="Buscar" variant="outline" />
      </form>
    </div>

    <!-- List -->
    <div v-if="fetchStatus === 'pending'" class="py-12 text-center text-gray-500">
      Carregando...
    </div>

    <div v-else-if="!conversations?.results?.length" class="py-12 text-center text-gray-500">
      Nenhuma conversa encontrada.
    </div>

    <div v-else class="space-y-2">
      <UCard
        v-for="conv in conversations.results"
        :key="conv.id"
        class="cursor-pointer transition hover:ring-2 hover:ring-primary/30"
        @click="router.push(`/conversations/${conv.id}`)"
      >
        <div class="flex items-center justify-between">
          <div class="min-w-0 flex-1">
            <div class="flex items-center gap-2">
              <span class="font-medium">{{ conv.contact_name }}</span>
              <UBadge :color="(statusColor[conv.status] as any) || 'neutral'" size="xs">
                {{ conv.status }}
              </UBadge>
              <UBadge v-if="conv.priority > 0" color="error" variant="subtle" size="xs">
                P{{ conv.priority }}
              </UBadge>
            </div>
            <p v-if="conv.last_message_preview" class="mt-1 truncate text-sm text-gray-500">
              {{ conv.last_message_preview.content }}
            </p>
          </div>
          <div class="ml-4 shrink-0 text-right">
            <p class="text-xs text-gray-400">{{ timeAgo(conv.last_activity_at) }}</p>
            <p v-if="conv.assignee_name" class="mt-1 text-xs text-gray-500">
              {{ conv.assignee_name }}
            </p>
          </div>
        </div>
      </UCard>
    </div>
  </div>
</template>
