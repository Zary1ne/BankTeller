<template>
  <div
    class="tilt-card"
    ref="cardRef"
    @mousemove="handleMouseMove"
    @mouseleave="handleMouseLeave"
    @mouseenter="handleMouseEnter"
    :style="cardStyle"
  >
    <!-- Glow border effect -->
    <div class="tilt-glow" :style="glowStyle"></div>
    <!-- Content -->
    <div class="tilt-content" :style="contentStyle">
      <slot />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  maxTilt: { type: Number, default: 8 },
  perspective: { type: Number, default: 800 },
  scale: { type: Number, default: 1.02 },
  speed: { type: Number, default: 400 },
  glareEnabled: { type: Boolean, default: true },
})

const cardRef = ref(null)

const rotateX = ref(0)
const rotateY = ref(0)
const glareX = ref(50)
const glareY = ref(50)
const isHovered = ref(false)

const cardStyle = computed(() => ({
  transform: isHovered.value
    ? `perspective(${props.perspective}px) rotateX(${rotateX.value}deg) rotateY(${rotateY.value}deg) scale3d(${props.scale},${props.scale},${props.scale})`
    : 'perspective(800px) rotateX(0deg) rotateY(0deg) scale3d(1,1,1)',
  transition: isHovered.value
    ? 'transform 0.1s ease-out'
    : `transform ${props.speed}ms cubic-bezier(0.16, 1, 0.3, 1)`,
}))

const glowStyle = computed(() => ({
  background: isHovered.value
    ? `radial-gradient(circle at ${glareX.value}% ${glareY.value}%, rgba(255,255,255,0.06) 0%, transparent 60%)`
    : 'radial-gradient(circle at 50% 50%, transparent 0%, transparent 100%)',
  opacity: isHovered.value ? 1 : 0,
  transition: `opacity ${props.speed}ms ease`,
}))

const contentStyle = computed(() => ({
  transform: isHovered.value
    ? `translateZ(20px)`
    : 'translateZ(0px)',
  transition: `transform ${props.speed}ms cubic-bezier(0.16, 1, 0.3, 1)`,
}))

function handleMouseMove(e) {
  const rect = cardRef.value.getBoundingClientRect()
  const centerX = rect.left + rect.width / 2
  const centerY = rect.top + rect.height / 2
  const mouseX = e.clientX - centerX
  const mouseY = e.clientY - centerY

  rotateX.value = -(mouseY / rect.height * props.maxTilt)
  rotateY.value = (mouseX / rect.width * props.maxTilt)

  glareX.value = ((e.clientX - rect.left) / rect.width) * 100
  glareY.value = ((e.clientY - rect.top) / rect.height) * 100
}

function handleMouseEnter() {
  isHovered.value = true
}

function handleMouseLeave() {
  isHovered.value = false
  rotateX.value = 0
  rotateY.value = 0
  glareX.value = 50
  glareY.value = 50
}
</script>

<style scoped>
.tilt-card {
  position: relative;
  transform-style: preserve-3d;
  will-change: transform;
  cursor: pointer;
}

.tilt-glow {
  position: absolute;
  inset: 0;
  pointer-events: none;
  border-radius: inherit;
  z-index: 2;
}

.tilt-content {
  position: relative;
  z-index: 1;
  transform-style: preserve-3d;
}
</style>
