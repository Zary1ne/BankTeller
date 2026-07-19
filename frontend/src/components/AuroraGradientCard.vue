<template>
  <div class="aurora-card" ref="cardRef" @mousemove="handleMouseMove" @mouseleave="handleMouseLeave">
    <!-- Animated gradient border layer -->
    <div
      class="aurora-border"
      :style="{
        background: `conic-gradient(from ${angle}deg at ${mouseX * 100}% ${mouseY * 100}%, ${colors.join(', ')}, ${colors[0]})`,
        opacity: isHovered ? 1 : 0.3,
      }"
    ></div>
    <!-- Content -->
    <div class="aurora-content">
      <slot />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  colors: {
    type: Array,
    default: () => ['rgba(0,122,255,0.5)', 'rgba(175,82,222,0.4)', 'rgba(52,199,89,0.3)', 'rgba(0,122,255,0.5)'],
  },
  speed: { type: Number, default: 8 },
})

const cardRef = ref(null)
const angle = ref(0)
const mouseX = ref(0.5)
const mouseY = ref(0.5)
const isHovered = ref(false)

let animId = null

function animate() {
  angle.value = (angle.value + 0.3) % 360
  animId = requestAnimationFrame(animate)
}

function handleMouseMove(e) {
  if (!cardRef.value) return
  const rect = cardRef.value.getBoundingClientRect()
  mouseX.value = (e.clientX - rect.left) / rect.width
  mouseY.value = (e.clientY - rect.top) / rect.height
}

function handleMouseEnter() { isHovered.value = true }
function handleMouseLeave() {
  isHovered.value = false
  mouseX.value = 0.5
  mouseY.value = 0.5
}

onMounted(() => {
  animId = requestAnimationFrame(animate)
  cardRef.value?.addEventListener('mouseenter', handleMouseEnter)
})

onUnmounted(() => {
  cancelAnimationFrame(animId)
  cardRef.value?.removeEventListener('mouseenter', handleMouseEnter)
})
</script>

<style scoped>
.aurora-card {
  position: relative;
  border-radius: var(--radius-lg);
  overflow: hidden;
  transition: box-shadow var(--duration);
}

.aurora-border {
  position: absolute;
  inset: -2px;
  border-radius: inherit;
  z-index: 0;
  filter: blur(8px);
  transition: opacity 0.5s ease;
  pointer-events: none;
}

.aurora-content {
  position: relative;
  z-index: 1;
  background: var(--bg-elevated);
  border-radius: calc(var(--radius-lg) - 2px);
  margin: 2px;
  height: 100%;
}
</style>
