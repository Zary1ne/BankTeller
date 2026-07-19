<template>
  <aside class="sidebar" :class="{ collapsed: isCollapsed }">
    <!-- Brand -->
    <div class="sidebar-brand">
      <div class="brand-mark">
        <svg viewBox="0 0 36 36" fill="none" class="brand-svg">
          <rect x="2" y="8" width="32" height="22" rx="5" stroke="currentColor" stroke-width="2.2" fill="none"/>
          <path d="M2 16h32" stroke="currentColor" stroke-width="2.2"/>
          <line x1="18" y1="16" x2="18" y2="30" stroke="currentColor" stroke-width="2.2"/>
          <circle cx="12" cy="22" r="1.5" fill="currentColor" stroke="none"/>
          <circle cx="24" cy="22" r="1.5" fill="currentColor" stroke="none"/>
        </svg>
      </div>
      <transition name="fade">
        <div v-if="!isCollapsed" class="brand-text">
          <span class="brand-name">Zary1ne</span>
          <span class="brand-sub">Bank Teller</span>
        </div>
      </transition>
    </div>

    <div class="sidebar-divider"></div>

    <!-- Navigation -->
    <nav class="sidebar-nav">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="nav-item"
        :class="{ active: isActive(item.path) }"
        :title="isCollapsed ? item.label : ''"
      >
        <span class="nav-icon" v-html="item.icon"></span>
        <transition name="fade">
          <span v-if="!isCollapsed" class="nav-label">{{ item.label }}</span>
        </transition>
        <!-- Active dot -->
        <span v-if="isActive(item.path)" class="nav-dot"></span>
      </router-link>
    </nav>

    <!-- Footer -->
    <div class="sidebar-footer">
      <div class="sidebar-divider"></div>

      <button class="footer-action" @click="toggle()">
        <svg viewBox="0 0 16 16" class="action-svg" :class="{ flipped: !isCollapsed }">
          <path d="M10.5 2 L4.5 8 l6 6" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <transition name="fade">
          <span v-if="!isCollapsed" class="action-label">Collapse</span>
        </transition>
      </button>

      <div class="footer-row">
        <div class="admin-info">
          <div class="admin-avatar">{{ adminInitial }}</div>
          <transition name="fade">
            <span v-if="!isCollapsed" class="admin-name">{{ adminName }}</span>
          </transition>
        </div>
        <button class="footer-action logout-action" @click="handleLogout" :title="isCollapsed ? 'Sign Out' : ''">
          <svg viewBox="0 0 16 16" class="action-svg">
            <path d="M6 2 H3 v12 h3 M11 4.5 L14 8 l-3 3.5 M14 8 H5" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <transition name="fade">
            <span v-if="!isCollapsed" class="action-label">Sign Out</span>
          </transition>
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useSidebar } from '../composables/useSidebar'

const router = useRouter()
const route = useRoute()
const { isCollapsed, toggle } = useSidebar()

const adminName = ref('Admin')
const adminInitial = computed(() => adminName.value?.charAt(0)?.toUpperCase() || 'A')

onMounted(() => {
  const saved = localStorage.getItem('admin')
  if (saved) {
    try { adminName.value = JSON.parse(saved).username || 'Admin' }
    catch { adminName.value = 'Admin' }
  }
  const mq = window.matchMedia('(max-width: 768px)')
  if (mq.matches) isCollapsed.value = true
  mq.onchange = (e) => { isCollapsed.value = e.matches }
})

const navItems = [
  {
    path: '/dashboard',
    label: 'Dashboard',
    icon: `<svg viewBox="0 0 18 18"><rect x="1" y="1" width="7" height="7" rx="1.4" stroke="currentColor" stroke-width="1.6" fill="none"/><rect x="10" y="1" width="7" height="4" rx="1.4" stroke="currentColor" stroke-width="1.6" fill="none"/><rect x="10" y="7" width="3" height="10" rx="1.4" stroke="currentColor" stroke-width="1.6" fill="none"/><rect x="15" y="7" width="2" height="10" rx="1" stroke="currentColor" stroke-width="1.6" fill="none"/><rect x="1" y="10" width="7" height="7" rx="1.4" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>`
  },
  {
    path: '/accounts',
    label: 'Accounts',
    icon: `<svg viewBox="0 0 18 18"><circle cx="6" cy="5.5" r="2.3" stroke="currentColor" stroke-width="1.6" fill="none"/><path d="M1.5 15.5c0-2.5 2-4.5 4.5-4.5s4.5 2 4.5 4.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/><circle cx="13.5" cy="6" r="2" stroke="currentColor" stroke-width="1.6" fill="none"/><path d="M10 14.5c0-2 1.5-3.5 3.5-3.5s3.5 1.5 3.5 3.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/></svg>`
  },
  {
    path: '/transactions',
    label: 'Transactions',
    icon: `<svg viewBox="0 0 18 18"><rect x="1.5" y="2" width="15" height="14" rx="2" stroke="currentColor" stroke-width="1.6" fill="none"/><line x1="5" y1="6" x2="13" y2="6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><line x1="5" y1="9.5" x2="13" y2="9.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><line x1="5" y1="13" x2="10" y2="13" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`
  },
]

function isActive(path) {
  if (path === '/accounts') return route.path.startsWith('/accounts')
  return route.path === path
}

function handleLogout() {
  localStorage.removeItem('admin')
  router.push('/login')
}
</script>

<style scoped>
.sidebar {
  position: fixed;
  left: 0; top: 0; bottom: 0;
  width: 244px;
  background: rgba(245, 245, 247, 0.72);
  backdrop-filter: saturate(180%) blur(40px);
  -webkit-backdrop-filter: saturate(180%) blur(40px);
  border-right: 1px solid rgba(0,0,0,0.06);
  display: flex;
  flex-direction: column;
  z-index: 100;
  transition: width var(--duration-slow) var(--ease-out-expo);
  overflow: hidden;
}

.sidebar.collapsed { width: 68px; }

/* Brand */
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 14px;
}

.brand-mark {
  width: 34px; height: 34px;
  border-radius: var(--radius-xs);
  background: var(--accent-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--accent);
  flex-shrink: 0;
}

.brand-svg { width: 19px; height: 19px; }

.brand-text {
  display: flex; flex-direction: column; gap: 0;
  overflow: hidden;
}

.brand-name {
  font-size: 1rem;
  font-weight: 650;
  letter-spacing: -0.015em;
  line-height: 1.2;
  white-space: nowrap;
  color: var(--text-primary);
}

.brand-sub {
  font-size: 0.625rem;
  color: var(--text-tertiary);
  font-weight: 520;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

/* Divider */
.sidebar-divider {
  height: 1px;
  background: var(--border-hairline);
  margin: 0 14px;
}

/* Navigation */
.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 12px 10px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 9px 12px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  text-decoration: none;
  transition: all var(--duration) var(--ease-out-expo);
  white-space: nowrap;
  position: relative;
  font-size: 0.875rem;
  font-weight: 480;
}

.nav-item:hover {
  color: var(--text-primary);
  background: var(--bg-hover);
}

.nav-item.active {
  color: var(--accent);
  background: var(--accent-subtle);
  font-weight: 550;
}

.nav-icon {
  width: 20px; height: 20px;
  flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  opacity: 0.7;
}
.nav-item.active .nav-icon { opacity: 1; }
.nav-icon :deep(svg) { width: 18px; height: 18px; display: block; }

.nav-dot {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  width: 5px; height: 5px;
  border-radius: 50%;
  background: var(--accent);
}

/* Footer */
.sidebar-footer {
  padding: 0 0 10px 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.footer-action {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 7px 14px;
  margin: 0 10px;
  background: none;
  border: none;
  border-radius: var(--radius-sm);
  color: var(--text-tertiary);
  cursor: pointer;
  font-size: 0.8125rem;
  font-family: inherit;
  transition: all var(--duration-fast);
}

.footer-action:hover {
  color: var(--text-primary);
  background: var(--bg-hover);
}

.action-svg {
  width: 16px; height: 16px;
  flex-shrink: 0;
  transition: transform var(--duration) var(--ease-out-expo);
}
.action-svg.flipped { transform: rotate(180deg); }

.logout-action:hover {
  color: var(--red);
  background: var(--red-soft);
}

.footer-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 10px;
  gap: 4px;
}

.admin-info {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 4px;
  min-width: 0;
}

.admin-avatar {
  width: 28px; height: 28px;
  border-radius: 50%;
  background: var(--accent-soft);
  color: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 650;
  font-size: 0.75rem;
  flex-shrink: 0;
}

.admin-name {
  font-size: 0.8125rem;
  color: var(--text-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Responsive */
@media (max-width: 768px) {
  .sidebar { width: 68px; }
  .sidebar:not(.collapsed) {
    width: 244px;
    box-shadow: var(--shadow-xl);
  }
}
</style>
