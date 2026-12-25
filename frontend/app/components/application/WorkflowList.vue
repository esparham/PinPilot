<script setup lang="ts">
const {
  draft,
  current,
  busy,
  start,
  workflows,
  workflowSearch,
  visibleWorkflows,
  workflowLocation,
  workflowStatus,
  runManual,
  toggleWorkflow,
  removeWorkflow,
} = useWorkflowEditorContext();
</script>

<template>
  <template v-if="!draft || !current">
    <header class="flex flex-wrap items-center justify-between gap-4 py-2">
      <AppText
        variant="plain"
        as="h2"
        class="text-3xl font-semibold tracking-tight text-white"
      >
        {{ $t('workflows') }}
      </AppText>
      <div class="flex flex-wrap items-center gap-2">
        <NuxtLink to="/starter-projects" class="workflow-button">
          {{ $t('starterProjects') }}
        </NuxtLink>
        <AppButton
          variant="plain"
          type="button"
          class="workflow-primary"
          :disabled="!!busy"
          @click="start"
        >
          {{ $t('newWorkflow') }}
        </AppButton>
      </div>
    </header>
    <div v-if="workflows.length" class="workflow-list">
      <div class="workflow-list-filter">
        <AppInput
          v-model="workflowSearch"
          type="search"
          class="field-control max-w-sm"
          :aria-label="$t('searchWorkflows')"
          :placeholder="$t('searchWorkflows')"
        />
      </div>
      <AppText
        variant="plain"
        v-if="!visibleWorkflows.length"
        class="px-5 py-8 text-sm text-slate-400"
        role="status"
      >
        {{ $t('noMatchingWorkflows') }}
      </AppText>
      <WorkflowListRow
        v-for="item in visibleWorkflows"
        :key="item.id"
        :name="item.draft.name"
        :step-count="item.draft.steps.length"
        :enabled="item.enabled"
        :manual-trigger="item.manual_trigger"
        :subworkflow="!!item.subworkflow"
        :published="!!item.published_revision"
        :location="workflowLocation(item.id)"
        :status="workflowStatus(item)"
        :busy="!!busy"
        @run="runManual(item)"
        @toggle="toggleWorkflow(item)"
        @remove="removeWorkflow(item)"
      />
    </div>
    <AppCard
      variant="plain"
      as="div"
      v-else-if="!busy"
      class="panel py-10 text-center"
    >
      <AppText variant="plain" class="text-sm text-slate-300">
        {{ $t('chooseATriggerAndWhatShouldHappen') }}
      </AppText>
    </AppCard>
  </template>
</template>
