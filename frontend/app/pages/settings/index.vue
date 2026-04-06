<script setup lang="ts">
import type { Account, CannedResponse, PaginatedResponse, Team } from "~/shared/types";

const { apiFetch } = useApi();
const authStore = useAuthStore();
const toast = useToast();

// Tabs
const activeTab = ref("profile");

// Profile
const profile = reactive({
  display_name: authStore.user?.display_name || "",
  email: authStore.user?.email || "",
  phone: (authStore.user as any)?.phone || "",
  availability: authStore.user?.availability || "online",
});
const savingProfile = ref(false);

async function saveProfile() {
  savingProfile.value = true;
  try {
    await apiFetch("/api/v1/agents/me/", {
      method: "PATCH",
      body: profile,
    });
    await authStore.fetchUser();
    toast.add({ title: "Perfil atualizado", color: "success" });
  } catch {
    toast.add({ title: "Erro ao salvar perfil", color: "error" });
  } finally {
    savingProfile.value = false;
  }
}

// Teams
const { data: teamsData } = await useAsyncData("teams", () =>
  apiFetch<PaginatedResponse<Team>>("/api/v1/teams/"),
);
const teams = computed(() => teamsData.value?.results ?? []);

// Canned Responses
const { data: cannedData, refresh: refreshCanned } = await useAsyncData("canned", () =>
  apiFetch<PaginatedResponse<CannedResponse>>("/api/v1/canned-responses/"),
);
const cannedResponses = computed(() => cannedData.value?.results ?? []);

const newCanned = reactive({ short_code: "", content: "" });
const savingCanned = ref(false);

async function addCanned() {
  if (!newCanned.short_code || !newCanned.content) return;
  savingCanned.value = true;
  try {
    await apiFetch("/api/v1/canned-responses/", {
      method: "POST",
      body: { ...newCanned },
    });
    newCanned.short_code = "";
    newCanned.content = "";
    await refreshCanned();
    toast.add({ title: "Resposta rápida criada", color: "success" });
  } catch {
    toast.add({ title: "Erro ao criar resposta", color: "error" });
  } finally {
    savingCanned.value = false;
  }
}

const tabs = [
  { label: "Perfil", value: "profile", icon: "i-lucide-user" },
  { label: "Equipes", value: "teams", icon: "i-lucide-users" },
  { label: "Respostas rápidas", value: "canned", icon: "i-lucide-zap" },
];
</script>

<template>
  <div>
    <h1 class="mb-6 text-2xl font-bold">Configurações</h1>

    <div class="flex gap-6">
      <!-- Sidebar tabs -->
      <nav class="w-48 shrink-0 space-y-1">
        <button
          v-for="tab in tabs"
          :key="tab.value"
          class="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors"
          :class="
            activeTab === tab.value
              ? 'bg-primary/10 text-primary'
              : 'text-gray-600 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800'
          "
          @click="activeTab = tab.value"
        >
          <UIcon :name="tab.icon" class="size-4" />
          {{ tab.label }}
        </button>
      </nav>

      <!-- Content -->
      <div class="flex-1">
        <!-- Profile -->
        <UCard v-if="activeTab === 'profile'">
          <template #header>
            <h2 class="font-semibold">Meu perfil</h2>
          </template>
          <form class="max-w-md space-y-4" @submit.prevent="saveProfile">
            <UFormField label="Nome de exibição">
              <UInput v-model="profile.display_name" class="w-full" />
            </UFormField>
            <UFormField label="E-mail">
              <UInput v-model="profile.email" type="email" class="w-full" />
            </UFormField>
            <UFormField label="Telefone">
              <UInput v-model="profile.phone" class="w-full" />
            </UFormField>
            <UFormField label="Disponibilidade">
              <USelect
                v-model="profile.availability"
                :items="[
                  { label: 'Online', value: 'online' },
                  { label: 'Ocupado', value: 'busy' },
                  { label: 'Offline', value: 'offline' },
                ]"
                class="w-full"
              />
            </UFormField>
            <UButton type="submit" label="Salvar" :loading="savingProfile" />
          </form>
        </UCard>

        <!-- Teams -->
        <UCard v-if="activeTab === 'teams'">
          <template #header>
            <h2 class="font-semibold">Equipes</h2>
          </template>
          <div v-if="!teams.length" class="text-sm text-gray-500">
            Nenhuma equipe cadastrada.
          </div>
          <div v-else class="space-y-3">
            <div
              v-for="team in teams"
              :key="team.id"
              class="flex items-center justify-between rounded-lg border border-gray-200 p-3 dark:border-gray-700"
            >
              <div>
                <p class="font-medium">{{ team.name }}</p>
                <p class="text-sm text-gray-500">{{ team.description }}</p>
              </div>
              <UBadge color="neutral" size="xs">
                {{ team.member_count }} membros
              </UBadge>
            </div>
          </div>
        </UCard>

        <!-- Canned Responses -->
        <UCard v-if="activeTab === 'canned'">
          <template #header>
            <h2 class="font-semibold">Respostas rápidas</h2>
          </template>
          <div class="mb-4 space-y-2">
            <div
              v-for="cr in cannedResponses"
              :key="cr.id"
              class="rounded-lg border border-gray-200 p-3 dark:border-gray-700"
            >
              <p class="text-sm font-mono text-primary">/{{ cr.short_code }}</p>
              <p class="mt-1 text-sm text-gray-600 dark:text-gray-400">{{ cr.content }}</p>
            </div>
            <p v-if="!cannedResponses.length" class="text-sm text-gray-500">
              Nenhuma resposta rápida cadastrada.
            </p>
          </div>

          <USeparator class="my-4" />

          <form class="space-y-3" @submit.prevent="addCanned">
            <UFormField label="Código">
              <UInput v-model="newCanned.short_code" placeholder="greeting" class="w-full" />
            </UFormField>
            <UFormField label="Conteúdo">
              <UTextarea v-model="newCanned.content" placeholder="Olá! Como posso ajudá-lo?" :rows="2" class="w-full" />
            </UFormField>
            <UButton type="submit" label="Criar resposta" :loading="savingCanned" />
          </form>
        </UCard>
      </div>
    </div>
  </div>
</template>
