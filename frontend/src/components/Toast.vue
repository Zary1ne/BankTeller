<template>
  <teleport to="body">
    <transition name="fade">
      <div v-if="visible" class="toast-container">
        <div class="toast" :class="type">
          <svg viewBox="0 0 18 18" class="toast-svg">
            <!-- Success check -->
            <g v-if="type === 'success'">
              <circle cx="9" cy="9" r="8" stroke="currentColor" stroke-width="1.6" fill="none"/>
              <path d="M5 9.5 l2.5 2.5 l5-5" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            </g>
            <!-- Error X -->
            <g v-else-if="type === 'error'">
              <circle cx="9" cy="9" r="8" stroke="currentColor" stroke-width="1.6" fill="none"/>
              <line x1="5.8" y1="5.8" x2="12.2" y2="12.2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
              <line x1="12.2" y1="5.8" x2="5.8" y2="12.2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
            </g>
            <!-- Info i -->
            <g v-else>
              <circle cx="9" cy="9" r="8" stroke="currentColor" stroke-width="1.6" fill="none"/>
              <line x1="9" y1="5.5" x2="9" y2="9.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
              <circle cx="9" cy="12.5" r="1" fill="currentColor" stroke="none"/>
            </g>
          </svg>
          <span class="toast-msg">{{ message }}</span>
        </div>
      </div>
    </transition>
  </teleport>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  message: String,
  type: { type: String, default: 'success' },
  show: Boolean,
})

const visible = ref(false)

watch(() => props.show, (val) => {
  if (val) {
    visible.value = true
    setTimeout(() => { visible.value = false }, 2600)
  }
})
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 28px;
  right: 28px;
  z-index: 9999;
  pointer-events: none;
}

.toast {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 22px;
  border-radius: var(--radius);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid;
  font-size: 0.875rem;
  font-weight: 520;
  box-shadow: var(--shadow-lg);
  animation: toastSlideIn 0.35s var(--ease-spring);
}

.toast-svg {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
}

.toast.success {
  background: rgba(52, 199, 89, 0.12);
  border-color: rgba(52, 199, 89, 0.2);
  color: var(--green);
}
.toast.error {
  background: rgba(255, 59, 48, 0.1);
  border-color: rgba(255, 59, 48, 0.18);
  color: var(--red);
}
.toast.info {
  background: rgba(0, 122, 255, 0.1);
  border-color: rgba(0, 122, 255, 0.18);
  color: var(--accent);
}

@keyframes toastSlideIn {
  from { opacity: 0; transform: translateX(24px) scale(0.95); }
  to   { opacity: 1; transform: translateX(0) scale(1); }
}
</style>
