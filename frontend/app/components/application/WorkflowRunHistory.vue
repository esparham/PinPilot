<script setup lang="ts">
const {
  draft,
  current,
  stage,
  busy,
  review,
  showHistory,
  history,
  selectedRun,
  runOptions,
  stepMap,
  label,
  runStatusLabel,
  prepareReplay,
  replay,
  replayStep,
  replayResult,
  revisions,
  locale,
  restoreRevision,
  stageHeading,
} = useWorkflowEditorContext();
</script>

<template>
  <template v-if="draft && current">
    <AppCard
      variant="plain"
      as="div"
      v-if="stage === 'runs'"
      class="panel mx-auto max-w-3xl min-w-0 space-y-4"
    >
      <div class="flex flex-wrap items-center justify-between gap-3">
        <AppText
          variant="plain"
          as="h2"
          ref="stageHeading"
          tabindex="-1"
          class="text-xl font-semibold text-white focus:outline-none"
        >
          {{ $t('runHistory') }}
        </AppText>
        <div class="flex flex-wrap gap-2">
          <AppButton
            variant="plain"
            type="button"
            class="workflow-button"
            :disabled="!!busy"
            @click="review"
          >
            {{ $t('reviewWorkflow') }}
          </AppButton>
          <AppButton
            variant="plain"
            type="button"
            class="workflow-button"
            :disabled="!!busy"
            @click="showHistory"
          >
            {{ $t('refresh') }}
          </AppButton>
        </div>
      </div>
      <AppText
        variant="plain"
        v-if="!history.length"
        class="text-sm text-slate-400"
      >
        {{ $t('publishedRunsWillAppearHere') }}
      </AppText>
      <div v-else class="field-label">
        {{ $t('run') }}
        <AppSelect
          :label="$t('run')"
          :model-value="selectedRun?.id || ''"
          :options="runOptions"
          @update:model-value="
            selectedRun = history.find((item) => item.id === $event) || null
          "
        />
      </div>
      <div v-if="selectedRun" class="space-y-2">
        <AppText variant="plain" class="text-xs text-slate-400">
          {{ $t('revision') }} {{ selectedRun.revision }}
          <template v-if="selectedRun.duration_ms !== undefined">
            · {{ selectedRun.duration_ms }} ms
          </template>
        </AppText>
        <WorkflowRunResults :key="selectedRun.id" :steps="selectedRun.steps" />
        <WorkflowStepRunDetails
          v-for="[id, item] in Object.entries(selectedRun.steps)"
          :key="id"
          :item="item"
          :name="item.name || (stepMap.get(id) ? label(stepMap.get(id)!) : id)"
          :status="runStatusLabel(item.status)"
          :can-replay="stepMap.has(id) && item.status !== 'waiting'"
          :busy="!!busy"
          @replay="prepareReplay(id)"
        />
      </div>
      <section
        v-if="replay"
        class="space-y-3 rounded-lg border border-white/10 p-3"
      >
        <AppText variant="plain" as="h3" class="font-semibold">
          {{ $t('replayInDraft') }}
        </AppText>
        <AppText variant="plain" class="text-xs text-slate-400">
          {{ $t('replayDescription') }}
        </AppText>
        <AppText variant="plain" as="label" class="field-label">
          {{ $t('replayInputs') }}
          <AppTextarea
            v-model="replay.inputs"
            rows="4"
            class="field-control font-mono"
          ></AppTextarea>
        </AppText>
        <AppText variant="plain" as="label" class="field-label">
          {{ $t('replaySample') }}
          <AppTextarea
            v-model="replay.sample"
            rows="3"
            class="field-control font-mono"
          ></AppTextarea>
        </AppText>
        <AppText variant="plain" as="label" class="field-label">
          {{ $t('replayFixtures') }}
          <AppTextarea
            v-model="replay.fixtures"
            rows="4"
            class="field-control font-mono"
          ></AppTextarea>
        </AppText>
        <AppButton
          variant="plain"
          type="button"
          class="workflow-secondary"
          :disabled="!!busy"
          @click="replayStep"
        >
          {{ $t('runReplay') }}
        </AppButton>
        <pre
          v-if="replayResult"
          class="max-h-64 overflow-auto whitespace-pre-wrap text-xs"
          >{{
            JSON.stringify(
              replayResult.steps[replay.id] || replayResult.steps,
              null,
              2,
            )
          }}</pre>
      </section>
      <details v-if="revisions.length" class="workflow-detail">
        <summary>{{ $t('publishedRevisions') }}</summary>
        <ul class="mt-2 space-y-2">
          <WorkflowRevisionRow
            v-for="item in revisions"
            :key="item.revision"
            :revision="item.revision"
            :published-at="item.published_at"
            :current="item.revision === current.published_revision"
            :locale="locale"
            :busy="!!busy"
            @restore="restoreRevision(item.revision)"
          />
        </ul>
      </details>
    </AppCard>
  </template>
</template>
