<template>
  <div class="glow-border-wrapper" :class="wrapperClass">
    <div class="glow-border" :style="borderStyle">
      <div class="glow-inner">
        <slot />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  colors: {
    type: Array,
    default: () => ['#5b9aff', '#a78bfa', '#34d399'],
  },
  speed: { type: Number, default: 6 },
  borderWidth: { type: Number, default: 2 },
  radius: { type: Number, default: 18 },
  glowIntensity: { type: Number, default: 0.5 },
})

const wrapperClass = computed(() => props.colors.length > 1 ? 'animated-border' : '')

const borderStyle = computed(() => {
  const gradient = props.colors.length > 1
    ? `conic-gradient(from 0deg, ${props.colors.join(', ')}, ${props.colors[0]})`
    : props.colors[0]

  return {
    '--border-width': `${props.borderWidth}px`,
    '--border-radius': `${props.radius}px`,
    '--glow-intensity': props.glowIntensity,
    '--animation-speed': `${props.speed}s`,
    padding: `${props.borderWidth}px`,
    borderRadius: `${props.radius}px`,
    background: gradient,
  }
})
</script>

<style scoped>
.glow-border-wrapper {
  position: relative;
}

.glow-border {
  position: relative;
}

.animated-border .glow-border {
  animation: rotateGradient var(--animation-speed) linear infinite;
}

.glow-inner {
  background: var(--bg-secondary, #111827);
  border-radius: calc(var(--border-radius) - var(--border-width));
  position: relative;
  z-index: 1;
}

.glow-border::after {
  content: '';
  position: absolute;
  inset: calc(var(--border-width) * -3);
  border-radius: calc(var(--border-radius) + var(--border-width) * 2);
  background: inherit;
  filter: blur(20px);
  opacity: var(--glow-intensity);
  z-index: -1;
  pointer-events: none;
}

@keyframes rotateGradient {
  from { --angle: 0deg; }
  to   { --angle: 360deg; }
}

/* Houdini fallback: use transform rotation */
.animated-border .glow-border {
  animation: rotateGradient var(--animation-speed) linear infinite;
}

@keyframes rotateGradient {
  0%   { filter: hue-rotate(0deg); }
  100% { filter: hue-rotate(360deg); }
}
</style>
