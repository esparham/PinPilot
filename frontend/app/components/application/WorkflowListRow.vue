<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router';

defineOptions({ name: 'WorkflowListRow' });
defineProps<{
  name: string;
  stepCount: number;
  enabled: boolean;
  manualTrigger: boolean;
  subworkflow?: boolean;
  published: boolean;
  location: RouteLocationRaw;
  status: string;
  busy: boolean;
}>();
const emit = defineEmits<{ run: []; toggle: []; remove: [] }>();
</script>

<template>
  <article class="workflow-list-row">
    <NuxtLink class="workflow-list-open" :to="location">
      <span aria-hidden="true" class="workflow-list-icon">⇄</span>
      <span class="min-w-0">
        <span class="block truncate font-semibold">{{ name }}</span>
        <small class="text-xs text-slate-400">
          {{ $t('stepCount', stepCount) }}
        </small>
      </span>
      <span aria-hidden="true" class="ml-auto text-lg text-slate-400">›</span>
    </NuxtLink>
    <div class="workflow-list-actions">
      <AppBadge
        variant="plain"
        class="workflow-status"
        :class="{ 'workflow-status-running': enabled }"
        :title="
          enabled && !manualTrigger && !subworkflow
            ? $t('listeningForTriggerEvents')
            : undefined
        "
      >
        {{ status }}
      </AppBadge>
      <AppButton
        variant="plain"
        v-if="enabled && manualTrigger"
        type="button"
        class="workflow-button workflow-button-accent"
        :aria-label="$t('runValueNow', [name])"
        :disabled="!!busy"
        @click="emit('run')"
      >
        {{ $t('runNow') }}
      </AppButton>
      <AppButton
        variant="plain"
        v-if="published"
        type="button"
        class="workflow-button"
        :aria-label="`${enabled ? $t('stop') : $t('start')} ${name}`"
        :disabled="!!busy"
        @click="emit('toggle')"
      >
        {{ enabled ? $t('stop') : $t('start') }}
      </AppButton>
      <AppButton
        variant="plain"
        type="button"
        class="workflow-button workflow-button-danger"
        :aria-label="$t('deleteValue', [name])"
        :disabled="!!busy"
        @click="emit('remove')"
      >
        {{ $t('delete') }}
      </AppButton>
    </div>
  </article>
</template>
