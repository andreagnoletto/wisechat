export default defineNuxtRouteMiddleware((to) => {
  if (import.meta.server) return;

  const authStore = useAuthStore();

  const publicPages = ["/login", "/register"];
  if (publicPages.includes(to.path)) return;

  const tokens = localStorage.getItem("chatwoot_access");
  if (!tokens) {
    return navigateTo("/login");
  }

  if (!authStore.user) {
    authStore.init();
  }
});
