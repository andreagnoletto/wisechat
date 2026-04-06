<script setup lang="ts">
import type { Contact, ContactNote, PaginatedResponse } from "~/shared/types";

const route = useRoute();
const { apiFetch } = useApi();
const toast = useToast();
const contactId = Number(route.params.id);

const { data: contact } = await useAsyncData(
  `contact-${contactId}`,
  () => apiFetch<Contact>(`/api/v1/contacts/${contactId}/`),
);

const { data: notesData, refresh: refreshNotes } = await useAsyncData(
  `contact-notes-${contactId}`,
  () => apiFetch<ContactNote[]>(`/api/v1/contacts/${contactId}/notes/`),
);

const notes = computed(() => notesData.value ?? []);

const newNote = ref("");
const savingNote = ref(false);

async function addNote() {
  if (!newNote.value.trim()) return;
  savingNote.value = true;
  try {
    await apiFetch(`/api/v1/contacts/${contactId}/notes/`, {
      method: "POST",
      body: { content: newNote.value },
    });
    newNote.value = "";
    await refreshNotes();
    toast.add({ title: "Nota adicionada", color: "success" });
  } catch {
    toast.add({ title: "Erro ao salvar nota", color: "error" });
  } finally {
    savingNote.value = false;
  }
}
</script>

<template>
  <div v-if="contact">
    <div class="mb-6 flex items-center gap-3">
      <UButton to="/contacts" icon="i-lucide-arrow-left" variant="ghost" size="sm" />
      <h1 class="text-2xl font-bold">{{ contact.name }}</h1>
    </div>

    <div class="grid gap-6 lg:grid-cols-3">
      <!-- Info -->
      <UCard class="lg:col-span-1">
        <template #header>
          <h2 class="font-semibold">Informações</h2>
        </template>
        <dl class="space-y-3 text-sm">
          <div>
            <dt class="text-gray-500">E-mail</dt>
            <dd>{{ contact.email || "—" }}</dd>
          </div>
          <div>
            <dt class="text-gray-500">Telefone</dt>
            <dd>{{ contact.phone || "—" }}</dd>
          </div>
          <div>
            <dt class="text-gray-500">Cidade</dt>
            <dd>{{ contact.city || "—" }}</dd>
          </div>
          <div>
            <dt class="text-gray-500">País</dt>
            <dd>{{ contact.country || "—" }}</dd>
          </div>
          <div>
            <dt class="text-gray-500">Identificador</dt>
            <dd>{{ contact.identifier || "—" }}</dd>
          </div>
          <div>
            <dt class="text-gray-500">Criado em</dt>
            <dd>{{ new Date(contact.created_at).toLocaleDateString("pt-BR") }}</dd>
          </div>
        </dl>

        <template v-if="contact.labels?.length">
          <USeparator class="my-4" />
          <div class="flex flex-wrap gap-1">
            <UBadge v-for="label in contact.labels" :key="label.id" :style="{ backgroundColor: label.color }" size="xs">
              {{ label.title }}
            </UBadge>
          </div>
        </template>
      </UCard>

      <!-- Notes -->
      <UCard class="lg:col-span-2">
        <template #header>
          <h2 class="font-semibold">Notas</h2>
        </template>

        <div class="mb-4 space-y-3">
          <div v-if="!notes.length" class="text-sm text-gray-500">
            Nenhuma nota ainda.
          </div>
          <div
            v-for="note in notes"
            :key="note.id"
            class="rounded-lg border border-gray-200 p-3 dark:border-gray-700"
          >
            <p class="text-sm whitespace-pre-wrap">{{ note.content }}</p>
            <p class="mt-2 text-xs text-gray-400">
              {{ note.user_display }} &middot;
              {{ new Date(note.created_at).toLocaleString("pt-BR") }}
            </p>
          </div>
        </div>

        <form @submit.prevent="addNote" class="flex gap-2">
          <UTextarea
            v-model="newNote"
            placeholder="Adicionar nota..."
            :rows="2"
            class="flex-1"
          />
          <UButton
            type="submit"
            icon="i-lucide-plus"
            :loading="savingNote"
            :disabled="!newNote.trim()"
          />
        </form>
      </UCard>
    </div>
  </div>
</template>
