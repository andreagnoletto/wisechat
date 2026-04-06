<script setup lang="ts">
import type { KnowledgeArticle, PaginatedResponse } from '~/shared/types';

definePageMeta({ layout: 'default' });

const { apiFetch } = useApi();
const articles = ref<KnowledgeArticle[]>([]);
const loading = ref(true);
const showCreate = ref(false);

const newArticle = reactive({
  title: '',
  content: '',
  category: '',
});

async function fetchArticles() {
  loading.value = true;
  try {
    const data = await apiFetch<PaginatedResponse<KnowledgeArticle>>('/api/v1/ai/knowledge/');
    articles.value = data.results;
  } finally {
    loading.value = false;
  }
}

async function createArticle() {
  await apiFetch('/api/v1/ai/knowledge/', {
    method: 'POST',
    body: newArticle,
  });
  showCreate.value = false;
  newArticle.title = '';
  newArticle.content = '';
  newArticle.category = '';
  await fetchArticles();
}

async function deleteArticle(id: number) {
  await apiFetch(`/api/v1/ai/knowledge/${id}/`, { method: 'DELETE' });
  await fetchArticles();
}

const columns = [
  { accessorKey: 'title', header: 'Título' },
  { accessorKey: 'category', header: 'Categoria' },
  { id: 'is_active', accessorKey: 'is_active', header: 'Status' },
  { accessorKey: 'updated_at', header: 'Atualizado' },
  { id: 'actions', header: '' },
];

onMounted(fetchArticles);
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-2xl font-bold">Base de Conhecimento (IA)</h1>
        <p class="text-sm text-gray-500 mt-1">
          Artigos usados pela IA para sugerir respostas automáticas.
        </p>
      </div>
      <UButton icon="i-heroicons-plus" label="Novo Artigo" @click="showCreate = true" />
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 animate-spin text-gray-400" />
    </div>

    <UTable v-else :data="articles" :columns="columns">
      <template #is_active-cell="{ row }">
        <UBadge :color="row.original.is_active ? 'success' : 'neutral'" variant="subtle">
          {{ row.original.is_active ? 'Ativo' : 'Inativo' }}
        </UBadge>
      </template>
      <template #updated_at-cell="{ row }">
        {{ new Date(row.original.updated_at).toLocaleDateString('pt-BR') }}
      </template>
      <template #actions-cell="{ row }">
        <div class="flex gap-2">
          <UButton size="xs" color="error" variant="ghost" icon="i-heroicons-trash" @click="deleteArticle(row.original.id)" />
        </div>
      </template>
    </UTable>

    <UModal v-model:open="showCreate">
      <template #default>
        <UCard>
          <template #header>
            <h3 class="text-lg font-semibold">Novo Artigo</h3>
          </template>
          <form class="space-y-4" @submit.prevent="createArticle">
            <UFormField label="Título">
              <UInput v-model="newArticle.title" required />
            </UFormField>
            <UFormField label="Categoria">
              <UInput v-model="newArticle.category" placeholder="Ex: FAQ, Produto, Suporte" />
            </UFormField>
            <UFormField label="Conteúdo">
              <UTextarea v-model="newArticle.content" :rows="6" required />
            </UFormField>
            <div class="flex justify-end gap-2">
              <UButton variant="ghost" label="Cancelar" @click="showCreate = false" />
              <UButton type="submit" label="Criar" />
            </div>
          </form>
        </UCard>
      </template>
    </UModal>
  </div>
</template>
