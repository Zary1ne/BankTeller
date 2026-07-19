<template>
  <div
    ref="elRef"
    class="scroll-reveal"
    :class="{ revealed: isRevealed }"
    :style="{ transitionDelay: `${delay}ms` }"
  >
    <slot />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  delay: { type: Number, default: 0 },
  threshold: { type: Number, default: 0.15 },
  once: { type: Boolean, default: true },
})

const elRef = ref(null)
const isRevealed = ref(false)

let observer = null

onMounted(() => {
  observer = new IntersectionObserver(
    (entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          isRevealed.value = true
          if (props.once) observer?.unobserve(entry.target)
        } else if (!props.once) {
          isRevealed.value = false
        }
      })
    },
    { threshold: props.threshold }
  )

  if (elRef.value) observer.observe(elRef.value)
})

onUnmounted(() => { observer?.disconnect() })
</script>

<style scoped>
.scroll-reveal {
  opacity: 0;
  transform: translateY(16px);
  transition: opacity 0.6s cubic-bezier(0.16, 1, 0.3, 1),
              transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}

.scroll-reveal.revealed {
  opacity: 1;
  transform: translateY(0);
}
</style>
