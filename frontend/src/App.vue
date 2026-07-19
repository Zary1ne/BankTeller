<template>
  <div>
    <router-view v-slot="{ Component, route }">
      <transition
        :name="route.meta.transition || 'page-fade'"
        mode="out-in"
        @before-enter="onBeforeEnter"
        @after-enter="onAfterEnter"
      >
        <div :key="route.path" class="page-wrapper">
          <component :is="Component" />
        </div>
      </transition>
    </router-view>

    <!-- AI Agent Panel: visible on all pages except login -->
    <AIPanel v-if="showAI" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AIPanel from './components/AIPanel.vue'

const route = useRoute()
const showAI = computed(() => route.path !== '/login')

function onBeforeEnter(el) {
  el.style.willChange = 'opacity, transform'
}

function onAfterEnter(el) {
  el.style.willChange = 'auto'
}
</script>

<style>
/* Page transition: fade + subtle slide */
.page-fade-enter-active {
  transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}
.page-fade-leave-active {
  transition: all 0.2s cubic-bezier(0.4, 0, 1, 1);
}
.page-fade-enter-from {
  opacity: 0;
  transform: translateY(20px) scale(0.98);
  filter: blur(4px);
}
.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-12px);
}

.page-wrapper {
  min-height: 100vh;
}

@keyframes fluidShift {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

@keyframes subtlePulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

@keyframes glowPulse {
  0%, 100% { box-shadow: 0 0 20px rgba(0, 122, 255, 0.1); }
  50% { box-shadow: 0 0 40px rgba(0, 122, 255, 0.2); }
}

.stagger-list > * {
  opacity: 0;
  animation: staggerItemIn 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
.stagger-list > *:nth-child(1)  { animation-delay: 0ms; }
.stagger-list > *:nth-child(2)  { animation-delay: 50ms; }
.stagger-list > *:nth-child(3)  { animation-delay: 100ms; }
.stagger-list > *:nth-child(4)  { animation-delay: 150ms; }
.stagger-list > *:nth-child(5)  { animation-delay: 200ms; }
.stagger-list > *:nth-child(6)  { animation-delay: 250ms; }
.stagger-list > *:nth-child(7)  { animation-delay: 300ms; }
.stagger-list > *:nth-child(8)  { animation-delay: 350ms; }
.stagger-list > *:nth-child(9)  { animation-delay: 400ms; }
.stagger-list > *:nth-child(10) { animation-delay: 450ms; }

@keyframes staggerItemIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}
</style>
