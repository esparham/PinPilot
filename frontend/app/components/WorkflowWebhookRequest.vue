<script setup lang="ts">
const props = defineProps<{
  url: string
  token?: string
  published: boolean
  enabled: boolean
  busy: boolean
}>()
defineEmits<{ toggleToken: [] }>()

const urlId = useId()
const exampleBody = '{"value":true}'
const exampleRequest = computed(() => [
  `curl -X POST '${props.url}'`,
  "-H 'Content-Type: application/json'",
  `-H 'X-PinPilot-Token: ${props.token || '<token>'}'`,
  `--data '${exampleBody}'`,
].join(' \\\n  '))
</script>

<template>
  <div class="space-y-3 text-sm">
    <p v-if="!published" class="text-slate-400">{{ $t('webhookPublishInstructions') }}</p>
    <p v-else-if="!enabled" class="text-slate-400">{{ $t('webhookPausedInstructions') }}</p>
    <dl class="space-y-2">
      <div class="flex items-center gap-2">
        <dt class="text-slate-400">{{ $t('webhookMethod') }}</dt>
        <dd><code>POST</code></dd>
      </div>
      <div>
        <dt><label :for="urlId" class="field-label">{{ $t('webhookEndpoint') }}</label></dt>
        <dd>
          <input :id="urlId" readonly class="field-control font-mono" :value="url" @focus="($event.target as HTMLInputElement).select()">
        </dd>
      </div>
      <div>
        <dt class="text-slate-400">{{ $t('webhookAuthHeader') }}</dt>
        <dd><code>X-PinPilot-Token</code></dd>
      </div>
      <div>
        <dt class="text-slate-400">{{ $t('webhookBody') }}</dt>
        <dd>{{ $t('webhookJsonBody') }} <code>{{ exampleBody }}</code></dd>
      </div>
    </dl>
    <button v-if="published" type="button" class="device-action" :disabled="busy" @click="$emit('toggleToken')">
      {{ $t(token ? 'hideWebhookToken' : 'showWebhookToken') }}
    </button>
    <label v-if="token" class="field-label">{{ $t('webhookTokenValue') }}
      <input readonly class="field-control font-mono" :value="token" @focus="($event.target as HTMLInputElement).select()">
    </label>
    <details class="detail">
      <summary>{{ $t('webhookCurlExample') }}</summary>
      <textarea readonly rows="4" class="field-control mt-2 font-mono text-xs" :aria-label="$t('webhookCurlExample')"
        :value="exampleRequest" @focus="($event.target as HTMLTextAreaElement).select()" />
      <p class="mt-2 text-xs text-slate-400">{{ $t('webhookSuccess') }}</p>
    </details>
  </div>
</template>
