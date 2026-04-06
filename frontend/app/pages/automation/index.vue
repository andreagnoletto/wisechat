<script setup lang="ts">
import type { AutomationRuleListItem, PaginatedResponse } from '~/shared/types';

definePageMeta({ layout: 'default' });

const { apiFetch } = useApi();
const rules = ref<AutomationRuleListItem[]>([]);
const loading = ref(true);

const eventLabels: Record<string, string> = {
  conversation_created: 'Conversa Criada',
  conversation_updated: 'Conversa Atualizada',
  message_created: 'Mensagem Criada',
};

async function fetchRules() {
  loading.value = true;
  try {
    const data = await apiFetch<PaginatedResponse<AutomationRuleListItem>>('/api/v1/automation-rules/');
    rules.value = data.results;
  } finally {
    loading.value = false;
  }
}

async function toggleRule(rule: AutomationRuleListItem) {
  await apiFetch(`/api/v1/automation-rules/${rule.id}/toggle/`, { method: 'POST' });
  await fetchRules();
}

const columns = [
  { accessorKey: 'name', header: 'Nome' },
  { accessorKey: 'event_type', header: 'Evento' },
  { accessorKey: 'conditions_count', header: 'Condições' },
  { accessorKey: 'actions_count', header: 'Ações' },
  { id: 'is_active', accessorKey: 'is_active', header: 'Status' },
  { id: 'actions', header: '' },
];

onMounted(fetchRules);
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold">Automações</h1>
      <UButton icon="i-heroicons-plus" label="Nova Regra" to="/automation/new" />
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 animate-spin text-gray-400" />
    </div>

    <UTable v-else :data="rules" :columns="columns">
      <template #event_type-cell="{ row }">
        {{ eventLabels[row.original.event_type] || row.original.event_type }}
      </template>
      <template #is_active-cell="{ row }">
        <UBadge :color="row.original.is_active ? 'success' : 'neutral'" variant="subtle">
          {{ row.original.is_active ? 'Ativa' : 'Inativa' }}
        </UBadge>
      </template>
      <template #actions-cell="{ row }">
        <div class="flex gap-2">
          <UButton size="xs" variant="outline" :to="`/automation/${row.original.id}`" label="Editar" />
          <UButton
            size="xs"
            :color="row.original.is_active ? 'warning' : 'success'"
            variant="soft"
            :label="row.original.is_active ? 'Desativar' : 'Ativar'"
            @click="toggleRule(row.original)"
          />
        </div>
      </template>
    </UTable>
  </div>
</template>
