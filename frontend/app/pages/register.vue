<script setup lang="ts">
definePageMeta({ layout: "auth" });

const authStore = useAuthStore();
const router = useRouter();
const toast = useToast();

const form = reactive({
  username: "",
  email: "",
  password: "",
  display_name: "",
});
const submitting = ref(false);

async function handleRegister() {
  submitting.value = true;
  try {
    await authStore.register(form);
    toast.add({
      title: "Conta criada!",
      description: "Faça login para continuar.",
      color: "success",
    });
    router.push("/login");
  } catch (error: any) {
    const detail =
      error?.data?.username?.[0] ||
      error?.data?.email?.[0] ||
      error?.data?.detail ||
      "Erro ao criar conta.";
    toast.add({ title: "Erro", description: detail, color: "error" });
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <form @submit.prevent="handleRegister" class="space-y-4">
    <UFormField label="Nome">
      <UInput
        v-model="form.display_name"
        placeholder="Seu nome"
        icon="i-lucide-id-card"
        class="w-full"
      />
    </UFormField>

    <UFormField label="Usuário">
      <UInput
        v-model="form.username"
        placeholder="seu.usuario"
        icon="i-lucide-user"
        required
        class="w-full"
      />
    </UFormField>

    <UFormField label="E-mail">
      <UInput
        v-model="form.email"
        type="email"
        placeholder="voce@email.com"
        icon="i-lucide-mail"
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
      label="Criar conta"
      block
      :loading="submitting"
    />

    <p class="text-center text-sm text-gray-500">
      Já tem conta?
      <NuxtLink to="/login" class="text-primary font-medium hover:underline">
        Entrar
      </NuxtLink>
    </p>
  </form>
</template>
