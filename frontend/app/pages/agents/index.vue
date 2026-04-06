<script setup lang="ts">
import type { User } from '~/shared/types';

definePageMeta({ layout: 'default' });

const { apiFetch } = useApi();
const toast = useToast();
const agents = ref<(User & { role?: string })[]>([]);
const loading = ref(true);
const showCreateModal = ref(false);
const creating = ref(false);

const newAgent = reactive({
  username: '',
  email: '',
  password: '',
  display_name: '',
  phone: '',
  role: 'agent',
});

const availabilityLabels: Record<string, { label: string; color: string }> = {
  online: { label: 'Online', color: 'success' },
  offline: { label: 'Offline', color: 'neutral' },
  busy: { label: 'Ocupado', color: 'warning' },
};

const roleLabels: Record<string, string> = {
  administrator: 'Administrador',
  agent: 'Agente',
};

async function fetchAgents() {
  loading.value = true;
  try {
    const data = await apiFetch<{ results: (User & { role?: string })[] }>('/api/v1/agents/');
    agents.value = data.results;
  } finally {
    loading.value = false;
  }
}

async function createAgent() {
  creating.value = true;
  try {
    await apiFetch('/api/v1/agents/', {
      method: 'POST',
      body: {
        username: newAgent.username,
        email: newAgent.email,
        password: newAgent.password,
        display_name: newAgent.display_name,
        phone: newAgent.phone,
        role: newAgent.role,
      },
    });
    toast.add({ title: 'Agente criado com sucesso', color: 'success' });
    showCreateModal.value = false;
    resetForm();
    await fetchAgents();
  } catch (e: any) {
    const detail = e?.data?.detail || e?.data?.username?.[0] || e?.data?.email?.[0] || 'Verifique os campos';
    toast.add({ title: 'Erro ao criar agente', description: detail, color: 'error' });
  } finally {
    creating.value = false;
  }
}

function resetForm() {
  newAgent.username = '';
  newAgent.email = '';
  newAgent.password = '';
  newAgent.display_name = '';
  newAgent.phone = '';
  newAgent.role = 'agent';
}

async function toggleActive(agent: User) {
  try {
    await apiFetch(`/api/v1/agents/${agent.id}/`, { method: 'PATCH', body: { is_active: !agent.is_active } });
    toast.add({ title: agent.is_active ? 'Agente desativado' : 'Agente ativado', color: 'success' });
    await fetchAgents();
  } catch {
    toast.add({ title: 'Erro ao atualizar agente', color: 'error' });
  }
}

async function changeAvailability(agent: User, availability: string) {
  try {
    await apiFetch(`/api/v1/agents/${agent.id}/availability/`, { method: 'PATCH', body: { availability } });
    await fetchAgents();
  } catch {
    toast.add({ title: 'Erro ao mudar disponibilidade', color: 'error' });
  }
}

onMounted(fetchAgents);
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-2xl font-bold">Agentes</h1>
        <p class="text-sm text-gray-500 mt-1">Gerencie os membros da sua equipe de atendimento</p>
      </div>
      <UButton icon="i-lucide-user-plus" label="Novo Agente" @click="showCreateModal = true" />
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <UIcon name="i-lucide-loader-2" class="w-8 h-8 animate-spin text-gray-400" />
    </div>

    <div v-else-if="!agents.length" class="text-center py-12">
      <UIcon name="i-lucide-users" class="w-12 h-12 mx-auto text-gray-300 mb-3" />
      <p class="text-gray-500 mb-4">Nenhum agente encontrado</p>
      <UButton label="Adicionar primeiro agente" @click="showCreateModal = true" />
    </div>

    <div v-else class="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      <UCard v-for="agent in agents" :key="agent.id">
        <div class="flex items-center gap-3">
          <UAvatar :alt="agent.display_name || agent.username" size="lg" />
          <div class="flex-1 min-w-0">
            <p class="font-semibold truncate">{{ agent.display_name || agent.username }}</p>
            <p class="text-xs text-gray-500 truncate">{{ agent.email }}</p>
            <div class="flex gap-1 mt-1">
              <UBadge
                :color="availabilityLabels[agent.availability]?.color || 'neutral'"
                variant="subtle" size="xs"
              >
                {{ availabilityLabels[agent.availability]?.label || agent.availability }}
              </UBadge>
              <UBadge v-if="agent.role" variant="outline" size="xs">
                {{ roleLabels[agent.role] || agent.role }}
              </UBadge>
              <UBadge v-if="!agent.is_active" color="error" variant="subtle" size="xs">Desativado</UBadge>
            </div>
          </div>
        </div>
        <div class="flex gap-2 mt-4">
          <UButton size="xs" variant="outline"
            :label="agent.availability === 'online' ? 'Ficar Offline' : 'Ficar Online'"
            :icon="agent.availability === 'online' ? 'i-lucide-moon' : 'i-lucide-sun'"
            @click="changeAvailability(agent, agent.availability === 'online' ? 'offline' : 'online')"
          />
          <UButton size="xs"
            :variant="agent.is_active ? 'soft' : 'outline'"
            :color="agent.is_active ? 'warning' : 'success'"
            :label="agent.is_active ? 'Desativar' : 'Ativar'"
            @click="toggleActive(agent)"
          />
        </div>
      </UCard>
    </div>

    <!-- Create Agent Modal -->
    <UModal v-model:open="showCreateModal">
      <template #default>
        <UCard class="min-w-[450px]">
          <template #header>
            <h3 class="text-lg font-semibold">Novo Agente</h3>
          </template>
          <form class="space-y-4" @submit.prevent="createAgent">
            <UFormField label="Nome de usuário" required>
              <UInput v-model="newAgent.username" placeholder="joao.silva" required class="w-full" />
            </UFormField>
            <UFormField label="E-mail" required>
              <UInput v-model="newAgent.email" type="email" placeholder="joao@empresa.com" required class="w-full" />
            </UFormField>
            <UFormField label="Senha" required>
              <UInput v-model="newAgent.password" type="password" placeholder="Mínimo 8 caracteres" required minlength="8" class="w-full" />
            </UFormField>
            <UFormField label="Nome de exibição">
              <UInput v-model="newAgent.display_name" placeholder="João Silva" class="w-full" />
            </UFormField>
            <UFormField label="Telefone">
              <UInput v-model="newAgent.phone" placeholder="+5511999999999" class="w-full" />
            </UFormField>
            <UFormField label="Função">
              <USelect
                v-model="newAgent.role"
                :items="[{ value: 'agent', label: 'Agente' }, { value: 'administrator', label: 'Administrador' }]"
                class="w-full"
              />
            </UFormField>
            <div class="flex justify-end gap-2 pt-2">
              <UButton variant="ghost" label="Cancelar" @click="showCreateModal = false" />
              <UButton type="submit" label="Criar Agente" :loading="creating" />
            </div>
          </form>
        </UCard>
      </template>
    </UModal>
  </div>
</template>
