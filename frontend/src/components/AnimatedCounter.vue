<template>
  <span class="animated-counter" ref="elRef">{{ displayValue }}</span>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'

const props = defineProps({
  value: { type: Number, default: 0 },
  duration: { type: Number, default: 1200 },
  format: { type: String, default: 'number' }, // number | currency
  decimals: { type: Number, default: 2 },
})

const elRef = ref(null)
const displayValue = ref(formatValue(0))

function formatValue(v) {
  if (props.format === 'currency') {
    return `¥${v.toLocaleString('en-US', { minimumFractionDigits: props.decimals, maximumFractionDigits: props.decimals })}`
  }
  return v.toLocaleString('en-US')
}

function easeOutExpo(t) {
  return t === 1 ? 1 : 1 - Math.pow(2, -10 * t)
}

function animateValue(start, end) {
  const startTime = performance.now()
  const diff = end - start

  function step(now) {
    const elapsed = now - startTime
    const progress = Math.min(elapsed / props.duration, 1)
    const eased = easeOutExpo(progress)
    const current = start + diff * eased
    displayValue.value = formatValue(current)

    if (progress < 1) {
      requestAnimationFrame(step)
    } else {
      displayValue.value = formatValue(end)
    }
  }

  requestAnimationFrame(step)
}

let prevValue = 0
let observer = null

onMounted(() => {
  prevValue = props.value
  displayValue.value = formatValue(props.value)

  // Animate when visible
  observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting && prevValue !== props.value) {
        animateValue(prevValue, props.value)
        prevValue = props.value
      }
    })
  }, { threshold: 0.3 })

  if (elRef.value) observer.observe(elRef.value)
})

watch(() => props.value, (newVal, oldVal) => {
  animateValue(oldVal || 0, newVal)
  prevValue = newVal
})
</script>

<style scoped>
.animated-counter {
  font-variant-numeric: tabular-nums;
  display: inline-block;
}
</style>
