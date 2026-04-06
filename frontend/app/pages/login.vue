<script setup lang="ts">
definePageMeta({ layout: "auth" });

const authStore = useAuthStore();
const router = useRouter();
const toast = useToast();

const form = reactive({
  username: "",
  password: "",
});
const submitting = ref(false);

async function handleLogin() {
  submitting.value = true;
  try {
    await authStore.login(form);
    router.push("/");
  } catch (error: any) {
    toast.add({
      title: "Erro ao entrar",
      description: error?.data?.detail || "Credenciais inválidas.",
      color: "error",
    });
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <form @submit.prevent="handleLogin" class="space-y-4">
    <UFormField label="Usuário">
      <UInput
        v-model="form.username"
        placeholder="seu.usuario"
        icon="i-lucide-user"
        autofocus
        required
        class="w-full"
      />
    </UFormField>

    <UFormField label="Senha">
      <UInput
        v-model="form.password"
        type="password"
        placeholder="••••••••"
        icon="i-lucide-lock"
        required
        class="w-full"
      />
    </UFormField>

    <UButton
      type="submit"
      label="Entrar"
      block
      :loading="submitting"
    />

    <p class="text-center text-sm text-gray-500">
      Não tem conta?
      <NuxtLink to="/register" class="text-primary font-medium hover:underline">
        Cadastre-se
      </NuxtLink>
    </p>
  </form>
</template>
