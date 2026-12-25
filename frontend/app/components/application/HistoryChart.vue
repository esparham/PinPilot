<script setup lang="ts">
import type { History, Sample } from '~/utils/history';

const props = defineProps<{ history: History }>();
const { locale } = useI18n();
const chart = ref<HTMLCanvasElement>();
const fitReadings = defineModel<boolean>('fitReadings', { required: true });

watchEffect(
  (onCleanup) => {
    const canvas = chart.value;
    const data = props.history;
    const language = locale.value;
    const fit = fitReadings.value;
    if (!canvas || !data?.samples.length) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const samples = data.samples.filter(
      (sample): sample is Sample & { value: number } =>
        typeof sample.value === 'number' && Number.isFinite(sample.value),
    );
    if (!samples.length) return;

    let min = Infinity;
    let max = -Infinity;
    for (const sample of samples) {
      min = Math.min(min, sample.value);
      max = Math.max(max, sample.value);
    }
    const padding =
      max === min ? Math.max(Math.abs(min) * 0.001, 0.001) : (max - min) * 0.05;
    const targetStep = (max - min + 2 * padding) / 4;
    if (!Number.isFinite(targetStep) || targetStep <= 0) return;
    const magnitude = 10 ** Math.floor(Math.log10(targetStep));
    const step =
      ([1, 2, 2.5, 5, 10].find((factor) => factor * magnitude >= targetStep) ??
        10) * magnitude;
    const firstTick = Math.floor((min - padding) / step);
    const lastTick = Math.ceil((max + padding) / step);
    const ticks = Array.from(
      { length: lastTick - firstTick + 1 },
      (_, i) => (lastTick - i) * step,
    );
    const high = lastTick * step;
    const low = firstTick * step;
    const number = new Intl.NumberFormat(language, {
      maximumSignificantDigits: 10,
    });
    const labels = ticks.map((tick) => number.format(tick));

    const first = samples[0]!.at;
    const last = samples.at(-1)!.at;
    const timePadding = Math.max(5, (last - first) * 0.04);
    const start = fit ? Math.max(data.start, first - timePadding) : data.start;
    const end = fit ? Math.min(data.end, last + timePadding) : data.end;
    const range = end - start;
    if (range <= 0) return;
    const day = new Intl.DateTimeFormat(language, {
      month: 'short',
      day: 'numeric',
    });
    const showDay = day.format(start * 1000) !== day.format(end * 1000);
    const shortRange = range <= 300;
    const time = new Intl.DateTimeFormat(language, {
      hour: 'numeric',
      minute: '2-digit',
      second: shortRange ? '2-digit' : undefined,
    });

    let drawnWidth = 0;
    let drawnHeight = 0;
    const draw = (width: number, height: number) => {
      const scale = window.devicePixelRatio || 1;
      const pixelWidth = Math.round(width * scale);
      const pixelHeight = Math.round(height * scale);
      if (
        !pixelWidth ||
        !pixelHeight ||
        (pixelWidth === drawnWidth && pixelHeight === drawnHeight)
      )
        return;
      drawnWidth = canvas.width = pixelWidth;
      drawnHeight = canvas.height = pixelHeight;
      ctx.scale(scale, scale);
      const style = getComputedStyle(canvas);
      const labelSize = Number.parseFloat(style.fontSize);
      ctx.font = `${labelSize}px system-ui, sans-serif`;
      const left =
        Math.max(...labels.map((label) => ctx.measureText(label).width)) + 18;
      const right = width - 14;
      const top = 16;
      const bottom = height - labelSize * (showDay ? 3.1 : 1.8);
      if (right <= left || bottom <= top) return;
      const x = (at: number) => left + ((right - left) * (at - start)) / range;
      const y = (reading: number) =>
        top + (bottom - top) * ((high - reading) / (high - low));

      ctx.strokeStyle = `rgb(${style.getPropertyValue('--overlay-rgb')} / 0.19)`;
      ctx.fillStyle = style.color;
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      ticks.forEach((tick, index) => {
        const row = y(tick);
        ctx.fillText(labels[index]!, left - 10, row);
        ctx.beginPath();
        ctx.moveTo(left, row);
        ctx.lineTo(right, row);
        ctx.stroke();
      });

      const divisions = right - left < 420 ? 2 : 4;
      for (let i = 0; i <= divisions; i++) {
        const at = start + (range * i) / divisions;
        const column = x(at);
        const stamp = new Date(at * 1000);
        ctx.beginPath();
        ctx.moveTo(column, top);
        ctx.lineTo(column, bottom);
        ctx.stroke();
        ctx.textAlign = i === 0 ? 'left' : i === divisions ? 'right' : 'center';
        if (showDay)
          ctx.fillText(day.format(stamp), column, bottom + labelSize * 1.15);
        ctx.fillText(
          time.format(stamp),
          column,
          bottom + labelSize * (showDay ? 2.35 : 1.15),
        );
      }

      ctx.strokeStyle = ctx.fillStyle = style.getPropertyValue('--brand');
      ctx.lineJoin = 'round';
      ctx.lineWidth = 2;
      // Allow for polling jitter while leaving a missed interval visible.
      const connected = (prior?: Sample, next?: Sample) =>
        prior &&
        next &&
        !prior.published &&
        !next.published &&
        next.at - prior.at <= (next.interval_seconds ?? 60) * 1.5;
      ctx.beginPath();
      samples.forEach((sample, index) => {
        const prior = samples[index - 1];
        if (connected(prior, sample)) {
          ctx.lineTo(x(sample.at), y(sample.value));
        } else {
          ctx.moveTo(x(sample.at), y(sample.value));
        }
      });
      ctx.stroke();
      for (const [index, sample] of samples.entries()) {
        const prior = samples[index - 1];
        const next = samples[index + 1];
        if (
          samples.length > 40 &&
          index !== samples.length - 1 &&
          (connected(prior, sample) || connected(sample, next))
        )
          continue;
        ctx.beginPath();
        ctx.arc(
          x(sample.at),
          y(sample.value),
          index === samples.length - 1 ? 3 : 2,
          0,
          Math.PI * 2,
        );
        ctx.fill();
      }
    };
    draw(canvas.clientWidth, canvas.clientHeight);
    const observer = new ResizeObserver(([entry]) => {
      if (entry) draw(entry.contentRect.width, entry.contentRect.height);
    });
    observer.observe(canvas);
    onCleanup(() => observer.disconnect());
  },
  { flush: 'post' },
);
</script>

<template>
  <figure class="space-y-3">
    <figcaption
      class="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1"
    >
      <span class="font-medium">
        {{ $t('historyChart') }}
        <template v-if="history.unit">({{ history.unit }})</template>
      </span>
      <AppText
        as="label"
        class="inline-flex cursor-pointer items-center gap-2 text-sm text-slate-400"
      >
        <AppCheckbox v-model="fitReadings" class="size-4 accent-emerald-300" />
        {{ $t('historyFitReadings') }}
      </AppText>
    </figcaption>
    <canvas
      ref="chart"
      class="block h-64 w-full rounded-lg bg-well text-xs text-slate-400 sm:h-72"
      role="img"
      :aria-label="$t('historyChart')"
    />
  </figure>
</template>
