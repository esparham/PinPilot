<script setup lang="ts">
import type { History, Sample } from '~/utils/history';

const props = defineProps<{
  history: History;
  sampleDate: (point: Sample) => string;
  formatValue: (value: number) => string | undefined;
}>();
const { locale } = useI18n();
const chart = ref<HTMLCanvasElement>();
const fitReadings = defineModel<boolean>('fitReadings', { required: true });

type PlottedPoint = { sample: Sample & { value: number }; x: number; y: number };
const plotted = shallowRef<PlottedPoint[]>([]);
const inspectedId = ref<number>();
const activeIndex = computed(() => plotted.value.findIndex(({ sample }) => sample.id === inspectedId.value));
const active = computed(() => plotted.value[activeIndex.value]);

function inspectPointer(event: PointerEvent) {
  const box = chart.value?.getBoundingClientRect();
  if (!box || !plotted.value.length) return;
  const x = event.clientX - box.left;
  const y = event.clientY - box.top;
  let nearest: number | undefined;
  let distance = Infinity;
  for (const point of plotted.value) {
    const squared = (point.x - x) ** 2 + (point.y - y) ** 2;
    if (squared < distance) {
      distance = squared;
      nearest = point.sample.id;
    }
  }
  inspectedId.value = nearest;
}

function inspectKey(event: KeyboardEvent) {
  const last = plotted.value.length - 1;
  if (last < 0) return;
  const index = activeIndex.value < 0 ? last : activeIndex.value;
  const next = {
    ArrowLeft: index - 1, ArrowDown: index - 1,
    ArrowRight: index + 1, ArrowUp: index + 1,
    Home: 0, End: last,
  }[event.key];
  if (next === undefined) return;
  event.preventDefault();
  inspectedId.value = plotted.value[Math.max(0, Math.min(last, next))]?.sample.id;
}

function describePoint(point: PlottedPoint) {
  const { sample } = point;
  return [props.sampleDate(sample), props.formatValue(sample.value), sample.unit || props.history.unit]
    .filter(Boolean).join(' ');
}

watchEffect(
  (onCleanup) => {
    const canvas = chart.value;
    const data = props.history;
    const language = locale.value;
    const fit = fitReadings.value;
    plotted.value = [];
    if (!canvas || !data?.chart.length) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const samples = data.chart.filter(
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

      const points = samples.map((sample) => ({ sample, x: x(sample.at), y: y(sample.value) }));
      plotted.value = points;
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
      // Chart data can omit intermediate readings through downsampling.
      // Draw the same line and markers for sampled and published outputs.
      ctx.beginPath();
      for (const [index, point] of points.entries()) {
        if (index === 0) ctx.moveTo(point.x, point.y);
        else ctx.lineTo(point.x, point.y);
      }
      ctx.stroke();
      for (const [index, point] of points.entries()) {
        const radius = index === points.length - 1 ? 3 : points.length > 40 ? 1.5 : 2;
        ctx.beginPath();
        ctx.arc(point.x, point.y, radius, 0, Math.PI * 2);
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
    <div class="relative">
      <canvas
        ref="chart"
        class="block h-64 w-full cursor-crosshair rounded-lg bg-well text-xs text-slate-400 sm:h-72"
        role="slider" tabindex="0"
        :aria-label="$t('historyChart')"
        :aria-valuemin="1" :aria-valuemax="Math.max(1, plotted.length)"
        :aria-valuenow="active ? activeIndex + 1 : Math.max(1, plotted.length)"
        :aria-valuetext="active ? describePoint(active) : undefined"
        @focus="!active && (inspectedId = plotted.at(-1)?.sample.id)"
        @keydown="inspectKey"
        @pointerdown="inspectPointer" @pointermove="inspectPointer"
      />
      <span
        v-if="active" aria-hidden="true"
        class="pointer-events-none absolute size-3 -translate-1/2 rounded-full border-2 border-current bg-well"
        :style="{ left: active.x + 'px', top: active.y + 'px' }"
      />
    </div>
    <p class="history-muted min-h-5 text-xs tabular-nums">
      {{ active ? describePoint(active) : $t('historyInspectHint') }}
    </p>
  </figure>
</template>
