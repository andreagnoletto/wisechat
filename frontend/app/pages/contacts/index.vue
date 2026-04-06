<script setup lang="ts">
import type { PaginatedResponse, ContactListItem } from "~/shared/types";

const { apiFetch } = useApi();
const router = useRouter();
const search = ref("");

const { data: contacts, refresh, status: fetchStatus } = await useAsyncData(
  "contacts",
  () => {
    const params = new URLSearchParams();
    if (search.value) params.set("search", search.value);
    const qs = params.toString();
    return apiFetch<PaginatedResponse<ContactListItem>>(
      `/api/v1/contacts/${qs ? `?${qs}` : ""}`,
    );
  },
);

function onSearch() {
  refresh();
}
</script>

<template>
  <div>
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-2xl font-bold">Contatos</h1>
    </div>

    <form class="mb-4 flex gap-2" @submit.prevent="onSearch">
      <UInput v-model="search" placeholder="Buscar por nome, email, telefone..." icon="i-lucide-search" class="w-80" />
      <UButton type="submit" label="Buscar" variant="outline" />
    </form>

    <div v-if="fetchStatus === 'pending'" class="py-12 text-center text-gray-500">
      Carregando...
    </div>

    <div v-else-if="!contacts?.results?.length" class="py-12 text-center text-gray-500">
      Nenhum contato encontrado.
    </div>

    <UTable
      v-else
      :data="contacts.results"
      :columns="[
        { accessorKey: 'name', header: 'Nome' },
        { accessorKey: 'email', header: 'E-mail' },
        { accessorKey: 'phone', header: 'Telefone' },
        { accessorKey: 'city', header: 'Cidade' },
        { accessorKey: 'created_at', header: 'Criado em' },
      ]"
      class="cursor-pointer"
      @select="(row: ContactListItem) => router.push(`/contacts/${row.id}`)"
    />
  </div>
</template>
