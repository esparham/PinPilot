<script setup lang="ts">
const {
  draft, current, stage, busy, review, showHistory,
  history, selectedRun, runOptions, stepMap, label, runStatusLabel,
  prepareReplay, replay, replayStep, replayResult, revisions, locale,
  restoreRevision, stageHeading
} = useWorkflowEditorContext()
</script>

<template>
  <template v-if="draft && current">
    <AppCard variant="plain" as="div" v-if="stage === 'runs'" class="panel mx-auto max-w-3xl min-w-0 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <AppText variant="plain" as="h2" ref="stageHeading" tabindex="-1" class="text-xl font-semibold text-white focus:outline-none">{{ $t('runHistory') }}</AppText>
        <div class="flex flex-wrap gap-2">
          <AppButton variant="plain" type="button" class="workflow-button" :disabled="!!busy" @click="review">{{ $t('reviewWorkflow') }}</AppButton>
          <AppButton variant="plain" type="button" class="workflow-button" :disabled="!!busy" @click="showHistory">{{ $t('refresh') }}</AppButton>
        </div>
      </div>
      <AppText variant="plain" v-if="!history.length" class="text-sm text-slate-400">{{ $t('publishedRunsWillAppearHere') }}</AppText>
      <div v-else class="field-label">{{ $t('run') }}
        <AppSelect :label="$t('run')" :model-value="selectedRun?.id || ''" :options="runOptions"
          @update:model-value="selectedRun = history.find(item => item.id === $event) || null" />
      </div>
      <div v-if="selectedRun" class="space-y-2">
        <AppText variant="plain" class="text-xs text-slate-400">{{ $t('revision') }} {{ selectedRun.revision }} · {{ selectedRun.duration_ms }} ms</AppText>
        <details v-for="[id, item] in Object.entries(selectedRun.steps)" :key="id" class="workflow-detail">
          <summary>{{ item.name || (stepMap.get(id) ? label(stepMap.get(id)!) : id) }} · {{ runStatusLabel(item.status) }}<span v-if="item.duration_ms !== undefined"> · {{ item.duration_ms }} ms</span></summary>
          <AppText variant="plain" v-if="item.error" class="mt-2 text-xs text-rose-300">{{ item.error }}</AppText>
          <pre v-if="item.script_output" class="mt-2 max-h-48 overflow-auto whitespace-pre-wrap text-xs" :aria-label="$t('scriptOutput')">{{ item.script_output }}</pre>
          <pre v-if="item.inputs || item.output" class="mt-2 max-h-64 overflow-auto whitespace-pre-wrap break-all text-xs">{{ JSON.stringify({ inputs: item.inputs, output: item.output }, null, 2) }}</pre>
          <AppButton variant="plain" v-if="item.status === 'failed' && stepMap.has(id)" type="button" class="workflow-secondary mt-2" :disabled="!!busy" @click="prepareReplay(id)">{{ $t('replayInDraft') }}</AppButton>
        </details>
      </div>
      <section v-if="replay" class="space-y-3 rounded-lg border border-white/10 p-3">
        <AppText variant="plain" as="h3" class="font-semibold">{{ $t('replayInDraft') }}</AppText>
        <AppText variant="plain" class="text-xs text-slate-400">{{ $t('replayDescription') }}</AppText>
        <AppText variant="plain" as="label" class="field-label">{{ $t('replayInputs') }}<AppTextarea v-model="replay.inputs" rows="4" class="field-control font-mono"></AppTextarea></AppText>
        <AppText variant="plain" as="label" class="field-label">{{ $t('replaySample') }}<AppTextarea v-model="replay.sample" rows="3" class="field-control font-mono"></AppTextarea></AppText>
        <AppText variant="plain" as="label" class="field-label">{{ $t('replayFixtures') }}<AppTextarea v-model="replay.fixtures" rows="4" class="field-control font-mono"></AppTextarea></AppText>
        <AppButton variant="plain" type="button" class="workflow-secondary" :disabled="!!busy" @click="replayStep">{{ $t('runReplay') }}</AppButton>
        <pre v-if="replayResult" class="max-h-64 overflow-auto whitespace-pre-wrap text-xs">{{ JSON.stringify(replayResult.steps[replay.id] || replayResult.steps, null, 2) }}</pre>
      </section>
      <details v-if="revisions.length" class="workflow-detail">
        <summary>{{ $t('publishedRevisions') }}</summary>
        <ul class="mt-2 space-y-2">
          <li v-for="item in revisions" :key="item.revision" class="flex flex-wrap items-center justify-between gap-2 text-sm">
            <span>{{ $t('revision') }} {{ item.revision }}<template v-if="item.published_at"> · {{ new Date(item.published_at * 1000).toLocaleString(locale) }}</template></span>
            <AppButton variant="plain" v-if="item.revision !== current.published_revision" type="button" class="workflow-secondary" :disabled="!!busy" @click="restoreRevision(item.revision)">{{ $t('restoreRevision') }}</AppButton>
            <span v-else class="text-xs text-slate-400">{{ $t('published') }}</span>
          </li>
        </ul>
      </details>
    </AppCard>
  </template>
</template>
