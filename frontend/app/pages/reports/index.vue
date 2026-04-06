<script setup lang="ts">
import type { ReportOverview, TimeSeriesPoint } from '~/shared/types';

definePageMeta({ layout: 'default' });

const { apiFetch } = useApi();
const overview = ref<ReportOverview | null>(null);
const timeSeries = ref<TimeSeriesPoint[]>([]);
const loading = ref(true);
const selectedMetric = ref('conversations_count');
const days = ref(7);

const metricOptions = [
  { value: 'conversations_count', label: 'Conversas Criadas' },
  { value: 'incoming_messages', label: 'Mensagens Recebidas' },
  { value: 'outgoing_messages', label: 'Mensagens Enviadas' },
  { value: 'first_response_time', label: 'Tempo Primeira Resposta (s)' },
  { value: 'resolution_time', label: 'Tempo de Resolução (s)' },
  { value: 'resolutions_count', label: 'Resoluções' },
];

async function fetchData() {
  loading.value = true;
  try {
    const [ov, ts] = await Promise.all([
      apiFetch<ReportOverview>(`/api/v1/reports/overview/?days=${days.value}`),
      apiFetch<TimeSeriesPoint[]>(`/api/v1/reports/time-series/?metric=${selectedMetric.value}&days=${days.value}`),
    ]);
    overview.value = ov;
    timeSeries.value = ts;
  } finally {
    loading.value = false;
  }
}

function formatSeconds(s: number): string {
  if (s < 60) return `${Math.round(s)}s`;
  if (s < 3600) return `${Math.round(s / 60)}min`;
  return `${(s / 3600).toFixed(1)}h`;
}

watch([selectedMetric, days], fetchData);
onMounted(fetchData);
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold">Relatórios</h1>
      <div class="flex gap-3">
        <USelect v-model="selectedMetric" :items="metricOptions" />
        <USelect v-model.number="days" :items="[
          { value: 7, label: '7 dias' },
          { value: 14, label: '14 dias' },
          { value: 30, label: '30 dias' },
          { value: 90, label: '90 dias' },
        ]" />
      </div>
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 animate-spin text-gray-400" />
    </div>

    <template v-else>
      <!-- Overview Cards -->
      <div v-if="overview" class="grid gap-4 md:grid-cols-3 lg:grid-cols-6 mb-8">
        <UCard>
          <p class="text-xs text-gray-500 mb-1">Conversas</p>
          <p class="text-2xl font-bold">{{ Math.round(overview.conversations_count) }}</p>
        </UCard>
        <UCard>
          <p class="text-xs text-gray-500 mb-1">Msg Recebidas</p>
          <p class="text-2xl font-bold">{{ Math.round(overview.incoming_messages) }}</p>
        </UCard>
        <UCard>
          <p class="text-xs text-gray-500 mb-1">Msg Enviadas</p>
          <p class="text-2xl font-bold">{{ Math.round(overview.outgoing_messages) }}</p>
        </UCard>
        <UCard>
          <p class="text-xs text-gray-500 mb-1">1ª Resposta</p>
          <p class="text-2xl font-bold">{{ formatSeconds(overview.first_response_time) }}</p>
        </UCard>
        <UCard>
          <p class="text-xs text-gray-500 mb-1">Resolução</p>
          <p class="text-2xl font-bold">{{ formatSeconds(overview.resolution_time) }}</p>
        </UCard>
        <UCard>
          <p class="text-xs text-gray-500 mb-1">Resoluções</p>
          <p class="text-2xl font-bold">{{ Math.round(overview.resolutions_count) }}</p>
        </UCard>
      </div>

      <!-- Time Series (simple table — chart lib can be added later) -->
      <UCard>
        <template #header>
          <h3 class="font-semibold">
            {{ metricOptions.find(m => m.value === selectedMetric)?.label }} — Últimos {{ days }} dias
          </h3>
        </template>
        <div v-if="timeSeries.length === 0" class="text-center py-8 text-gray-500">
          Nenhum dado disponível para o período.
        </div>
        <div v-else class="space-y-1">
          <div v-for="point in timeSeries" :key="point.date" class="flex items-center gap-3">
            <span class="text-sm text-gray-500 w-24">{{ point.date }}</span>
            <div class="flex-1 bg-gray-100 rounded-full h-4 dark:bg-gray-800">
              <div
                class="bg-primary h-4 rounded-full transition-all"
                :style="{
                  width: `${Math.min(100, (point.value / Math.max(...timeSeries.map(p => p.value), 1)) * 100)}%`,
                }"
              />
            </div>
            <span class="text-sm font-mono w-16 text-right">{{ Math.round(point.value * 100) / 100 }}</span>
          </div>
        </div>
      </UCard>
    </template>
  </div>
</template>
