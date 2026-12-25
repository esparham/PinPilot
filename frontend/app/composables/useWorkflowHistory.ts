import type {
  Workflow,
  WorkflowDraft,
  WorkflowRun,
  WorkflowStep,
} from '~/utils/workflow';
import type {
  WorkflowStage,
  WorkflowReplay,
  WorkflowRevision,
} from '~/types/workflowEditor';

import type { Ref } from 'vue';

interface Options {
  current: Ref<Workflow | null>;
  draft: Ref<WorkflowDraft | null>;
  stage: Ref<WorkflowStage>;
  history: Ref<WorkflowRun[]>;
  revisions: Ref<WorkflowRevision[]>;
  selectedRun: Ref<WorkflowRun | null>;
  replay: Ref<WorkflowReplay | undefined>;
  replayResult: Ref<WorkflowRun | undefined>;
  stepMap: Ref<Map<string, WorkflowStep>>;
  trigger: Ref<WorkflowStep | undefined>;
  ancestors: (step: WorkflowStep | undefined) => WorkflowStep[];
  requestWork: (label: string, handler: () => Promise<void>) => Promise<void>;
  upsert: (workflow: Workflow) => void;
  review: () => void;
  announce: (message: string, failed?: boolean) => void;
}

export function useWorkflowHistory({
  current,
  draft,
  stage,
  history,
  revisions,
  selectedRun,
  replay,
  replayResult,
  stepMap,
  trigger,
  ancestors,
  requestWork,
  upsert,
  review,
  announce,
}: Options) {
  const { t } = useI18n();
  const { ask } = useAppConfirm();

  async function showHistory() {
    if (!current.value) return;
    const id = current.value.id;
    stage.value = 'runs';
    await requestWork(t('loadingRuns'), async () => {
      const [runs, published] = await Promise.all([
        $fetch<WorkflowRun[]>(`/api/workflows/${id}/runs`),
        $fetch<{ revision: number; published_at: number }[]>(
          `/api/workflows/${id}/revisions`,
        ),
      ]);
      history.value = runs;
      revisions.value = published;
      selectedRun.value =
        history.value.find((item) => item.id === selectedRun.value?.id) ??
        history.value[0] ??
        null;
    });
  }
  function prepareReplay(id: string) {
    const attempt = selectedRun.value;
    const node = stepMap.value.get(id);
    if (!attempt || !node) return;
    const originalTrigger = attempt.trigger_id || trigger.value?.id || '';
    const sample = attempt.steps[originalTrigger]?.output?.payload || {};
    const fixtures = Object.fromEntries(
      Object.entries(attempt.steps).flatMap(([key, result]) =>
        result.output && key !== originalTrigger ? [[key, result.output]] : [],
      ),
    );
    replayResult.value = undefined;
    replay.value = {
      id,
      sample: JSON.stringify(sample, null, 2),
      inputs: JSON.stringify(attempt.steps[id]?.inputs || node.inputs, null, 2),
      fixtures: JSON.stringify(fixtures, null, 2),
    };
  }
  watch(selectedRun, () => {
    replay.value = undefined;
    replayResult.value = undefined;
  });

  async function replayStep() {
    if (!draft.value || !replay.value) return;
    const original = replay.value;
    const testDraft: WorkflowDraft = JSON.parse(JSON.stringify(draft.value));
    await requestWork(t('running'), async () => {
      const node = testDraft.steps.find((step) => step.id === original.id);
      if (!node) return;
      node.inputs = JSON.parse(original.inputs);
      testDraft.pins = {};
      const mode =
        node.kind === 'foreach' ||
        node.kind === 'merge' ||
        ancestors(node).some((parent) => parent.kind === 'foreach')
          ? 'through'
          : 'step';
      replayResult.value = await $fetch<WorkflowRun>('/api/workflows/test', {
        method: 'POST',
        body: {
          draft: testDraft,
          mode,
          step_id: node.id,
          sample: JSON.parse(original.sample),
          previous: JSON.parse(original.fixtures),
          replay: true,
        },
      });
    });
  }

  async function restoreRevision(revision: number) {
    const original = current.value;
    if (
      !original ||
      !(await ask({
        title: t('restoreRevision'),
        description: t('restoreRevisionPrompt', [revision]),
        action: t('restoreRevision'),
      }))
    )
      return;
    await requestWork(t('restoreRevision'), async () => {
      const row = await $fetch<Workflow>(
        `/api/workflows/${original.id}/revisions/${revision}/restore`,
        {
          method: 'POST',
          body: { revision: original.revision },
        },
      );
      current.value = row;
      upsert(row);
      review();
      announce(t('revisionRestored'));
    });
  }

  return { showHistory, prepareReplay, replayStep, restoreRevision };
}
