<template>
  <div class="stat-card card card-padded">
    <div class="stat-top">
      <span class="stat-label">{{ label }}</span>
      <span class="stat-icon" v-html="iconSvg"></span>
    </div>
    <div class="stat-value" :class="{ 'is-currency': format === 'currency' }">
      {{ formattedValue }}
    </div>
    <div v-if="sub" class="stat-sub">{{ sub }}</div>
    <!-- Decorative line -->
    <div class="stat-accent-line" :class="accentClass"></div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: String,
  value: [Number, String],
  iconSvg: String,  /* SVG string */
  sub: String,
  format: { type: String, default: 'number' },
  accent: { type: String, default: 'blue' }, // blue | green | violet | amber
})

const formattedValue = computed(() => {
  if (props.format === 'currency') {
    const num = Number(props.value)
    if (isNaN(num)) return '—'
    const sign = num < 0 ? '−' : ''
    return `${sign}¥${Math.abs(num).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
  }
  if (props.format === 'number') {
    return Number(props.value).toLocaleString('en-US')
  }
  return props.value
})

const accentClass = computed(() => `accent-${props.accent}`)
</script>

<style scoped>
.stat-card {
  position: relative;
  overflow: hidden;
  transition: all var(--duration) var(--ease-out-expo);
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-lg);
}

.stat-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.stat-label {
  font-size: 0.6875rem;
  color: var(--text-muted);
  font-weight: 550;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.stat-icon {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-tertiary);
  transition: color var(--duration);
}

.stat-card:hover .stat-icon {
  color: var(--accent);
}

.stat-icon :deep(svg) {
  width: 18px;
  height: 18px;
  display: block;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.15;
  color: var(--text-primary);
}

.stat-value.is-currency {
  font-size: 1.625rem;
}

.stat-sub {
  margin-top: 8px;
  font-size: 0.75rem;
  color: var(--text-muted);
  font-weight: 480;
}

/* Accent line at bottom */
.stat-accent-line {
  position: absolute;
  bottom: 0;
  left: 20px;
  right: 20px;
  height: 2px;
  border-radius: 2px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
  opacity: 0.3;
  transition: opacity var(--duration);
}

.stat-card:hover .stat-accent-line {
  opacity: 0.7;
}

.accent-green  { background: linear-gradient(90deg, transparent, var(--green), transparent) !important; }
.accent-violet { background: linear-gradient(90deg, transparent, var(--violet), transparent) !important; }
.accent-amber  { background: linear-gradient(90deg, transparent, var(--amber), transparent) !important; }
</style>
