<script setup lang="ts">
import {
  formKinds, hasFormChoices, isFormLayout, type FormDesign, type FormField, type PublishedForm,
} from '~/utils/forms';
import { apiErrorMessage } from '~/utils/errorHelp';

const model = defineModel<string>({ default: '' });
const { forms, refresh, update } = useWorkflowForms();
const { t } = useI18n();
const editing = ref<FormDesign>();
const existing = ref<PublishedForm>();
const busy = ref(false);
const error = ref('');
const view = ref<'design' | 'preview'>('design');
const paneId = useId();
const previewAnswers = ref<Record<string, unknown>>({});
const kind = ref<FormField['kind']>('text');
const selectedForm = computed(() => forms.value.find((form) => form.id === model.value));
const options = computed(() => forms.value.map((form) => ({
  value: form.id,
  label: form.published?.title || `${form.draft.title} · ${t('forms.unpublished')}`,
})));
const kinds = computed(() => formKinds.map((value) => ({ value, label: t(`forms.kind.${value}`) })));

async function perform(action: () => Promise<void>) {
  busy.value = true;
  error.value = '';
  try {
    await action();
  } catch (problem) {
    error.value = apiErrorMessage(problem, t('forms.requestFailed'));
  } finally {
    busy.value = false;
  }
}
onMounted(() => perform(refresh));

function open(form?: PublishedForm) {
  existing.value = form;
  editing.value = form ? JSON.parse(JSON.stringify(form.draft)) : {
    title: '', description: '', access: 'link', fields: [],
  };
  view.value = 'design';
  previewAnswers.value = {};
}

function addField() {
  const id = crypto.getRandomValues(new Uint32Array(2));
  editing.value?.fields.push({
    key: `field_${id[0]!.toString(16)}${id[1]!.toString(16)}`,
    kind: kind.value, label: kind.value === 'divider' ? '' : t(`forms.kind.${kind.value}`),
    help: '', required: false, options: hasFormChoices({ kind: kind.value }) ? [t('forms.firstChoice')] : [],
  });
}

function moveField(index: number, offset: number) {
  const fields = editing.value!.fields;
  const [field] = fields.splice(index, 1);
  fields.splice(index + offset, 0, field!);
}

async function publishForm(form: PublishedForm) {
  const published = await $fetch<PublishedForm>(`/api/forms/${form.id}/publish`, {
    method: 'POST', body: { revision: form.revision },
  });
  update(published);
  existing.value = published;
}

function publishSelected() {
  const form = selectedForm.value;
  if (form) void perform(() => publishForm(form));
}

function save(publish: boolean) {
  if (!editing.value) return;
  void perform(async () => {
    const draft = {
      ...editing.value!,
      fields: editing.value!.fields.map((field) => ({
        ...field, options: field.options.map((option) => option.trim()).filter(Boolean),
      })),
    };
    const current = existing.value;
    const saved = current
      ? await $fetch<PublishedForm>(`/api/forms/${current.id}`, {
        method: 'PUT', body: { draft, revision: current.revision },
      })
      : await $fetch<PublishedForm>('/api/forms', { method: 'POST', body: draft });
    update(saved);
    existing.value = saved;
    model.value = saved.id;
    if (publish) await publishForm(saved);
    editing.value = undefined;
  });
}

function unpublish() {
  if (!existing.value) return;
  const current = existing.value;
  void perform(async () => {
    const form = await $fetch<PublishedForm>(`/api/forms/${current.id}/unpublish`, {
      method: 'POST', body: { revision: current.revision },
    });
    update(form);
    existing.value = form;
    editing.value = undefined;
  });
}
</script>

<template>
  <section class="form-designer space-y-3">
    <div class="field-label">
      {{ $t('forms.form') }}
      <AppSelect
        v-model="model"
        :options="options"
        :label="$t('forms.form')"
        :placeholder="$t('forms.choose')"
        :disabled="busy || !!editing"
      />
    </div>
    <p v-if="selectedForm && !selectedForm.published && !busy" class="text-sm text-slate-400">{{ $t('forms.savedDraftHint') }}</p>
    <div v-if="!editing" class="flex flex-wrap gap-2">
      <AppButton type="button" class="workflow-button" :disabled="busy" @click="open()">{{ $t('forms.create') }}</AppButton>
      <AppButton v-if="selectedForm" type="button" class="workflow-button" :disabled="busy" @click="open(selectedForm)">
        {{ $t('forms.edit') }}
      </AppButton>
      <AppButton
        v-if="selectedForm && !selectedForm.published"
        type="button"
        class="workflow-button workflow-button-accent"
        :disabled="busy"
        @click="publishSelected"
      >{{ $t('forms.publish') }}</AppButton>
    </div>
    <fieldset v-else class="space-y-4 rounded-lg border border-slate-700/60 p-4" :disabled="busy">
      <h3 class="font-semibold">{{ $t('forms.designer') }}</h3>
      <div class="form-view-switch flex flex-wrap gap-2" role="group" :aria-label="$t('forms.designer')">
        <AppButton
          v-for="option in ['design', 'preview'] as const"
          :key="option"
          type="button"
          class="workflow-button"
          :aria-pressed="view === option"
          :aria-controls="`${paneId}-${option}`"
          @click="view = option"
        >{{ $t(`forms.${option}`) }}</AppButton>
      </div>
      <div class="form-panes" :data-view="view">
        <section
          :id="`${paneId}-design`"
          :aria-label="$t('forms.design')"
          tabindex="0"
          class="form-design-pane min-w-0 space-y-4"
        >
          <AppInput :label="$t('forms.title')" v-model="editing.title" maxlength="100" />
          <label class="field-label">
            {{ $t('forms.description') }}
            <AppTextarea v-model="editing.description" rows="2" maxlength="1500" />
          </label>
          <div class="field-label">
            {{ $t('forms.access') }}
            <AppSelect
              :label="$t('forms.access')"
              :model-value="editing.access"
              :options="[
                { value: 'link', label: $t('forms.accessLink') },
                { value: 'admin', label: $t('forms.accessAdmin') },
              ]"
              @update:model-value="editing.access = $event as FormDesign['access']"
            />
          </div>
          <div v-for="(field, index) in editing.fields" :key="field.key" class="space-y-3 rounded-lg border border-slate-700/60 p-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <h4 class="text-sm font-semibold">{{ $t(`forms.kind.${field.kind}`) }}</h4>
              <div class="flex flex-wrap gap-2">
                <AppButton type="button" class="workflow-button" :disabled="index === 0" @click="moveField(index, -1)">{{ $t('forms.moveUp') }}</AppButton>
                <AppButton type="button" class="workflow-button" :disabled="index === editing.fields.length - 1" @click="moveField(index, 1)">{{ $t('forms.moveDown') }}</AppButton>
                <AppButton type="button" class="workflow-button" @click="editing.fields.splice(index, 1)">{{ $t('forms.remove') }}</AppButton>
              </div>
            </div>
            <AppInput v-if="field.kind !== 'divider'" :label="$t('forms.label')" v-model="field.label" maxlength="100" />
            <AppInput v-if="!isFormLayout(field) || field.kind === 'paragraph'" :label="$t('forms.help')" v-model="field.help" maxlength="1000" />
            <template v-if="!isFormLayout(field)">
              <p class="text-xs text-slate-400">{{ $t('forms.outputKey') }} <code>{{ field.key }}</code></p>
              <label class="flex items-center gap-2 text-sm">
                <AppCheckbox v-model="field.required" />
                {{ $t('forms.required') }}
              </label>
            </template>
            <label v-if="hasFormChoices(field)" class="field-label">
              {{ $t('forms.options') }}
              <AppTextarea
                :model-value="field.options.join('\n')"
                rows="3"
                @update:model-value="field.options = ($event ?? '').split('\n')"
              />
            </label>
          </div>
          <div class="flex flex-wrap items-end gap-2">
            <div class="field-label grow">
              {{ $t('forms.fieldType') }}
              <AppSelect :label="$t('forms.fieldType')" v-model="kind" :options="kinds" />
            </div>
            <AppButton type="button" class="workflow-button" :disabled="editing.fields.length >= 30" @click="addField">{{ $t('forms.addField') }}</AppButton>
          </div>
        </section>
        <section
          :id="`${paneId}-preview`"
          :aria-label="$t('forms.preview')"
          tabindex="0"
          class="form-preview-pane min-w-0 space-y-5"
        >
          <h4 class="form-preview-heading text-sm font-semibold text-slate-400">{{ $t('forms.preview') }}</h4>
          <h5 class="text-xl font-semibold">{{ editing.title }}</h5>
          <p v-if="editing.description" class="whitespace-pre-wrap text-sm">{{ editing.description }}</p>
          <RespondentFields :design="editing" v-model="previewAnswers" />
        </section>
      </div>
      <div class="flex flex-wrap gap-2">
        <AppButton type="button" class="workflow-button" :disabled="!editing.title.trim()" @click="save(false)">{{ $t('forms.saveDraft') }}</AppButton>
        <AppButton
          type="button"
          class="workflow-button workflow-button-accent"
          :disabled="!editing.title.trim() || !editing.fields.some((field) => !isFormLayout(field))"
          @click="save(true)"
        >{{ $t('forms.publish') }}</AppButton>
        <AppButton v-if="existing?.published" type="button" class="workflow-button workflow-button-danger" @click="unpublish">{{ $t('forms.revoke') }}</AppButton>
        <AppButton type="button" class="workflow-button" @click="editing = undefined">{{ $t('close') }}</AppButton>
      </div>
    </fieldset>
    <p v-if="error" role="alert" class="text-sm text-rose-300">{{ error }}</p>
  </section>
</template>

<style scoped>
.form-designer {
  container: form-designer / inline-size;
}
.form-view-switch button[aria-pressed='true'] {
  border-color: var(--color-emerald-300);
}
.form-panes[data-view='preview'] .form-design-pane,
.form-panes[data-view='design'] .form-preview-pane,
.form-preview-heading {
  display: none;
}
@container form-designer (min-width: 42rem) {
  .form-view-switch {
    display: none;
  }
  .form-panes {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    align-items: start;
    gap: 1.25rem;
  }
  .form-panes[data-view] :is(.form-design-pane, .form-preview-pane),
  .form-preview-heading {
    display: block;
  }
  .form-design-pane,
  .form-preview-pane {
    max-block-size: min(45dvh, 32rem);
    overflow: auto;
    overscroll-behavior: contain;
    scrollbar-width: thin;
  }
  .form-design-pane {
    padding-inline-end: 0.5rem;
  }
  .form-preview-pane {
    border: 1px solid var(--color-slate-700);
    border-radius: 0.5rem;
    padding: 1rem;
  }
}
</style>
