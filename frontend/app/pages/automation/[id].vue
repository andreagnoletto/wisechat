<script setup lang="ts">
import type { AutomationRule, AutomationCondition, AutomationAction } from '~/shared/types';

definePageMeta({ layout: 'default' });

const route = useRoute();
const router = useRouter();
const { apiFetch } = useApi();
const isNew = route.params.id === 'new';
const loading = ref(!isNew);
const saving = ref(false);

const rule = reactive<{
  name: string;
  description: string;
  event_type: string;
  is_active: boolean;
  priority: number;
  conditions: AutomationCondition[];
  actions: AutomationAction[];
}>({
  name: '',
  description: '',
  event_type: 'conversation_created',
  is_active: true,
  priority: 0,
  conditions: [{ attribute: 'status', operator: 'equal', value: '' }],
  actions: [{ action_type: 'assign_agent', params: {} }],
});

const eventOptions = [
  { value: 'conversation_created', label: 'Conversa Criada' },
  { value: 'conversation_updated', label: 'Conversa Atualizada' },
  { value: 'message_created', label: 'Mensagem Criada' },
];

const attributeOptions = [
  { value: 'status', label: 'Status' },
  { value: 'priority', label: 'Prioridade' },
  { value: 'channel_type', label: 'Tipo de Canal' },
  { value: 'content', label: 'Conteúdo da Mensagem' },
  { value: 'contact_email', label: 'Email do Contato' },
];

const operatorOptions = [
  { value: 'equal', label: 'Igual a' },
  { value: 'not_equal', label: 'Diferente de' },
  { value: 'contains', label: 'Contém' },
  { value: 'not_contains', label: 'Não Contém' },
  { value: 'is_present', label: 'Está Presente' },
  { value: 'is_not_present', label: 'Não Está Presente' },
];

const actionTypeOptions = [
  { value: 'assign_agent', label: 'Atribuir Agente' },
  { value: 'assign_team', label: 'Atribuir Equipe' },
  { value: 'set_priority', label: 'Definir Prioridade' },
  { value: 'add_label', label: 'Adicionar Label' },
  { value: 'send_message', label: 'Enviar Mensagem' },
  { value: 'resolve', label: 'Resolver Conversa' },
];

function addCondition() {
  rule.conditions.push({ attribute: 'status', operator: 'equal', value: '' });
}

function removeCondition(idx: number) {
  rule.conditions.splice(idx, 1);
}

function addAction() {
  rule.actions.push({ action_type: 'assign_agent', params: {} });
}

function removeAction(idx: number) {
  rule.actions.splice(idx, 1);
}

async function fetchRule() {
  loading.value = true;
  try {
    const data = await apiFetch<AutomationRule>(`/api/v1/automation-rules/${route.params.id}/`);
    rule.name = data.name;
    rule.description = data.description;
    rule.event_type = data.event_type;
    rule.is_active = data.is_active;
    rule.priority = data.priority;
    rule.conditions = data.conditions;
    rule.actions = data.actions;
  } finally {
    loading.value = false;
  }
}

async function saveRule() {
  saving.value = true;
  try {
    if (isNew) {
      await apiFetch('/api/v1/automation-rules/', { method: 'POST', body: rule });
    } else {
      await apiFetch(`/api/v1/automation-rules/${route.params.id}/`, { method: 'PUT', body: rule });
    }
    router.push('/automation');
  } finally {
    saving.value = false;
  }
}

if (!isNew) {
  onMounted(fetchRule);
}
</script>

<template>
  <div>
    <div class="mb-6">
      <UButton variant="ghost" icon="i-heroicons-arrow-left" to="/automation" label="Voltar" />
    </div>

    <h1 class="text-2xl font-bold mb-6">{{ isNew ? 'Nova Regra' : 'Editar Regra' }}</h1>

    <div v-if="loading" class="flex justify-center py-12">
      <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 animate-spin text-gray-400" />
    </div>

    <form v-else class="space-y-6 max-w-3xl" @submit.prevent="saveRule">
      <UCard>
        <template #header><h3 class="font-semibold">Geral</h3></template>
        <div class="space-y-4">
          <UFormField label="Nome">
            <UInput v-model="rule.name" required />
          </UFormField>
          <UFormField label="Descrição">
            <UTextarea v-model="rule.description" :rows="2" />
          </UFormField>
          <div class="grid grid-cols-2 gap-4">
            <UFormField label="Evento">
              <USelect v-model="rule.event_type" :items="eventOptions" />
            </UFormField>
            <UFormField label="Prioridade">
              <UInput v-model.number="rule.priority" type="number" />
            </UFormField>
          </div>
        </div>
      </UCard>

      <UCard>
        <template #header>
          <div class="flex items-center justify-between">
            <h3 class="font-semibold">Condições (AND)</h3>
            <UButton size="xs" variant="outline" icon="i-heroicons-plus" label="Condição" @click="addCondition" />
          </div>
        </template>
        <div class="space-y-3">
          <div v-for="(cond, idx) in rule.conditions" :key="idx" class="flex gap-2 items-end">
            <UFormField label="Atributo" class="flex-1">
              <USelect v-model="cond.attribute" :items="attributeOptions" />
            </UFormField>
            <UFormField label="Operador" class="flex-1">
              <USelect v-model="cond.operator" :items="operatorOptions" />
            </UFormField>
            <UFormField label="Valor" class="flex-1">
              <UInput v-model="cond.value" :disabled="cond.operator === 'is_present' || cond.operator === 'is_not_present'" />
            </UFormField>
            <UButton
              v-if="rule.conditions.length > 1"
              icon="i-heroicons-trash"
              color="error"
              variant="ghost"
              size="xs"
              @click="removeCondition(idx)"
            />
          </div>
        </div>
      </UCard>

      <UCard>
        <template #header>
          <div class="flex items-center justify-between">
            <h3 class="font-semibold">Ações</h3>
            <UButton size="xs" variant="outline" icon="i-heroicons-plus" label="Ação" @click="addAction" />
          </div>
        </template>
        <div class="space-y-3">
          <div v-for="(act, idx) in rule.actions" :key="idx" class="flex gap-2 items-end">
            <UFormField label="Tipo" class="flex-1">
              <USelect v-model="act.action_type" :items="actionTypeOptions" />
            </UFormField>
            <UFormField v-if="act.action_type === 'send_message'" label="Mensagem" class="flex-2">
              <UInput :model-value="(act.params.message as string) || ''" @update:model-value="act.params.message = $event" />
            </UFormField>
            <UFormField v-else-if="act.action_type === 'add_label'" label="Label" class="flex-1">
              <UInput :model-value="(act.params.label as string) || ''" @update:model-value="act.params.label = $event" />
            </UFormField>
            <UFormField v-else-if="act.action_type === 'assign_agent'" label="ID do Agente" class="flex-1">
              <UInput :model-value="String(act.params.agent_id || '')" type="number" @update:model-value="act.params.agent_id = Number($event)" />
            </UFormField>
            <UFormField v-else-if="act.action_type === 'set_priority'" label="Prioridade" class="flex-1">
              <UInput :model-value="String(act.params.priority || 0)" type="number" min="0" max="4" @update:model-value="act.params.priority = Number($event)" />
            </UFormField>
            <UButton
              v-if="rule.actions.length > 1"
              icon="i-heroicons-trash"
              color="error"
              variant="ghost"
              size="xs"
              @click="removeAction(idx)"
            />
          </div>
        </div>
      </UCard>

      <div class="flex justify-end gap-3">
        <UButton variant="ghost" label="Cancelar" to="/automation" />
        <UButton type="submit" :loading="saving" :label="isNew ? 'Criar Regra' : 'Salvar'" />
      </div>
    </form>
  </div>
</template>
