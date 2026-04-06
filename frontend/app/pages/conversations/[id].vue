<script setup lang="ts">
import type { Conversation, Message, PaginatedResponse } from "~/shared/types";

const route = useRoute();
const { apiFetch } = useApi();
const authStore = useAuthStore();
const toast = useToast();
const conversationId = Number(route.params.id);

// Fetch conversation detail
const { data: conversation, refresh: refreshConv } = await useAsyncData(
  `conversation-${conversationId}`,
  () => apiFetch<Conversation>(`/api/v1/conversations/${conversationId}/`),
);

// Fetch messages
const { data: messagesData, refresh: refreshMessages } = await useAsyncData(
  `messages-${conversationId}`,
  () => apiFetch<PaginatedResponse<Message>>(`/api/v1/conversations/${conversationId}/messages/`),
);

const messages = computed(() => messagesData.value?.results ?? []);

// New message
const newMessage = ref("");
const isPrivate = ref(false);
const sending = ref(false);

// WebSocket
const typingUsers = ref<Map<number, string>>(new Map());

const { connected, sendMessage, sendTyping } = useWebSocket({
  conversationId,
  onMessage(msg) {
    if (messagesData.value) {
      messagesData.value.results.push(msg);
    }
    scrollToBottom();
  },
  onTyping(data) {
    if (data.is_typing) {
      typingUsers.value.set(data.user_id, data.user_name);
    } else {
      typingUsers.value.delete(data.user_id);
    }
  },
  onStatusChange(data) {
    if (conversation.value) {
      conversation.value.status = data.status as any;
    }
  },
});

const typingText = computed(() => {
  const names = [...typingUsers.value.values()].filter(
    (n) => n !== authStore.user?.display_name && n !== authStore.user?.username,
  );
  if (!names.length) return "";
  return `${names.join(", ")} está digitando...`;
});

// Scroll
const messagesContainer = ref<HTMLElement | null>(null);
function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
    }
  });
}
onMounted(scrollToBottom);

// Send message (via REST as fallback, WS will broadcast)
async function handleSend() {
  if (!newMessage.value.trim()) return;
  sending.value = true;
  try {
    if (connected.value) {
      sendMessage(newMessage.value, "text", isPrivate.value);
    } else {
      await apiFetch(`/api/v1/conversations/${conversationId}/messages/`, {
        method: "POST",
        body: {
          content: newMessage.value,
          message_type: 1,
          private: isPrivate.value,
        },
      });
      await refreshMessages();
      scrollToBottom();
    }
    newMessage.value = "";
  } catch {
    toast.add({ title: "Erro ao enviar mensagem", color: "error" });
  } finally {
    sending.value = false;
  }
}

// Typing indicator
let typingTimer: ReturnType<typeof setTimeout> | null = null;
function onTyping() {
  sendTyping(true);
  if (typingTimer) clearTimeout(typingTimer);
  typingTimer = setTimeout(() => sendTyping(false), 2000);
}

// Actions
async function resolveConversation() {
  await apiFetch(`/api/v1/conversations/${conversationId}/resolve/`, { method: "POST" });
  await refreshConv();
  toast.add({ title: "Conversa resolvida", color: "success" });
}

async function reopenConversation() {
  await apiFetch(`/api/v1/conversations/${conversationId}/reopen/`, { method: "POST" });
  await refreshConv();
}
</script>

<template>
  <div v-if="conversation" class="flex h-[calc(100vh-7rem)] flex-col">
    <!-- Header -->
    <div class="flex items-center justify-between border-b border-gray-200 pb-4 dark:border-gray-800">
      <div class="flex items-center gap-3">
        <UButton to="/conversations" icon="i-lucide-arrow-left" variant="ghost" size="sm" />
        <div>
          <h1 class="text-lg font-bold">
            {{ conversation.contact.name }}
          </h1>
          <p class="text-sm text-gray-500">
            #{{ conversation.id }} &middot; {{ conversation.channel_type }}
          </p>
        </div>
        <UBadge
          :color="conversation.status === 'open' ? 'info' : conversation.status === 'resolved' ? 'success' : 'warning'"
          size="xs"
        >
          {{ conversation.status }}
        </UBadge>
        <span v-if="connected" class="size-2 rounded-full bg-green-500" title="WebSocket conectado" />
      </div>
      <div class="flex gap-2">
        <UButton
          v-if="conversation.status !== 'resolved'"
          label="Resolver"
          icon="i-lucide-check-circle"
          color="success"
          variant="outline"
          size="sm"
          @click="resolveConversation"
        />
        <UButton
          v-else
          label="Reabrir"
          icon="i-lucide-rotate-ccw"
          variant="outline"
          size="sm"
          @click="reopenConversation"
        />
      </div>
    </div>

    <!-- Messages -->
    <div ref="messagesContainer" class="flex-1 space-y-3 overflow-y-auto py-4">
      <div
        v-for="msg in messages"
        :key="msg.id"
        class="flex"
        :class="msg.message_type === 1 ? 'justify-end' : 'justify-start'"
      >
        <div
          class="max-w-[70%] rounded-2xl px-4 py-2"
          :class="[
            msg.message_type === 1
              ? 'bg-primary text-white rounded-br-md'
              : 'bg-gray-100 dark:bg-gray-800 rounded-bl-md',
            msg.private ? 'border-2 border-dashed border-yellow-400' : '',
          ]"
        >
          <p v-if="msg.sender_name && msg.message_type !== 1" class="mb-1 text-xs font-semibold text-gray-500">
            {{ msg.sender_name }}
          </p>
          <p class="text-sm whitespace-pre-wrap">{{ msg.content }}</p>
          <p
            class="mt-1 text-right text-[10px]"
            :class="msg.message_type === 1 ? 'text-white/60' : 'text-gray-400'"
          >
            {{ new Date(msg.created_at).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }) }}
            <span v-if="msg.private" class="ml-1">🔒</span>
          </p>
        </div>
      </div>
    </div>

    <!-- Typing indicator -->
    <p v-if="typingText" class="px-2 py-1 text-xs text-gray-400 italic">
      {{ typingText }}
    </p>

    <!-- Reply box -->
    <div class="border-t border-gray-200 pt-3 dark:border-gray-800">
      <form class="flex items-end gap-2" @submit.prevent="handleSend">
        <div class="flex-1">
          <UTextarea
            v-model="newMessage"
            placeholder="Digite sua mensagem..."
            :rows="2"
            autoresize
            class="w-full"
            @input="onTyping"
            @keydown.enter.exact.prevent="handleSend"
          />
          <label class="mt-1 flex items-center gap-1 text-xs text-gray-500">
            <input v-model="isPrivate" type="checkbox" class="rounded" />
            Nota privada
          </label>
        </div>
        <UButton
          type="submit"
          icon="i-lucide-send"
          :loading="sending"
          :disabled="!newMessage.trim()"
        />
      </form>
    </div>
  </div>
</template>
