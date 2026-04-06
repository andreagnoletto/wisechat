import type { TokenPair } from "~/shared/types";

const TOKEN_KEY = "chatwoot_access";
const REFRESH_KEY = "chatwoot_refresh";
const ACCOUNT_KEY = "chatwoot_account_id";

export function useApi() {
  const config = useRuntimeConfig();
  const baseURL = config.public.apiBase as string;

  function getTokens(): TokenPair | null {
    if (import.meta.server) return null;
    const access = localStorage.getItem(TOKEN_KEY);
    const refresh = localStorage.getItem(REFRESH_KEY);
    if (access && refresh) return { access, refresh };
    return null;
  }

  function setTokens(tokens: TokenPair) {
    localStorage.setItem(TOKEN_KEY, tokens.access);
    localStorage.setItem(REFRESH_KEY, tokens.refresh);
  }

  function clearTokens() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_KEY);
  }

  async function refreshAccessToken(): Promise<string | null> {
    const tokens = getTokens();
    if (!tokens?.refresh) return null;

    try {
      const data = await $fetch<TokenPair>("/api/v1/auth/refresh/", {
        baseURL,
        method: "POST",
        body: { refresh: tokens.refresh },
      });
      setTokens(data);
      return data.access;
    } catch {
      clearTokens();
      return null;
    }
  }

  function getAccountId(): string | null {
    if (import.meta.server) return null;
    return localStorage.getItem(ACCOUNT_KEY);
  }

  function setAccountId(id: string | number) {
    localStorage.setItem(ACCOUNT_KEY, String(id));
  }

  async function apiFetch<T>(
    url: string,
    opts: Parameters<typeof $fetch>[1] = {},
  ): Promise<T> {
    const tokens = getTokens();
    const headers: Record<string, string> = {
      ...(opts.headers as Record<string, string>),
    };

    if (tokens?.access) {
      headers.Authorization = `Bearer ${tokens.access}`;
    }

    const accountId = getAccountId();
    if (accountId) {
      headers["X-Account-Id"] = accountId;
    }

    try {
      return await $fetch<T>(url, {
        baseURL,
        ...opts,
        headers,
      });
    } catch (error: any) {
      // If 401, try refreshing token once
      if (error?.statusCode === 401 && tokens?.refresh) {
        const newAccess = await refreshAccessToken();
        if (newAccess) {
          headers.Authorization = `Bearer ${newAccess}`;
          return await $fetch<T>(url, {
            baseURL,
            ...opts,
            headers,
          });
        }
      }
      throw error;
    }
  }

  return {
    apiFetch,
    getTokens,
    setTokens,
    clearTokens,
    refreshAccessToken,
    getAccountId,
    setAccountId,
  };
}
