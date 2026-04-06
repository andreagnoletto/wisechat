import type { Message } from "~/shared/types";

interface WSOptions {
  conversationId: number;
  onMessage?: (data: Message) => void;
  onTyping?: (data: { user_id: number; user_name: string; is_typing: boolean }) => void;
  onStatusChange?: (data: { conversation_id: number; status: string }) => void;
  onAssignment?: (data: { conversation_id: number; assignee_id: number | null; assignee_name: string | null }) => void;
}

export function useWebSocket(options: WSOptions) {
  const config = useRuntimeConfig();
  const wsBase = config.public.wsBase as string;

  let socket: WebSocket | null = null;
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  const connected = ref(false);
  const reconnectAttempts = ref(0);
  const MAX_RECONNECT = 10;
  const RECONNECT_DELAY = 2000;

  function connect() {
    if (socket?.readyState === WebSocket.OPEN) return;

    const { getTokens } = useApi();
    const tokens = getTokens();
    const url = `${wsBase}/ws/conversation/${options.conversationId}/?token=${tokens?.access || ""}`;

    socket = new WebSocket(url);

    socket.onopen = () => {
      connected.value = true;
      reconnectAttempts.value = 0;
    };

    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        switch (payload.type) {
          case "message":
            options.onMessage?.(payload.data);
            break;
          case "typing":
            options.onTyping?.(payload.data);
            break;
          case "status_change":
            options.onStatusChange?.(payload.data);
            break;
          case "assignment":
            options.onAssignment?.(payload.data);
            break;
        }
      } catch {
        // Ignore malformed messages
      }
    };

    socket.onclose = () => {
      connected.value = false;
      scheduleReconnect();
    };

    socket.onerror = () => {
      socket?.close();
    };
  }

  function scheduleReconnect() {
    if (reconnectAttempts.value >= MAX_RECONNECT) return;
    reconnectTimer = setTimeout(() => {
      reconnectAttempts.value++;
      connect();
    }, RECONNECT_DELAY * Math.min(reconnectAttempts.value + 1, 5));
  }

  function sendMessage(content: string, contentType = "text", isPrivate = false) {
    if (socket?.readyState !== WebSocket.OPEN) return;
    socket.send(
      JSON.stringify({
        type: "message",
        content,
        content_type: contentType,
        private: isPrivate,
      }),
    );
  }

  function sendTyping(isTyping: boolean) {
    if (socket?.readyState !== WebSocket.OPEN) return;
    socket.send(JSON.stringify({ type: "typing", is_typing: isTyping }));
  }

  function disconnect() {
    if (reconnectTimer) clearTimeout(reconnectTimer);
    socket?.close();
    socket = null;
    connected.value = false;
  }

  onMounted(connect);
  onUnmounted(disconnect);

  return {
    connected,
    sendMessage,
    sendTyping,
    disconnect,
  };
}
