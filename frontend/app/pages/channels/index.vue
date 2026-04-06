<script setup lang="ts">
import type { ChannelListItem, PaginatedResponse } from '~/shared/types';

definePageMeta({ layout: 'default' });

const { apiFetch } = useApi();
const toast = useToast();
const channels = ref<ChannelListItem[]>([]);
const loading = ref(true);
const showCreateModal = ref(false);
const creating = ref(false);

const channelTypes = [
  { value: 'web_widget', label: 'Web Widget', icon: 'i-lucide-globe', description: 'Chat ao vivo no seu site' },
  { value: 'whatsapp', label: 'WhatsApp', icon: 'i-lucide-message-circle', description: 'Meta Cloud API ou WAHA (WhatsApp HTTP API)' },
  { value: 'telegram', label: 'Telegram', icon: 'i-lucide-send', description: 'Bot do Telegram' },
  { value: 'facebook', label: 'Facebook / Instagram', icon: 'i-lucide-facebook', description: 'Messenger e Instagram via Meta Graph API' },
  { value: 'email', label: 'E-mail', icon: 'i-lucide-mail', description: 'IMAP + SMTP' },
  { value: 'api', label: 'API', icon: 'i-lucide-code', description: 'Canal customizado via API' },
];

const channelTypeLabels: Record<string, string> = Object.fromEntries(channelTypes.map(t => [t.value, t.label]));
const channelTypeIcons: Record<string, string> = Object.fromEntries(channelTypes.map(t => [t.value, t.icon]));

// ─── Create form state ───────────────────────────────────────────

const step = ref<'type' | 'config'>('type');

const newChannel = reactive({
  name: '',
  channel_type: '',
  // WhatsApp
  whatsapp: { provider: 'meta' as 'meta' | 'waha', phone_number: '', phone_number_id: '', business_account_id: '', api_key: '', webhook_verify_token: '', waha_url: '', waha_api_key: '', waha_session: 'default' },
  // Web Widget
  web_widget: { website_url: '', welcome_title: 'Olá!', welcome_tagline: 'Estamos aqui para ajudá-lo!', widget_color: '#1F93FF' },
  // Telegram
  telegram: { bot_token: '', bot_username: '' },
  // Facebook
  facebook: { page_id: '', page_access_token: '', app_id: '', app_secret: '' },
  // Email
  email_config: { email: '', imap_host: '', imap_port: 993, imap_login: '', imap_password: '', imap_enable_ssl: true, smtp_host: '', smtp_port: 587, smtp_login: '', smtp_password: '', smtp_enable_starttls: true },
});

function selectType(type: string) {
  newChannel.channel_type = type;
  step.value = 'config';
}

function resetModal() {
  step.value = 'type';
  newChannel.name = '';
  newChannel.channel_type = '';
  newChannel.whatsapp = { provider: 'meta', phone_number: '', phone_number_id: '', business_account_id: '', api_key: '', webhook_verify_token: '', waha_url: '', waha_api_key: '', waha_session: 'default' };
  newChannel.web_widget = { website_url: '', welcome_title: 'Olá!', welcome_tagline: 'Estamos aqui para ajudá-lo!', widget_color: '#1F93FF' };
  newChannel.telegram = { bot_token: '', bot_username: '' };
  newChannel.facebook = { page_id: '', page_access_token: '', app_id: '', app_secret: '' };
  newChannel.email_config = { email: '', imap_host: '', imap_port: 993, imap_login: '', imap_password: '', imap_enable_ssl: true, smtp_host: '', smtp_port: 587, smtp_login: '', smtp_password: '', smtp_enable_starttls: true };
  showCreateModal.value = false;
}

// Build create payload with provider-specific nested data
function buildPayload() {
  const base: Record<string, any> = { name: newChannel.name, channel_type: newChannel.channel_type };
  const type = newChannel.channel_type;
  if (type === 'whatsapp') base.whatsapp = { ...newChannel.whatsapp };
  else if (type === 'web_widget') base.web_widget = { ...newChannel.web_widget };
  else if (type === 'telegram') base.telegram = { ...newChannel.telegram };
  else if (type === 'facebook') base.facebook = { ...newChannel.facebook };
  else if (type === 'email') base.email_config = { ...newChannel.email_config };
  return base;
}

async function createChannel() {
  creating.value = true;
  try {
    await apiFetch('/api/v1/channels/', { method: 'POST', body: buildPayload() });
    toast.add({ title: 'Canal criado com sucesso', color: 'success' });
    resetModal();
    await fetchChannels();
  } catch (e: any) {
    toast.add({ title: 'Erro ao criar canal', description: e?.data?.detail || 'Verifique os campos', color: 'error' });
  } finally {
    creating.value = false;
  }
}

async function fetchChannels() {
  loading.value = true;
  try {
    const data = await apiFetch<PaginatedResponse<ChannelListItem>>('/api/v1/channels/');
    channels.value = data.results;
  } finally {
    loading.value = false;
  }
}

async function toggleChannel(ch: ChannelListItem) {
  await apiFetch(`/api/v1/channels/${ch.id}/`, { method: 'PATCH', body: { is_active: !ch.is_active } });
  await fetchChannels();
}

async function deleteChannel(ch: ChannelListItem) {
  if (!confirm(`Excluir canal "${ch.name}"? Esta ação não pode ser desfeita.`)) return;
  try {
    await apiFetch(`/api/v1/channels/${ch.id}/`, { method: 'DELETE' });
    toast.add({ title: 'Canal excluído', color: 'success' });
    await fetchChannels();
  } catch {
    toast.add({ title: 'Erro ao excluir canal', color: 'error' });
  }
}

onMounted(fetchChannels);
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold">Canais (Inboxes)</h1>
      <UButton icon="i-lucide-plus" label="Novo Canal" @click="showCreateModal = true" />
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <UIcon name="i-lucide-loader-2" class="w-8 h-8 animate-spin text-gray-400" />
    </div>

    <div v-else-if="!channels.length" class="text-center py-12">
      <UIcon name="i-lucide-plug" class="w-12 h-12 mx-auto text-gray-300 mb-3" />
      <p class="text-gray-500 mb-4">Nenhum canal configurado ainda</p>
      <UButton label="Criar primeiro canal" @click="showCreateModal = true" />
    </div>

    <div v-else class="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      <UCard v-for="ch in channels" :key="ch.id">
        <div class="flex items-center gap-3 mb-3">
          <div class="flex items-center justify-center w-10 h-10 rounded-lg bg-primary/10">
            <UIcon :name="channelTypeIcons[ch.channel_type] || 'i-lucide-plug'" class="w-5 h-5 text-primary" />
          </div>
          <div class="flex-1 min-w-0">
            <p class="font-semibold truncate">{{ ch.name }}</p>
            <p class="text-xs text-gray-500">{{ channelTypeLabels[ch.channel_type] || ch.channel_type }}</p>
          </div>
          <UBadge :color="ch.is_active ? 'success' : 'neutral'" variant="subtle" size="xs">
            {{ ch.is_active ? 'Ativo' : 'Inativo' }}
          </UBadge>
        </div>
        <div class="flex gap-2">
          <UButton size="xs" variant="outline" :to="`/channels/${ch.id}`" label="Configurar" icon="i-lucide-settings" />
          <UButton
            size="xs"
            :variant="ch.is_active ? 'soft' : 'outline'"
            :color="ch.is_active ? 'warning' : 'success'"
            :label="ch.is_active ? 'Desativar' : 'Ativar'"
            @click="toggleChannel(ch)"
          />
          <UButton size="xs" variant="ghost" color="error" icon="i-lucide-trash-2" @click="deleteChannel(ch)" />
        </div>
      </UCard>
    </div>

    <!-- ───── Create Channel Modal ───── -->
    <UModal v-model:open="showCreateModal" @close="resetModal">
      <template #default>
        <UCard class="min-w-[500px]">
          <template #header>
            <div class="flex items-center gap-2">
              <UButton v-if="step === 'config'" icon="i-lucide-arrow-left" variant="ghost" size="xs" @click="step = 'type'" />
              <h3 class="text-lg font-semibold">{{ step === 'type' ? 'Escolha o tipo de canal' : `Configurar ${channelTypeLabels[newChannel.channel_type]}` }}</h3>
            </div>
          </template>

          <!-- Step 1: Select Type -->
          <div v-if="step === 'type'" class="grid gap-3 sm:grid-cols-2">
            <button
              v-for="ct in channelTypes"
              :key="ct.value"
              class="flex items-start gap-3 rounded-lg border border-gray-200 p-4 text-left transition hover:border-primary hover:bg-primary/5 dark:border-gray-700"
              @click="selectType(ct.value)"
            >
              <UIcon :name="ct.icon" class="mt-0.5 w-6 h-6 text-primary shrink-0" />
              <div>
                <p class="font-medium">{{ ct.label }}</p>
                <p class="text-xs text-gray-500">{{ ct.description }}</p>
              </div>
            </button>
          </div>

          <!-- Step 2: Config Form -->
          <form v-else class="space-y-4" @submit.prevent="createChannel">
            <UFormField label="Nome do canal" required>
              <UInput v-model="newChannel.name" placeholder="Ex: WhatsApp Principal" required class="w-full" />
            </UFormField>

            <!-- WhatsApp Fields -->
            <template v-if="newChannel.channel_type === 'whatsapp'">
              <UFormField label="Provedor WhatsApp" required>
                <USelect
                  v-model="newChannel.whatsapp.provider"
                  :items="[{ value: 'meta', label: 'Meta Cloud API (oficial)' }, { value: 'waha', label: 'WAHA (WhatsApp HTTP API)' }]"
                  class="w-full"
                />
              </UFormField>
              <UFormField label="Número de telefone" required>
                <UInput v-model="newChannel.whatsapp.phone_number" placeholder="+5511999999999" required class="w-full" />
              </UFormField>

              <!-- Meta Cloud API fields -->
              <template v-if="newChannel.whatsapp.provider === 'meta'">
                <UAlert title="Meta Cloud API" description="Obtenha essas credenciais no Meta for Developers → WhatsApp → API Setup." icon="i-lucide-info" color="info" class="mb-2" />
                <UFormField label="Phone Number ID" required>
                  <UInput v-model="newChannel.whatsapp.phone_number_id" placeholder="Ex: 123456789012345" required class="w-full" />
                </UFormField>
                <UFormField label="Business Account ID" required>
                  <UInput v-model="newChannel.whatsapp.business_account_id" placeholder="Ex: 123456789012345" required class="w-full" />
                </UFormField>
                <UFormField label="Token de acesso (API Key)" required>
                  <UInput v-model="newChannel.whatsapp.api_key" type="password" placeholder="Bearer token permanente" required class="w-full" />
                </UFormField>
                <UFormField label="Token de verificação do Webhook">
                  <UInput v-model="newChannel.whatsapp.webhook_verify_token" placeholder="Token customizado para verificação" class="w-full" />
                </UFormField>
              </template>

              <!-- WAHA fields -->
              <template v-if="newChannel.whatsapp.provider === 'waha'">
                <UAlert title="WAHA (WhatsApp HTTP API)" description="Servidor self-hosted para WhatsApp. Configure a URL do seu servidor WAHA." icon="i-lucide-info" color="info" class="mb-2" />
                <UFormField label="URL do servidor WAHA" required>
                  <UInput v-model="newChannel.whatsapp.waha_url" placeholder="http://waha:3000" required class="w-full" />
                </UFormField>
                <UFormField label="API Key do WAHA">
                  <UInput v-model="newChannel.whatsapp.waha_api_key" type="password" placeholder="Opcional - depende da config do WAHA" class="w-full" />
                </UFormField>
                <UFormField label="Nome da sessão">
                  <UInput v-model="newChannel.whatsapp.waha_session" placeholder="default" class="w-full" />
                </UFormField>
              </template>
            </template>

            <!-- Web Widget Fields -->
            <template v-if="newChannel.channel_type === 'web_widget'">
              <UFormField label="URL do site" required>
                <UInput v-model="newChannel.web_widget.website_url" placeholder="https://meusite.com.br" required class="w-full" />
              </UFormField>
              <UFormField label="Título de boas-vindas">
                <UInput v-model="newChannel.web_widget.welcome_title" class="w-full" />
              </UFormField>
              <UFormField label="Subtítulo">
                <UInput v-model="newChannel.web_widget.welcome_tagline" class="w-full" />
              </UFormField>
              <UFormField label="Cor do widget">
                <UInput v-model="newChannel.web_widget.widget_color" type="color" class="w-full" />
              </UFormField>
            </template>

            <!-- Telegram Fields -->
            <template v-if="newChannel.channel_type === 'telegram'">
              <UAlert title="Telegram Bot" description="Crie um bot com @BotFather no Telegram e cole o token aqui." icon="i-lucide-info" color="info" class="mb-2" />
              <UFormField label="Bot Token" required>
                <UInput v-model="newChannel.telegram.bot_token" type="password" placeholder="123456789:ABCdefGHIjklMNOpqrsTUVwxyz" required class="w-full" />
              </UFormField>
              <UFormField label="Username do Bot">
                <UInput v-model="newChannel.telegram.bot_username" placeholder="@meu_bot" class="w-full" />
              </UFormField>
            </template>

            <!-- Facebook / Instagram Fields -->
            <template v-if="newChannel.channel_type === 'facebook'">
              <UAlert title="Meta Graph API" description="Configure no Meta for Developers → Facebook App → Messenger + Instagram." icon="i-lucide-info" color="info" class="mb-2" />
              <UFormField label="Page ID" required>
                <UInput v-model="newChannel.facebook.page_id" placeholder="ID da página do Facebook" required class="w-full" />
              </UFormField>
              <UFormField label="Page Access Token" required>
                <UInput v-model="newChannel.facebook.page_access_token" type="password" placeholder="Token de acesso da página" required class="w-full" />
              </UFormField>
              <UFormField label="App ID">
                <UInput v-model="newChannel.facebook.app_id" placeholder="ID do aplicativo Meta" class="w-full" />
              </UFormField>
              <UFormField label="App Secret">
                <UInput v-model="newChannel.facebook.app_secret" type="password" placeholder="Segredo do aplicativo" class="w-full" />
              </UFormField>
            </template>

            <!-- Email Fields -->
            <template v-if="newChannel.channel_type === 'email'">
              <UFormField label="Endereço de e-mail" required>
                <UInput v-model="newChannel.email_config.email" type="email" placeholder="suporte@empresa.com.br" required class="w-full" />
              </UFormField>
              <USeparator label="IMAP (Recebimento)" class="my-3" />
              <div class="grid gap-3 sm:grid-cols-2">
                <UFormField label="Servidor IMAP" required>
                  <UInput v-model="newChannel.email_config.imap_host" placeholder="imap.gmail.com" required class="w-full" />
                </UFormField>
                <UFormField label="Porta">
                  <UInput v-model.number="newChannel.email_config.imap_port" type="number" class="w-full" />
                </UFormField>
                <UFormField label="Login">
                  <UInput v-model="newChannel.email_config.imap_login" class="w-full" />
                </UFormField>
                <UFormField label="Senha">
                  <UInput v-model="newChannel.email_config.imap_password" type="password" class="w-full" />
                </UFormField>
              </div>
              <USeparator label="SMTP (Envio)" class="my-3" />
              <div class="grid gap-3 sm:grid-cols-2">
                <UFormField label="Servidor SMTP" required>
                  <UInput v-model="newChannel.email_config.smtp_host" placeholder="smtp.gmail.com" required class="w-full" />
                </UFormField>
                <UFormField label="Porta">
                  <UInput v-model.number="newChannel.email_config.smtp_port" type="number" class="w-full" />
                </UFormField>
                <UFormField label="Login">
                  <UInput v-model="newChannel.email_config.smtp_login" class="w-full" />
                </UFormField>
                <UFormField label="Senha">
                  <UInput v-model="newChannel.email_config.smtp_password" type="password" class="w-full" />
                </UFormField>
              </div>
            </template>

            <!-- API Channel — no extra config -->
            <template v-if="newChannel.channel_type === 'api'">
              <UAlert title="Canal API" description="Após criação, use o webhook token para enviar mensagens programaticamente." icon="i-lucide-info" color="info" />
            </template>

            <div class="flex justify-end gap-2 pt-2">
              <UButton variant="ghost" label="Cancelar" @click="resetModal" />
              <UButton type="submit" label="Criar canal" :loading="creating" />
            </div>
          </form>
        </UCard>
      </template>
    </UModal>
  </div>
</template>
