<template>
  <div class="flex min-h-screen items-center justify-center bg-gray-50 dark:bg-gray-950">
    <div class="w-full max-w-md">
      <div class="mb-8 text-center">
        <UIcon name="i-lucide-message-circle" class="mx-auto size-12 text-primary" />
        <h1 class="mt-4 text-2xl font-bold">Chatwoot</h1>
        <p class="mt-1 text-sm text-gray-500">Plataforma de atendimento ao cliente</p>
      </div>
      <UCard>
        <slot />
      </UCard>
    </div>
  </div>
</template>
