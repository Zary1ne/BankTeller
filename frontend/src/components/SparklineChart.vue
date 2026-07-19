<template>
  <div class="sparkline" ref="elRef" :style="{ width: width + 'px', height: height + 'px' }">
    <svg :width="width" :height="height" class="sparkline-svg">
      <!-- Baseline -->
      <line
        v-for="(line, i) in gridLines"
        :key="'g' + i"
        :x1="0" :y1="line" :x2="width" :y2="line"
        stroke="currentColor" stroke-width="0.5" opacity="0.08"
      />
      <!-- Bars -->
      <rect
        v-for="(bar, i) in bars"
        :key="i"
        :x="bar.x"
        :y="bar.y"
        :width="barWidth"
        :height="bar.height"
        :rx="barRadius"
        :fill="bar.isLast ? 'url(#barGrad)' : 'currentColor'"
        :opacity="bar.isLast ? 0.9 : 0.3"
        class="sparkline-bar"
      />
      <!-- Gradient defs -->
      <defs>
        <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" :stop-color="accentColor" />
          <stop offset="100%" :stop-color="accentColor" stop-opacity="0.3" />
        </linearGradient>
      </defs>
    </svg>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'

const props = defineProps({
  data: { type: Array, default: () => [] },
  width: { type: Number, default: 80 },
  height: { type: Number, default: 32 },
  barCount: { type: Number, default: 8 },
  accentColor: { type: String, default: '#007AFF' },
})

const elRef = ref(null)

const barWidth = computed(() => {
  const totalGap = (props.barCount - 1) * 2
  return (props.width - totalGap) / props.barCount
})

const barRadius = computed(() => Math.min(barWidth.value / 2, 3))

const normalizedData = computed(() => {
  if (!props.data.length) {
    // Generate sample data if none provided
    return Array.from({ length: props.barCount }, () => Math.random() * 0.7 + 0.3)
  }
  const max = Math.max(...props.data, 1)
  return props.data.slice(-props.barCount).map(v => v / max)
})

const bars = computed(() => {
  const h = props.height
  const padding = 4
  return normalizedData.value.map((val, i) => {
    const barH = Math.max(2, val * (h - padding * 2))
    return {
      x: i * (barWidth.value + 2),
      y: h - padding - barH,
      height: barH,
      isLast: i === normalizedData.value.length - 1,
    }
  })
})

const gridLines = computed(() => {
  const h = props.height
  return [h * 0.25, h * 0.5, h * 0.75]
})
</script>

<style scoped>
.sparkline {
  display: inline-block;
  opacity: 0.6;
}

.sparkline-svg {
  display: block;
}

.sparkline-bar {
  transition: height 0.8s cubic-bezier(0.16, 1, 0.3, 1),
              y 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}
</style>
