<script setup lang="ts">
import type { Channel } from '~/shared/types';

definePageMeta({ layout: 'default' });

const route = useRoute();
const { apiFetch } = useApi();
const toast = useToast();
const channel = ref<Channel | null>(null);
const loading = ref(true);
const saving = ref(false);

const typeLabels: Record<string, string> = {
  web_widget: 'Web Widget', whatsapp: 'WhatsApp (Meta)', email: 'E-mail',
  telegram: 'Telegram', facebook: 'Facebook / Instagram', api: 'API',
};

async function fetchChannel() {
  loading.value = true;
  try {
    channel.value = await apiFetch<Channel>(`/api/v1/channels/${route.params.id}/`);
  } finally {
    loading.value = false;
  }
}

async function saveChannel() {
  if (!channel.value) return;
  saving.value = true;
  try {
    const body: Record<string, any> = {
      name: channel.value.name,
      greeting_message: channel.value.greeting_message,
      auto_assignment: channel.value.auto_assignment,
    };
    const t = channel.value.channel_type;
    if (t === 'web_widget' && channel.value.web_widget) body.web_widget = { ...channel.value.web_widget };
    else if (t === 'whatsapp' && channel.value.whatsapp) body.whatsapp = { ...channel.value.whatsapp };
    else if (t === 'telegram' && channel.value.telegram) body.telegram = { ...channel.value.telegram };
    else if (t === 'facebook' && channel.value.facebook) body.facebook = { ...channel.value.facebook };
    else if (t === 'email' && channel.value.email_config) body.email_config = { ...channel.value.email_config };
    await apiFetch(`/api/v1/channels/${channel.value.id}/`, { method: 'PATCH', body });
    toast.add({ title: 'Salvo com sucesso', color: 'success' });
  } catch (e: any) {
    toast.add({ title: 'Erro ao salvar', description: e?.data?.detail || 'Verifique os campos', color: 'error' });
  } finally {
    saving.value = false;
  }
}

function webhookUrl(ch: Channel) {
  const base = window.location.origin;
  const provider = ch.channel_type === 'web_widget' ? 'widget' : ch.channel_type;
  return `${base}/api/v1/webhooks/${provider}/${ch.webhook_token}/`;
}

function copyWebhook(ch: Channel) {
  navigator.clipboard.writeText(webhookUrl(ch));
  toast.add({ title: 'URL copiada', color: 'success' });
}

onMounted(fetchChannel);
</script>

<template>
  <div>
    <div class="mb-6">
      <UButton variant="ghost" icon="i-lucide-arrow-left" to="/channels" label="Voltar aos Canais" />
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <UIcon name="i-lucide-loader-2" class="w-8 h-8 animate-spin text-gray-400" />
    </div>

    <template v-else-if="channel">
      <div class="flex items-center gap-3 mb-6">
        <h1 class="text-2xl font-bold">{{ channel.name }}</h1>
        <UBadge variant="subtle" :color="channel.is_active ? 'success' : 'neutral'">
          {{ channel.is_active ? 'Ativo' : 'Inativo' }}
        </UBadge>
        <UBadge variant="outline">{{ typeLabels[channel.channel_type] || channel.channel_type }}</UBadge>
      </div>

      <form @submit.prevent="saveChannel">
        <div class="grid gap-6 lg:grid-cols-2">
          <!-- General Config -->
          <UCard>
            <template #header>
              <h3 class="font-semibold">Configurações Gerais</h3>
            </template>
            <div class="space-y-4">
              <UFormField label="Nome do canal">
                <UInput v-model="channel.name" class="w-full" />
              </UFormField>
              <UFormField label="Mensagem de Boas-vindas">
                <UTextarea v-model="channel.greeting_message" :rows="3" class="w-full" />
              </UFormField>
              <UFormField label="Auto-atribuição de conversas">
                <UToggle v-model="channel.auto_assignment" />
              </UFormField>
            </div>
          </UCard>

          <!-- Webhook Info -->
          <UCard>
            <template #header>
              <h3 class="font-semibold">Webhook</h3>
            </template>
            <div class="space-y-4">
              <UFormField label="Token do Webhook">
                <UInput :model-value="channel.webhook_token" readonly class="w-full font-mono text-xs" />
              </UFormField>
              <UFormField label="URL do Webhook">
                <div class="flex gap-2">
                  <UInput :model-value="webhookUrl(channel)" readonly class="w-full font-mono text-xs flex-1" />
                  <UButton icon="i-lucide-copy" variant="outline" size="sm" @click="copyWebhook(channel)" />
                </div>
              </UFormField>
              <template v-if="channel.channel_type === 'whatsapp'">
                <template v-if="(channel as any).whatsapp?.provider === 'meta'">
                  <UFormField label="URL de Verificação">
                    <UInput :model-value="`${webhookUrl(channel)}verify/`" readonly class="w-full font-mono text-xs" />
                  </UFormField>
                  <UAlert icon="i-lucide-info" color="info" title="Configuração Meta">
                    <template #description>
                      No Meta for Developers → WhatsApp → Configuration, cole a URL do webhook e o token de verificação.
                    </template>
                  </UAlert>
                </template>
                <template v-else>
                  <UAlert icon="i-lucide-info" color="info" title="WAHA Webhook">
                    <template #description>
                      No painel WAHA, configure o webhook URL acima para receber mensagens. Ou use: <code>POST /webhooks/waha/{{ channel.webhook_token }}/</code>
                    </template>
                  </UAlert>
                </template>
              </template>
            </div>
          </UCard>

          <!-- ─── WhatsApp Config ─── -->
          <UCard v-if="channel.channel_type === 'whatsapp'" class="lg:col-span-2">
            <template #header>
              <h3 class="font-semibold">WhatsApp — {{ (channel as any).whatsapp?.provider === 'waha' ? 'WAHA' : 'Meta Cloud API' }}</h3>
            </template>
            <div class="space-y-4">
              <UFormField label="Provedor">
                <USelect
                  v-model="(channel as any).whatsapp.provider"
                  :items="[{ value: 'meta', label: 'Meta Cloud API (oficial)' }, { value: 'waha', label: 'WAHA (WhatsApp HTTP API)' }]"
                  class="w-full"
                />
              </UFormField>
              <UFormField label="Número de telefone">
                <UInput v-model="(channel as any).whatsapp.phone_number" placeholder="+5511999999999" class="w-full" />
              </UFormField>

              <!-- Meta fields -->
              <template v-if="(channel as any).whatsapp?.provider !== 'waha'">
                <div class="grid gap-4 md:grid-cols-2">
                  <UFormField label="Phone Number ID">
                    <UInput v-model="(channel as any).whatsapp.phone_number_id" placeholder="123456789012345" class="w-full" />
                  </UFormField>
                  <UFormField label="Business Account ID">
                    <UInput v-model="(channel as any).whatsapp.business_account_id" placeholder="123456789012345" class="w-full" />
                  </UFormField>
                  <UFormField label="Token de acesso (API Key)">
                    <UInput v-model="(channel as any).whatsapp.api_key" type="password" placeholder="Insira novo token para atualizar" class="w-full" />
                  </UFormField>
                  <UFormField label="Token de verificação">
                    <UInput v-model="(channel as any).whatsapp.webhook_verify_token" class="w-full" />
                  </UFormField>
                </div>
              </template>

              <!-- WAHA fields -->
              <template v-else>
                <div class="grid gap-4 md:grid-cols-2">
                  <UFormField label="URL do servidor WAHA">
                    <UInput v-model="(channel as any).whatsapp.waha_url" placeholder="http://waha:3000" class="w-full" />
                  </UFormField>
                  <UFormField label="API Key do WAHA">
                    <UInput v-model="(channel as any).whatsapp.waha_api_key" type="password" placeholder="Insira API key" class="w-full" />
                  </UFormField>
                  <UFormField label="Nome da sessão">
                    <UInput v-model="(channel as any).whatsapp.waha_session" placeholder="default" class="w-full" />
                  </UFormField>
                </div>
              </template>
            </div>
          </UCard>

          <!-- ─── Web Widget Config ─── -->
          <UCard v-if="channel.channel_type === 'web_widget' && channel.web_widget" class="lg:col-span-2">
            <template #header>
              <h3 class="font-semibold">Configuração do Widget</h3>
            </template>
            <div class="grid gap-4 md:grid-cols-2">
              <UFormField label="URL do Site">
                <UInput v-model="channel.web_widget.website_url" class="w-full" />
              </UFormField>
              <UFormField label="Título de Boas-vindas">
                <UInput v-model="channel.web_widget.welcome_title" class="w-full" />
              </UFormField>
              <UFormField label="Subtítulo">
                <UInput v-model="channel.web_widget.welcome_tagline" class="w-full" />
              </UFormField>
              <UFormField label="Cor do Widget">
                <UInput v-model="channel.web_widget.widget_color" type="color" class="w-full" />
              </UFormField>
            </div>
          </UCard>

          <!-- ─── Telegram Config ─── -->
          <UCard v-if="channel.channel_type === 'telegram'" class="lg:col-span-2">
            <template #header>
              <h3 class="font-semibold">Telegram Bot</h3>
            </template>
            <div class="grid gap-4 md:grid-cols-2">
              <UFormField label="Bot Token">
                <UInput v-model="(channel as any).telegram.bot_token" type="password" placeholder="Insira novo token para atualizar" class="w-full" />
              </UFormField>
              <UFormField label="Username do Bot">
                <UInput v-model="(channel as any).telegram.bot_username" placeholder="@meu_bot" class="w-full" />
              </UFormField>
            </div>
            <UAlert icon="i-lucide-info" color="info" title="Configurar Webhook no Telegram" class="mt-4">
              <template #description>
                Chame <code>https://api.telegram.org/bot&lt;TOKEN&gt;/setWebhook?url=WEBHOOK_URL</code> para conectar o bot.
              </template>
            </UAlert>
          </UCard>

          <!-- ─── Facebook / Instagram Config ─── -->
          <UCard v-if="channel.channel_type === 'facebook'" class="lg:col-span-2">
            <template #header>
              <h3 class="font-semibold">Facebook / Instagram — Meta Graph API</h3>
            </template>
            <div class="grid gap-4 md:grid-cols-2">
              <UFormField label="Page ID">
                <UInput v-model="(channel as any).facebook.page_id" class="w-full" />
              </UFormField>
              <UFormField label="Page Access Token">
                <UInput v-model="(channel as any).facebook.page_access_token" type="password" placeholder="Insira novo token para atualizar" class="w-full" />
              </UFormField>
              <UFormField label="App ID">
                <UInput v-model="(channel as any).facebook.app_id" class="w-full" />
              </UFormField>
              <UFormField label="App Secret">
                <UInput v-model="(channel as any).facebook.app_secret" type="password" placeholder="Insira novo secret para atualizar" class="w-full" />
              </UFormField>
            </div>
          </UCard>

          <!-- ─── Email Config ─── -->
          <UCard v-if="channel.channel_type === 'email'" class="lg:col-span-2">
            <template #header>
              <h3 class="font-semibold">Configuração de E-mail</h3>
            </template>
            <div class="space-y-4">
              <UFormField label="Endereço de e-mail">
                <UInput v-model="(channel as any).email_config.email" type="email" class="w-full" />
              </UFormField>
              <USeparator label="IMAP (Recebimento)" />
              <div class="grid gap-4 md:grid-cols-2">
                <UFormField label="Servidor IMAP">
                  <UInput v-model="(channel as any).email_config.imap_host" class="w-full" />
                </UFormField>
                <UFormField label="Porta">
                  <UInput v-model.number="(channel as any).email_config.imap_port" type="number" class="w-full" />
                </UFormField>
                <UFormField label="Login">
                  <UInput v-model="(channel as any).email_config.imap_login" class="w-full" />
                </UFormField>
                <UFormField label="Senha">
                  <UInput v-model="(channel as any).email_config.imap_password" type="password" class="w-full" />
                </UFormField>
                <UFormField label="Usar SSL">
                  <UToggle v-model="(channel as any).email_config.imap_enable_ssl" />
                </UFormField>
              </div>
              <USeparator label="SMTP (Envio)" />
              <div class="grid gap-4 md:grid-cols-2">
                <UFormField label="Servidor SMTP">
                  <UInput v-model="(channel as any).email_config.smtp_host" class="w-full" />
                </UFormField>
                <UFormField label="Porta">
                  <UInput v-model.number="(channel as any).email_config.smtp_port" type="number" class="w-full" />
                </UFormField>
                <UFormField label="Login">
                  <UInput v-model="(channel as any).email_config.smtp_login" class="w-full" />
                </UFormField>
                <UFormField label="Senha">
                  <UInput v-model="(channel as any).email_config.smtp_password" type="password" class="w-full" />
                </UFormField>
                <UFormField label="STARTTLS">
                  <UToggle v-model="(channel as any).email_config.smtp_enable_starttls" />
                </UFormField>
              </div>
            </div>
          </UCard>

          <!-- ─── API Channel Info ─── -->
          <UCard v-if="channel.channel_type === 'api'" class="lg:col-span-2">
            <template #header>
              <h3 class="font-semibold">Canal API</h3>
            </template>
            <UAlert icon="i-lucide-code" color="info" title="Integração via API">
              <template #description>
                Use o webhook token acima para enviar e receber mensagens programaticamente via a API REST.
              </template>
            </UAlert>
          </UCard>
        </div>

        <div class="flex justify-end mt-6 gap-3">
          <UButton variant="outline" to="/channels" label="Cancelar" />
          <UButton type="submit" :loading="saving" label="Salvar Alterações" icon="i-lucide-save" />
        </div>
      </form>
    </template>
  </div>
</template>
