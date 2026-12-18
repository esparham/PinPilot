<script setup lang="ts">
const {
  draft, current, busy, start, workflows, workflowSearch,
  visibleWorkflows, workflowLocation, workflowStatus, runManual, toggleWorkflow, removeWorkflow
} = useWorkflowEditorContext()
</script>

<template>
  <template v-if="!draft || !current">
    <header class="flex flex-wrap items-center justify-between gap-4 py-2">
      <AppText variant="plain" as="h2" class="text-3xl font-semibold tracking-tight text-white">{{ $t('workflows') }}</AppText>
      <div class="flex flex-wrap items-center gap-2">
        <NuxtLink to="/starter-projects" class="workflow-button">{{ $t('starterProjects') }}</NuxtLink>
        <AppButton variant="plain" type="button" class="workflow-primary" :disabled="!!busy" @click="start">{{ $t('newWorkflow') }}</AppButton>
      </div>
    </header>
    <div v-if="workflows.length" class="workflow-list">
      <div class="workflow-list-filter">
        <AppInput v-model="workflowSearch" type="search" class="field-control max-w-sm"
          :aria-label="$t('searchWorkflows')" :placeholder="$t('searchWorkflows')" />
      </div>
      <AppText variant="plain" v-if="!visibleWorkflows.length" class="px-5 py-8 text-sm text-slate-400" role="status">{{ $t('noMatchingWorkflows') }}</AppText>
      <article v-for="item in visibleWorkflows" :key="item.id" class="workflow-list-row">
        <NuxtLink class="workflow-list-open" :to="workflowLocation(item.id)">
          <span aria-hidden="true" class="workflow-list-icon">⇄</span>
          <span class="min-w-0">
            <span class="block truncate font-semibold">{{ item.draft.name }}</span>
            <small class="text-xs text-slate-400">{{ $t('stepCount', item.draft.steps.length) }}</small>
          </span>
          <span aria-hidden="true" class="ml-auto text-lg text-slate-400">›</span>
        </NuxtLink>
        <div class="workflow-list-actions">
          <AppBadge variant="plain" class="workflow-status" :class="{ 'workflow-status-running': item.enabled }" :title="item.enabled && !item.manual_trigger ? $t('listeningForTriggerEvents') : undefined">{{ workflowStatus(item) }}</AppBadge>
          <AppButton variant="plain" v-if="item.enabled && item.manual_trigger" type="button" class="workflow-button workflow-button-accent"
            :aria-label="$t('runValueNow', [item.draft.name])" :disabled="!!busy" @click="runManual(item)">{{ $t('runNow') }}</AppButton>
          <AppButton variant="plain" v-if="item.published_revision" type="button" class="workflow-button"
            :aria-label="`${item.enabled ? $t('stop') : $t('start')} ${item.draft.name}`" :disabled="!!busy" @click="toggleWorkflow(item)">{{ item.enabled ? $t('stop') : $t('start') }}</AppButton>
          <AppButton variant="plain" type="button" class="workflow-button workflow-button-danger" :aria-label="$t('deleteValue', [item.draft.name])"
            :disabled="!!busy" @click="removeWorkflow(item)">{{ $t('delete') }}</AppButton>
        </div>
      </article>
    </div>
    <AppCard variant="plain" as="div" v-else-if="!busy" class="panel py-10 text-center">
      <AppText variant="plain" class="text-sm text-slate-300">{{ $t('chooseATriggerAndWhatShouldHappen') }}</AppText>
    </AppCard>
  </template>
</template>
