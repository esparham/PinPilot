<script setup lang="ts">
import { AppModal } from '#components';
import type { SourceBuilderProps } from '../../types/sourceBuilder';

const props = defineProps<SourceBuilderProps>();
const emit = defineEmits<{
  close: [];
  saved: [deviceId: string];
  settingsPending: [boolean];
  input: [name: string, value: unknown];
  run: [];
}>();
const {
  requestClose,
  hasScriptEditor,
  isHttp,
  httpSteps,
  step,
  canAdvance,
  advanceHint,
  message,
  messageLevel,
  previewError,
  options,
  fieldByName,
  actionBinding,
  actionText,
  textInput,
  workflowOnly,
  setHttpCredential,
  savedRequestValue,
  bodyFormat,
  workflowBodyFormat,
  bodyText,
  setBody,
  name,
  duplicateName,
  canTest,
  previewLoading,
  testRequest,
  preview,
  dirty,
  canSave,
  busy,
  testWorkflowRequest,
  fields,
  mappedPaths,
  addFieldFromTree,
  livePorts,
  fieldErrors,
  transformPorts,
  transformPending,
  invalidTransformNames,
  publishedPorts,
  portPreview,
  publishedCount,
  reviewRequestValue,
  pinCount,
  pins,
  fixedPins,
  validPanel,
  hasSetupFields,
  schema,
  isAi,
  actionPrompt,
  runtimeStatus,
  otherActionFields,
  testSource,
  genericPreview,
  genericPorts,
  portType,
  declaredOutputs,
  previousStep,
  isLastStep,
  nextStep,
  nextLabel,
  configurationForm,
  save,
} = useSourceBuilder(props, {
  close: () => emit('close'),
  saved: (id) => emit('saved', id),
  settingsPending: (pending) => emit('settingsPending', pending),
  input: (name, value) => emit('input', name, value),
  run: () => emit('run'),
});
defineExpose({ save, canSave, saving: busy });
</script>

<template>
  <component
    :is="embedded ? 'fieldset' : AppModal"
    :disabled="embedded ? disabled : undefined"
    :aria-labelledby="embedded ? undefined : 'source-builder-title'"
    :dismiss-on-backdrop="embedded ? undefined : true"
    @dismiss="requestClose"
    class="@container/source min-w-0"
    :class="
      embedded
        ? 'space-y-4'
        : [
            'flex w-full flex-col overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl',
            hasScriptEditor
              ? 'h-[calc(100dvh-1.5rem)] max-w-[96rem]'
              : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-5xl',
          ]
    "
  >
    <header
      v-if="!embedded"
      class="flex shrink-0 items-start justify-between gap-4 border-b border-white/[.08] p-4 sm:p-5"
    >
      <div class="min-w-0">
        <AppText variant="plain" class="eyebrow">
          {{
            $t(
              workflowSource
                ? 'createSourceForWorkflow'
                : device
                  ? 'editDataSource'
                  : 'newDataSource',
            )
          }}
        </AppText>
        <AppText
          variant="plain"
          as="h2"
          id="source-builder-title"
          data-modal-focus
          tabindex="-1"
          class="mt-1 break-words text-xl font-semibold focus:outline-none"
        >
          {{ kindName }}
        </AppText>
        <AppText
          variant="plain"
          class="mt-1 max-w-2xl text-xs leading-relaxed text-slate-400"
        >
          {{ kindDescription }}
        </AppText>
      </div>
      <div class="flex shrink-0 items-center gap-2">
        <AppButton
          variant="plain"
          class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5"
          :aria-label="$t('close')"
          @click="requestClose"
        >
          ×
        </AppButton>
      </div>
    </header>

    <!-- HTTP: the three-step flow, because it has three real concerns -->
    <div
      v-if="isHttp && !sharedSource"
      class="flex shrink-0 flex-wrap items-center gap-1 border-b border-white/[.08]"
      :class="embedded ? 'pb-3' : 'px-3 py-3 sm:px-5'"
    >
      <SourceBuilderStepButton
        v-for="item in httpSteps"
        :key="item.id"
        :id="item.id"
        :label="item.label"
        :active="step === item.id"
        :disabled="item.id > step && !canAdvance"
        :title="item.id > step && !canAdvance ? advanceHint : item.hint"
        @select="step = item.id"
      />
    </div>

    <div
      class="min-h-0 min-w-0 space-y-5"
      :class="{
        'flex-1 overflow-y-auto overscroll-contain p-3 sm:p-5': !embedded,
      }"
    >
      <ErrorNotice v-if="message && messageLevel !== 'ok'" :message="message" />
      <AppText
        variant="plain"
        v-else-if="message"
        class="rounded-xl border px-4 py-3 text-xs"
        :class="
          messageLevel === 'ok'
            ? 'border-emerald-300/20 bg-emerald-300/[.05] text-emerald-200'
            : 'border-rose-400/20 bg-rose-400/[.05] text-rose-200'
        "
      >
        {{ message }}
      </AppText>
      <ErrorNotice
        v-if="previewError && !hasScriptEditor"
        :message="previewError"
      />

      <!-- ================= HTTP flow ================= -->
      <template v-if="isHttp">
        <div v-if="step === 1" class="space-y-4">
          <HttpRequestLayout
            v-model:method="options.method"
            v-model:auth="options.auth_type"
            :hide-authentication="sharedSource"
          >
            <template v-if="!sharedSource" #source>
              <div class="grid gap-1.5">
                <AppText
                  variant="plain"
                  as="label"
                  class="field-label"
                  for="src-name"
                >
                  {{ $t('sourceName') }}
                </AppText>
                <AppInput
                  variant="plain"
                  id="src-name"
                  v-model="name"
                  maxlength="100"
                  :aria-invalid="(!busy && duplicateName) || undefined"
                  class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40"
                  :placeholder="kindName"
                />
                <span
                  v-if="!busy && duplicateName"
                  class="text-xs text-rose-300"
                >
                  {{ $t('deviceNameTaken') }}
                </span>
              </div>
            </template>
            <template v-if="fieldByName.method" #method>
              <WorkflowValue
                native
                v-bind="actionBinding(fieldByName.method)"
                @update:model-value="emit('input', 'method', $event)"
              >
                <template #fixed>
                  <div class="grid gap-1.5">
                    <span class="field-label">{{ $t('method') }}</span>
                    <AppSelect
                      :label="$t('method')"
                      :model-value="
                        actionText('method', options.method || 'GET')
                      "
                      :options="fieldByName.method.options"
                      @update:model-value="textInput('method', $event)"
                    />
                  </div>
                </template>
              </WorkflowValue>
            </template>
            <template #url>
              <WorkflowValue
                v-if="fieldByName.url"
                native
                v-bind="actionBinding(fieldByName.url)"
                @update:model-value="emit('input', 'url', $event)"
              >
                <template #fixed>
                  <div class="grid gap-1.5">
                    <AppText
                      variant="plain"
                      as="label"
                      class="field-label"
                      for="src-url"
                    >
                      {{ $t('requestUrl') }}
                    </AppText>
                    <AppInput
                      variant="plain"
                      id="src-url"
                      :value="actionText('url', options.url || '')"
                      class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200"
                      placeholder="https://api.example.com/data"
                      @input="
                        textInput(
                          'url',
                          ($event.target as HTMLInputElement).value,
                        )
                      "
                    />
                  </div>
                </template>
              </WorkflowValue>
              <div v-else-if="!sharedSource" class="grid gap-1.5">
                <AppText
                  variant="plain"
                  as="label"
                  class="field-label"
                  for="src-url"
                >
                  {{ $t('requestUrl') }}
                </AppText>
                <AppInput
                  variant="plain"
                  id="src-url"
                  v-model="options.url"
                  class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 font-mono text-xs text-slate-200 outline-none focus:border-emerald-300/40"
                  placeholder="https://api.example.com/data"
                />
                <AppText
                  variant="plain"
                  v-if="workflowOnly"
                  class="text-xs text-slate-400"
                >
                  {{ $t('workflowRequestUrlHint') }}
                </AppText>
              </div>
            </template>
            <template #credentials>
              <CredentialPicker
                v-if="
                  !sharedSource &&
                  ['bearer', 'basic', 'api_key'].includes(options.auth_type)
                "
                :model-value="options.credential_id"
                :empty-label="$t('enterSecretForThisSource')"
                @update:model-value="setHttpCredential"
              />
              <div
                v-if="
                  !sharedSource &&
                  options.auth_type === 'bearer' &&
                  !options.credential_id
                "
                class="grid gap-1.5"
              >
                <AppText
                  variant="plain"
                  as="label"
                  class="field-label"
                  for="src-token"
                >
                  {{ $t('bearerToken') }}
                </AppText>
                <AppInput
                  variant="plain"
                  id="src-token"
                  v-model="options.token"
                  type="password"
                  autocomplete="off"
                  class="field-control"
                  :placeholder="$t('token')"
                />
              </div>
              <div
                v-else-if="!sharedSource && options.auth_type === 'basic'"
                class="grid grid-cols-1 gap-3 @min-[30rem]/source:grid-cols-2"
              >
                <AppText
                  variant="plain"
                  as="label"
                  class="field-label"
                  for="src-user"
                >
                  {{ $t('username') }}
                  <AppInput
                    variant="plain"
                    id="src-user"
                    v-model="options.username"
                    autocomplete="off"
                    class="field-control"
                  />
                </AppText>
                <AppText
                  variant="plain"
                  as="label"
                  v-if="!options.credential_id"
                  class="field-label"
                  for="src-password"
                >
                  {{ $t('password') }}
                  <AppInput
                    variant="plain"
                    id="src-password"
                    v-model="options.password"
                    type="password"
                    autocomplete="off"
                    class="field-control"
                  />
                </AppText>
              </div>
              <div
                v-else-if="!sharedSource && options.auth_type === 'api_key'"
                class="grid grid-cols-1 gap-3 @min-[30rem]/source:grid-cols-2"
              >
                <AppText
                  variant="plain"
                  as="label"
                  class="field-label"
                  for="src-key-name"
                >
                  {{ $t('headerName') }}
                  <AppInput
                    variant="plain"
                    id="src-key-name"
                    v-model="options.api_key_name"
                    class="field-control"
                    placeholder="X-API-Key"
                  />
                </AppText>
                <AppText
                  variant="plain"
                  as="label"
                  v-if="!options.credential_id"
                  class="field-label"
                  for="src-key-value"
                >
                  {{ $t('apiKey') }}
                  <AppInput
                    variant="plain"
                    id="src-key-value"
                    v-model="options.api_key_value"
                    type="password"
                    autocomplete="off"
                    class="field-control"
                  />
                </AppText>
              </div>
              <WorkflowValue
                v-if="
                  fieldByName.bearer_token &&
                  (bindingChoices?.length ||
                    actionInputs?.bearer_token !== undefined)
                "
                native
                v-bind="actionBinding(fieldByName.bearer_token)"
                @update:model-value="emit('input', 'bearer_token', $event)"
              />
            </template>
            <template #advanced>
              <details
                class="rounded-xl border border-white/[.08] bg-inset/10 p-3"
              >
                <summary
                  class="cursor-pointer text-xs font-medium text-slate-300"
                >
                  {{ $t('headersQueryBodyAndTimeout') }}
                </summary>
                <div
                  class="mt-3 grid grid-cols-1 items-start gap-3 @min-[36rem]/source:grid-cols-2"
                >
                  <AppText
                    variant="plain"
                    as="label"
                    v-if="!sharedSource"
                    class="field-label @min-[36rem]/source:col-span-2"
                  >
                    {{ $t('timeoutSeconds') }}
                    <AppInput
                      variant="plain"
                      v-model.number="options.timeout_seconds"
                      type="number"
                      min="1"
                      max="60"
                      class="field-control max-w-40"
                    />
                  </AppText>
                  <template v-if="fieldByName.headers">
                    <WorkflowValue
                      v-for="key in ['headers', 'query']"
                      :key="key"
                      native
                      v-bind="
                        actionBinding({
                          ...fieldByName[key],
                          default: savedRequestValue(key),
                        })
                      "
                      @update:model-value="emit('input', key, $event)"
                    />
                    <WorkflowValue
                      v-if="fieldByName.body"
                      native
                      v-bind="actionBinding(fieldByName.body)"
                      class="@min-[36rem]/source:col-span-2"
                      @update:model-value="emit('input', 'body', $event)"
                    >
                      <template #fixed>
                        <div class="space-y-2">
                          <AppText
                            variant="plain"
                            as="label"
                            class="field-label"
                          >
                            {{ $t('bodyFormat') }}
                            <AppSelect
                              :model-value="bodyFormat"
                              :options="[
                                { value: 'json', label: 'JSON' },
                                { value: 'text', label: 'Plain text' },
                              ]"
                              @update:model-value="
                                workflowBodyFormat = $event as 'json' | 'text'
                              "
                            />
                          </AppText>
                          <AppText
                            variant="plain"
                            as="label"
                            class="field-label"
                          >
                            {{ $t('requestBody') }}
                            <AppTextarea
                              variant="plain"
                              :value="bodyText()"
                              rows="3"
                              spellcheck="false"
                              class="field-control font-mono text-xs"
                              @change="
                                setBody($event.target as HTMLTextAreaElement)
                              "
                            />
                          </AppText>
                        </div>
                      </template>
                    </WorkflowValue>
                  </template>
                  <template v-else-if="!sharedSource">
                    <AppText variant="plain" as="label" class="field-label">
                      {{ $t('headersJson') }}
                      <AppTextarea
                        variant="plain"
                        v-model="options.headers_json"
                        rows="3"
                        spellcheck="false"
                        class="field-control font-mono text-xs"
                      />
                    </AppText>
                    <AppText variant="plain" as="label" class="field-label">
                      {{ $t('queryParametersJson') }}
                      <AppTextarea
                        variant="plain"
                        v-model="options.query_json"
                        rows="3"
                        spellcheck="false"
                        class="field-control font-mono text-xs"
                      />
                    </AppText>
                    <div class="space-y-2 @min-[36rem]/source:col-span-2">
                      <AppText variant="plain" as="label" class="field-label">
                        {{ $t('bodyFormat') }}
                        <AppSelect
                          :model-value="options.body_format || 'json'"
                          :options="[
                            { value: 'json', label: 'JSON' },
                            { value: 'text', label: 'Plain text' },
                          ]"
                          @change="options.body_format = $event"
                        />
                      </AppText>
                      <AppText
                        variant="plain"
                        as="label"
                        v-if="
                          options.body_format === 'text' ||
                          !['GET', 'HEAD'].includes(options.method || 'GET')
                        "
                        class="field-label"
                      >
                        {{ $t('requestBody') }}
                        <AppTextarea
                          variant="plain"
                          v-model="options.body_json"
                          rows="3"
                          spellcheck="false"
                          class="field-control font-mono text-xs"
                        />
                      </AppText>
                    </div>
                  </template>
                </div>
              </details>
            </template>
          </HttpRequestLayout>
          <div v-if="!embedded" class="flex flex-wrap items-center gap-3 pt-1">
            <AppButton
              variant="plain"
              class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40"
              :disabled="!canTest || previewLoading"
              @click="testRequest"
            >
              {{ previewLoading ? $t('calling') : $t('testRequest') }}
            </AppButton>
            <AppText
              variant="plain"
              v-if="preview && !preview.ok"
              role="status"
              class="text-xs text-rose-200"
            >
              HTTP {{ preview.status_code }}
            </AppText>
            <span class="text-[11px] text-slate-500">
              {{ $t('runsTheRealRequestSoYouCan') }}
            </span>
          </div>
          <AppButton
            variant="plain"
            v-if="embedded"
            type="button"
            class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40"
            :disabled="
              disabled ||
              !canRun ||
              !(canTest || actionInputs?.url) ||
              (device ? dirty : !canSave) ||
              busy
            "
            @click="testWorkflowRequest"
          >
            {{ $t('testRequest') }}
          </AppButton>
        </div>

        <div v-if="step === 2" class="space-y-4">
          <div v-if="!preview && embedded" class="space-y-3">
            <AppText variant="plain" class="text-xs text-slate-400">
              {{ $t('workflowMappingSample') }}
            </AppText>
            <FieldMapper v-model="fields" :samples="{}" :errors="{}" />
          </div>
          <div v-else-if="!preview" class="empty-state">
            <div class="empty-glyph">⇄</div>
            <AppText variant="plain" class="font-medium">
              {{ $t('noResponseYet') }}
            </AppText>
            <AppText variant="plain" class="mt-1 text-xs text-slate-500">
              {{ $t('runTheRequestOnStep1To') }}
            </AppText>
            <AppButton
              variant="plain"
              class="mt-4 text-xs font-semibold text-emerald-300"
              @click="step = 1"
            >
              {{ $t('backToTheRequest') }}
            </AppButton>
          </div>
          <div v-else class="space-y-4">
            <div
              class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/[.08] bg-well px-4 py-3"
            >
              <div class="flex min-w-0 items-center gap-2">
                <AppBadge
                  variant="plain"
                  class="size-2 shrink-0 rounded-full"
                  :class="preview.ok ? 'bg-emerald-300' : 'bg-amber-300'"
                />
                <span class="break-all text-sm font-semibold">
                  HTTP {{ preview.status_code }} ·
                  {{ preview.content_type || $t('response2') }}
                </span>
              </div>
              <AppButton
                variant="plain"
                v-if="!embedded"
                class="text-xs font-semibold text-emerald-300 hover:text-emerald-200"
                :disabled="previewLoading"
                @click="testRequest"
              >
                {{ $t('refresh') }}
              </AppButton>
            </div>

            <div
              class="grid grid-cols-1 items-start gap-4 @min-[47rem]/source:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]"
            >
              <section
                class="min-w-0 rounded-xl border border-white/[.08] bg-well p-3"
              >
                <AppText
                  variant="plain"
                  class="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500"
                >
                  {{ $t('responseTreeClickAValueToMap') }}
                </AppText>
                <div
                  class="scrollable-preview max-h-[26rem] overflow-auto pr-1"
                >
                  <JsonTree
                    :data="preview.data"
                    :mapped="mappedPaths"
                    @pick="addFieldFromTree"
                  />
                </div>
              </section>

              <section
                class="min-w-0 rounded-xl border border-white/[.08] bg-well p-3"
              >
                <AppText
                  variant="plain"
                  class="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500"
                >
                  {{ $t('fieldsThisSourcePublishes') }}
                </AppText>
                <FieldMapper
                  v-model="fields"
                  :samples="livePorts"
                  :errors="fieldErrors"
                />
              </section>
            </div>

            <details
              class="rounded-xl border border-white/[.08] bg-inset/10 p-3"
            >
              <summary
                class="cursor-pointer text-xs font-medium text-slate-300"
              >
                {{ $t('rawResponseBody') }}
              </summary>
              <pre
                class="scrollable-preview mt-2 max-h-72 overflow-auto rounded-lg bg-inset/30 p-3 text-[10px] leading-5 text-slate-300"
              >
        {{ JSON.stringify(preview.data, null, 2) }}</pre>
            </details>

            <section class="rounded-xl border border-white/[.08] bg-well p-4">
              <JsTransformEditor
                v-model="options.js_transform"
                v-model:output-names="options.js_output_names"
                :data="preview?.data"
                :mapped-ports="livePorts"
                @result="transformPorts = $event"
                @pending="transformPending = $event"
                @invalid-names="invalidTransformNames = $event"
              />
            </section>
          </div>
        </div>

        <div v-if="step === 3" class="space-y-4">
          <section
            class="rounded-xl border border-emerald-300/20 bg-emerald-300/[.04] p-4"
          >
            <AppText
              variant="plain"
              class="text-[10px] font-semibold uppercase tracking-wider text-emerald-200/70"
            >
              {{ $t('portsThisSourceWillPublish') }}
            </AppText>
            <div
              class="mt-3 grid grid-cols-1 gap-2 @min-[27rem]/source:grid-cols-2 @min-[47rem]/source:grid-cols-3"
            >
              <PublishedPortPreview
                v-for="(value, key) in publishedPorts"
                :key="key"
                :name="String(key)"
                :preview="portPreview(value)"
                :from-javascript="transformPorts[key] !== undefined"
              />
            </div>
            <AppText
              variant="plain"
              v-if="!publishedCount"
              class="mt-2 text-xs text-amber-200/80"
            >
              {{ $t('noPortsMappedYetGoBackTo') }}
            </AppText>
          </section>

          <section class="rounded-xl border border-white/[.08] bg-well p-4">
            <AppText
              variant="plain"
              class="text-[10px] font-semibold uppercase tracking-wider text-slate-500"
            >
              {{ $t('summary') }}
            </AppText>
            <dl
              class="mt-3 grid grid-cols-1 gap-2 text-xs @min-[35rem]/source:grid-cols-2"
            >
              <div class="flex gap-2">
                <dt class="w-24 shrink-0 text-slate-500">{{ $t('name2') }}</dt>
                <dd class="min-w-0 wrap-anywhere text-slate-200">
                  {{ name || '—' }}
                </dd>
              </div>
              <div class="flex gap-2">
                <dt class="w-24 shrink-0 text-slate-500">URL</dt>
                <dd class="break-all font-mono text-[11px] text-slate-200">
                  {{ reviewRequestValue('url') || '—' }}
                </dd>
              </div>
              <div class="flex gap-2">
                <dt class="w-24 shrink-0 text-slate-500">{{ $t('method') }}</dt>
                <dd class="text-slate-200">
                  {{ reviewRequestValue('method') || 'GET' }}
                </dd>
              </div>
              <div class="flex gap-2">
                <dt class="w-24 shrink-0 text-slate-500">
                  {{ $t('mapped2') }}
                </dt>
                <dd class="text-slate-200">
                  {{ $t('fieldCount', fields.length) }}
                </dd>
              </div>
              <div class="flex gap-2">
                <dt class="w-24 shrink-0 text-slate-500">
                  {{ $t('transform') }}
                </dt>
                <dd class="text-slate-200">
                  {{ options.js_transform?.trim() ? $t('yes') : $t('none') }}
                </dd>
              </div>
            </dl>
            <AppText
              variant="plain"
              class="mt-3 text-[11px] leading-relaxed text-slate-500"
            >
              {{
                $t('sourceReviewHint', [
                  embedded || device ? $t('saveChanges') : $t('createSource'),
                  $t('back'),
                ])
              }}
            </AppText>
          </section>
        </div>
      </template>

      <!-- ================= Generic plugin flow ================= -->
      <template v-else-if="sharedSource">
        <WorkflowValue
          v-for="field in actionFields"
          :key="field.name"
          native
          v-bind="actionBinding(field)"
          @update:model-value="emit('input', field.name, $event)"
        />
      </template>
      <template v-else>
        <div
          class="grid min-w-0 items-start gap-4"
          :class="{ 'xl:grid-cols-2': !embedded }"
        >
          <section class="min-w-0 space-y-4">
            <div class="grid gap-1.5">
              <AppText
                variant="plain"
                as="label"
                class="field-label"
                for="gen-name"
              >
                {{ $t('sourceName') }}
              </AppText>
              <AppInput
                variant="plain"
                id="gen-name"
                v-model="name"
                maxlength="100"
                :aria-invalid="(!busy && duplicateName) || undefined"
                class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40"
                :placeholder="kindName"
              />
              <span v-if="!busy && duplicateName" class="text-xs text-rose-300">
                {{ $t('deviceNameTaken') }}
              </span>
            </div>
            <AppForm
              variant="plain"
              ref="configurationForm"
              class="min-w-0 rounded-xl border border-white/[.08] bg-well p-3 @min-[28rem]/source:p-4"
              @submit.prevent
            >
              <AppText
                variant="plain"
                as="label"
                v-for="index in pinCount"
                :key="index"
                class="field-label mb-3"
              >
                {{ $t('workflowSourcePin', [index]) }}
                <AppInput
                  variant="plain"
                  v-model.number="pins[index - 1]"
                  type="number"
                  min="0"
                  step="1"
                  required
                  :disabled="fixedPins?.[index - 1] !== undefined"
                  class="field-control"
                />
              </AppText>
              <AppText
                variant="plain"
                v-if="!hasScriptEditor"
                class="mb-3 text-[10px] font-semibold uppercase tracking-wider text-slate-500"
              >
                {{ $t('configuration') }}
              </AppText>
              <PluginPanel
                v-if="definition?.panels?.setup"
                :key="kind + (device?.id || '')"
                :url="definition.panels.setup"
                :kind="kind"
                mode="setup"
                :device="device"
                :options="options"
                @draft="options = $event"
                @valid="validPanel = $event"
              />
              <PluginFields
                v-else-if="hasSetupFields"
                v-model="options"
                :schema="schema"
                :configured-secrets="device?.configured_secret_options"
                :editor-rows="hasScriptEditor ? 20 : undefined"
              >
                <template v-if="isAi" #credential_id="{ value, setValue }">
                  <CredentialPicker
                    :label="$t('apiKey')"
                    :model-value="value"
                    :placeholder="
                      $t(
                        options.provider === 'local'
                          ? 'aiNoApiKey'
                          : 'aiSelectApiKey',
                      )
                    "
                    :empty-label="$t('aiClearApiKey')"
                    @update:model-value="setValue($event)"
                  />
                </template>
                <template v-if="actionPrompt" #prompt>
                  <WorkflowValue
                    native
                    v-bind="actionBinding(actionPrompt)"
                    @update:model-value="emit('input', 'prompt', $event)"
                  >
                    <template #fixed>
                      <AppText variant="plain" as="label" class="field-label">
                        {{ $t('aiStepPrompt') }}
                        <AppTextarea
                          variant="plain"
                          :value="actionText('prompt', options.prompt || '')"
                          rows="5"
                          class="field-control resize-y font-normal leading-relaxed"
                          @input="
                            textInput(
                              'prompt',
                              ($event.target as HTMLTextAreaElement).value,
                            )
                          "
                        />
                      </AppText>
                    </template>
                  </WorkflowValue>
                </template>
                <template v-if="isAi" #model="{ value, setValue }">
                  <AiModelPicker
                    :model-value="value"
                    :provider="options.provider"
                    :credential-id="options.credential_id || ''"
                    :base-url="options.base_url || ''"
                    @update:model-value="setValue($event)"
                  />
                </template>
              </PluginFields>
              <AppText variant="plain" v-else class="text-sm text-slate-400">
                {{ $t('pluginNoSettings') }}
              </AppText>
              <AppText
                variant="plain"
                v-if="hasScriptEditor && runtimeStatus[options.runtime]"
                class="text-xs text-slate-400"
              >
                {{ $t('runtimeStatus.' + runtimeStatus[options.runtime]) }}
                <NuxtLink to="/diagnostics" class="ml-2 underline">
                  {{ $t('diagnostics') }}
                </NuxtLink>
              </AppText>
              <div v-if="otherActionFields.length" class="mt-4 space-y-3">
                <WorkflowValue
                  v-for="field in otherActionFields"
                  :key="field.name"
                  native
                  v-bind="actionBinding(field)"
                  @update:model-value="emit('input', field.name, $event)"
                />
              </div>
            </AppForm>

            <div
              v-if="
                !embedded && !definition?.panels?.setup && definition?.preview
              "
              class="flex flex-wrap items-center gap-3"
            >
              <AppButton
                variant="plain"
                class="rounded-xl border border-white/10 px-4 py-2.5 text-xs font-semibold text-slate-200 hover:border-emerald-300/30 hover:text-emerald-200 disabled:opacity-40"
                :disabled="previewLoading"
                @click="testSource"
              >
                {{
                  previewLoading
                    ? $t('reading')
                    : $t(isAi ? 'runPreview' : 'readASample')
                }}
              </AppButton>
              <span class="text-[11px] text-slate-500">
                {{
                  $t(
                    isAi
                      ? 'aiPreviewHint'
                      : 'readsTheRealValueNowWithoutSaving',
                  )
                }}
              </span>
            </div>
          </section>

          <section
            v-if="!embedded && hasScriptEditor"
            :aria-label="$t('output')"
            :aria-busy="previewLoading"
            class="min-w-0 space-y-3 rounded-xl border border-white/10 bg-well p-4"
          >
            <AppText variant="plain" as="h3" class="text-sm font-semibold">
              {{ $t('output') }}
            </AppText>
            <AppText
              variant="plain"
              v-if="previewLoading"
              class="text-xs text-slate-400"
            >
              {{ $t('running2') }}
            </AppText>
            <AppText
              variant="plain"
              v-else-if="previewError"
              role="alert"
              class="wrap-anywhere text-xs text-rose-200"
            >
              {{ previewError }}
            </AppText>
            <ResultValue v-else-if="genericPreview" :value="genericPorts" />
            <AppText variant="plain" v-else class="text-xs text-slate-400">
              {{ $t('noPreviewOutput') }}
            </AppText>
          </section>
          <section
            v-else-if="!embedded"
            class="rounded-xl border border-white/[.08] bg-well p-4"
          >
            <AppText
              variant="plain"
              class="text-[10px] font-semibold uppercase tracking-wider text-slate-500"
            >
              {{ $t('portsThisSourcePublishes') }}
            </AppText>

            <div
              v-if="Object.keys(genericPorts).length"
              class="mt-3 grid gap-2"
            >
              <SourcePortPreview
                v-for="(value, key) in genericPorts"
                :key="key"
                :name="String(key)"
                :value="value"
                :type="portType(String(key), value)"
                :preview="portPreview(value)"
                :is-ai="isAi"
              />
            </div>

            <div v-else-if="declaredOutputs.length" class="mt-3 grid gap-2">
              <div
                v-for="port in declaredOutputs"
                :key="port.name"
                class="flex items-center justify-between gap-3 rounded-lg border border-white/[.06] bg-inset/15 px-3 py-2"
              >
                <AppText
                  variant="plain"
                  class="font-mono text-[11px] text-slate-300"
                >
                  {{ port.name }}
                </AppText>
                <span
                  class="text-[9px] uppercase tracking-wider text-slate-500"
                >
                  {{ port.type
                  }}{{
                    port.unit
                      ? ` ·
                  ${port.unit}`
                      : ''
                  }}
                </span>
              </div>
              <AppText
                variant="plain"
                v-if="!isAi"
                class="mt-1 text-[10px] text-slate-500"
              >
                {{ $t('readASampleToSeeTheLive') }}
              </AppText>
            </div>

            <AppText variant="plain" v-else class="mt-3 text-xs text-slate-500">
              {{ $t('thisSourceDeclaresNoOutputs') }}
            </AppText>
          </section>
        </div>
      </template>
    </div>

    <footer
      v-if="!embedded || (isHttp && !sharedSource)"
      class="flex shrink-0 flex-wrap items-center justify-between gap-3 border-t border-white/[.08]"
      :class="embedded ? 'pt-3' : 'p-3 sm:p-5'"
    >
      <AppText variant="plain" class="text-[11px] text-slate-500">
        <span v-if="advanceHint" class="text-amber-200/80">
          {{ advanceHint }}
        </span>
        <AppBadge
          variant="plain"
          v-else-if="dirty"
          class="rounded-full bg-amber-300/10 px-2 py-1 text-amber-200"
        >
          {{ $t('unsavedChanges') }}
        </AppBadge>
      </AppText>
      <div class="ml-auto flex flex-wrap items-center justify-end gap-2">
        <AppButton
          variant="plain"
          v-if="!embedded"
          class="rounded-xl border border-white/10 px-4 py-2.5 text-xs text-slate-300 hover:border-white/20"
          @click="requestClose"
        >
          {{ $t('cancel') }}
        </AppButton>
        <AppButton
          variant="plain"
          v-if="isHttp && step > 1"
          class="rounded-xl border border-white/10 px-4 py-2.5 text-xs text-slate-300 hover:border-white/20"
          @click="previousStep"
        >
          {{ $t('back2') }}
        </AppButton>
        <!-- One primary action that walks the flow. It only writes on the last
        step, so a half-configured source can never be saved by accident. -->
        <AppButton
          variant="plain"
          v-if="!embedded || !isLastStep"
          class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40"
          :disabled="busy || previewLoading || !canAdvance"
          @click="nextStep"
        >
          {{
            busy
              ? $t('saving2')
              : previewLoading
                ? $t('requesting')
                : !isLastStep
                  ? nextLabel
                  : device
                    ? $t('saveChanges')
                    : $t('createSource')
          }}
        </AppButton>
      </div>
    </footer>
  </component>
</template>
