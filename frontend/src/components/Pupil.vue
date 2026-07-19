<template>
  <div
    ref="pupilRef"
    class="pupil"
    :style="{
      width: `${size}px`,
      height: `${size}px`,
      backgroundColor: pupilColor,
      transform: `translate(${position.x}px, ${position.y}px)`,
      transition: 'transform 0.1s ease-out',
    }"
  ></div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  size: { type: Number, default: 12 },
  maxDistance: { type: Number, default: 5 },
  pupilColor: { type: String, default: '#2D2D2D' },
  forceLookX: { type: Number, default: undefined },
  forceLookY: { type: Number, default: undefined },
})

const pupilRef = ref(null)
const mouseX = ref(0)
const mouseY = ref(0)

function onMouseMove(e) {
  mouseX.value = e.clientX
  mouseY.value = e.clientY
}

const position = computed(() => {
  // Forced look direction
  if (props.forceLookX !== undefined && props.forceLookY !== undefined) {
    return { x: props.forceLookX, y: props.forceLookY }
  }

  if (!pupilRef.value) return { x: 0, y: 0 }

  const rect = pupilRef.value.getBoundingClientRect()
  const cx = rect.left + rect.width / 2
  const cy = rect.top + rect.height / 2
  const dx = mouseX.value - cx
  const dy = mouseY.value - cy
  const dist = Math.min(Math.sqrt(dx * dx + dy * dy), props.maxDistance)
  const angle = Math.atan2(dy, dx)

  return {
    x: Math.cos(angle) * dist,
    y: Math.sin(angle) * dist,
  }
})

onMounted(() => { window.addEventListener('mousemove', onMouseMove) })
onUnmounted(() => { window.removeEventListener('mousemove', onMouseMove) })
</script>

<style scoped>
.pupil {
  border-radius: 50%;
}
</style>
