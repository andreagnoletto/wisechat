import { defineStore } from "pinia";
import type { LoginPayload, RegisterPayload, TokenPair, User } from "~/shared/types";

export const useAuthStore = defineStore("auth", () => {
  const user = ref<User | null>(null);
  const loading = ref(false);
  const { apiFetch, setTokens, clearTokens, getTokens, setAccountId } = useApi();

  const isAuthenticated = computed(() => !!user.value);

  async function login(payload: LoginPayload) {
    loading.value = true;
    try {
      const tokens = await apiFetch<TokenPair>("/api/v1/auth/login/", {
        method: "POST",
        body: payload,
      });
      setTokens(tokens);
      await fetchUser();
    } finally {
      loading.value = false;
    }
  }

  async function register(payload: RegisterPayload) {
    loading.value = true;
    try {
      await apiFetch("/api/v1/auth/register/", {
        method: "POST",
        body: payload,
      });
    } finally {
      loading.value = false;
    }
  }

  async function fetchUser() {
    try {
      user.value = await apiFetch<User>("/api/v1/agents/me/");
      // Set default account from user's memberships
      if (user.value?.account_id) {
        setAccountId(user.value.account_id);
      }
    } catch {
      user.value = null;
      clearTokens();
      navigateTo("/login");
    }
  }

  async function logout() {
    clearTokens();
    user.value = null;
    await navigateTo("/login", { replace: true });
  }

  async function init() {
    const tokens = getTokens();
    if (tokens?.access) {
      await fetchUser();
    }
  }

  return {
    user,
    loading,
    isAuthenticated,
    login,
    register,
    fetchUser,
    logout,
    init,
  };
});
