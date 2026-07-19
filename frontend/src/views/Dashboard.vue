<template>
  <div class="app-layout">
    <Sidebar />
    <main class="main-content" :style="{ marginLeft: sidebarWidth + 'px' }">
      <ParticleBackground />

      <!-- Page Header -->
      <ScrollReveal :delay="0">
        <div class="page-header">
          <div class="header-title-row">
            <h2 class="page-title">Dashboard</h2>
            <div class="live-indicator">
              <span class="live-dot"></span>
              <span class="live-text">Live</span>
            </div>
          </div>
          <p class="page-desc">System overview</p>
        </div>
      </ScrollReveal>

      <!-- Stats Grid -->
      <div class="stats-grid">
        <ScrollReveal v-for="(stat, i) in statCards" :key="i" :delay="i * 80">
          <AuroraGradientCard
            :colors="stat.auroraColors"
            :speed="8"
          >
            <div class="stat-card-inner">
              <div class="stat-top">
                <span class="stat-label">{{ stat.label }}</span>
                <span class="stat-icon" v-html="stat.icon"></span>
              </div>
              <div class="stat-body">
                <div class="stat-value-row">
                  <span class="stat-value" :class="{ currency: stat.format === 'currency' }">
                    <AnimatedCounter
                      :value="stat.value"
                      :format="stat.format"
                      :duration="1800"
                    />
                  </span>
                  <SparklineChart
                    :data="stat.sparkline"
                    :width="72"
                    :height="28"
                    :accentColor="stat.accentHex"
                    :barCount="7"
                  />
                </div>
              </div>
              <div v-if="stat.sub" class="stat-sub">{{ stat.sub }}</div>
            </div>
          </AuroraGradientCard>
        </ScrollReveal>
      </div>

      <!-- Recent Activity -->
      <ScrollReveal :delay="320">
        <div class="card recent-section">
          <div class="card-header">
            <h3 class="section-title">Recent Activity</h3>
            <router-link to="/transactions" class="section-link">
              View All
              <svg viewBox="0 0 12 12" class="link-arrow">
                <path d="M4 2 l4 4 l-4 4" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </router-link>
          </div>
          <div class="card-body" style="padding:0;">
            <div v-if="transactions.length">
              <div
                v-for="(tx, idx) in transactions.slice(0, 6)"
                :key="tx.id"
                class="recent-item"
                :style="{ animationDelay: `${idx * 60}ms` }"
              >
                <div class="tx-type-icon" :class="tx.type">
                  <svg viewBox="0 0 14 14" class="tx-type-svg">
                    <g v-if="tx.type === 'deposit'">
                      <path d="M7 2.5v9M3.5 6L7 2.5 10.5 6" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                    <g v-else-if="tx.type === 'withdraw'">
                      <path d="M7 11.5v-9M3.5 8L7 11.5 10.5 8" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                    <g v-else-if="tx.type === 'transfer_in'">
                      <path d="M10 4.5v5H5M3 11l7-7" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                    <g v-else>
                      <path d="M4 9.5v-5h5M11 3l-7 7" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                  </svg>
                </div>
                <div class="tx-info">
                  <span class="tx-name">{{ tx.name || tx.account_number || '—' }}</span>
                  <span class="tx-desc">{{ tx.description || typeLabel[tx.type] }}</span>
                </div>
                <span class="tx-amount" :class="tx.type === 'deposit' || tx.type === 'transfer_in' ? 'inflow' : 'outflow'">
                  {{ tx.type === 'deposit' || tx.type === 'transfer_in' ? '+' : '−' }}¥{{ tx.amount.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}
                </span>
                <span class="tx-time">{{ formatTime(tx.created_at) }}</span>
              </div>
            </div>
            <div v-else class="empty-state">
              <svg viewBox="0 0 40 40" class="empty-svg">
                <rect x="6" y="8" width="28" height="24" rx="3" stroke="currentColor" stroke-width="1.5" fill="none"/>
                <line x1="12" y1="16" x2="28" y2="16" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
              </svg>
              <span>No transactions yet</span>
            </div>
          </div>
        </div>
      </ScrollReveal>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import Sidebar from '../components/Sidebar.vue'
import ParticleBackground from '../components/ParticleBackground.vue'
import AuroraGradientCard from '../components/AuroraGradientCard.vue'
import AnimatedCounter from '../components/AnimatedCounter.vue'
import SparklineChart from '../components/SparklineChart.vue'
import ScrollReveal from '../components/ScrollReveal.vue'
import { useSidebar } from '../composables/useSidebar'
import { api } from '../api'

const { sidebarWidth } = useSidebar()

const stats = ref({ total_accounts: 0, total_balance: 0, total_transactions: 0, today_transactions: 0 })
const transactions = ref([])
const today = new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', weekday: 'short' })

const typeLabel = { deposit: 'Deposit', withdraw: 'Withdrawal', transfer_in: 'Transfer In', transfer_out: 'Transfer Out' }

function formatTime(t) {
  if (!t) return ''
  return t.slice(11, 16) || t.slice(0, 10)
}

const iconAccounts = `<svg viewBox="0 0 18 18"><circle cx="6" cy="5.5" r="2.3" stroke="currentColor" stroke-width="1.6" fill="none"/><path d="M1.5 15.5c0-2.5 2-4.5 4.5-4.5s4.5 2 4.5 4.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/><circle cx="14" cy="6" r="2" stroke="currentColor" stroke-width="1.6" fill="none"/><path d="M10.5 14.5c0-2 1.5-3.5 3.5-3.5s3.5 1.5 3.5 3.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/></svg>`
const iconBalance = `<svg viewBox="0 0 18 18"><circle cx="9" cy="9" r="7" stroke="currentColor" stroke-width="1.6" fill="none"/><line x1="9" y1="5" x2="9" y2="13" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><line x1="5.5" y1="9" x2="12.5" y2="9" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`
const iconTxCount = `<svg viewBox="0 0 18 18"><rect x="1.5" y="4" width="15" height="12" rx="1.5" stroke="currentColor" stroke-width="1.6" fill="none"/><rect x="3" y="1.5" width="12" height="2.5" rx="1" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>`
const iconToday = `<svg viewBox="0 0 18 18"><rect x="2" y="3" width="14" height="13" rx="2" stroke="currentColor" stroke-width="1.6" fill="none"/><line x1="2" y1="8" x2="16" y2="8" stroke="currentColor" stroke-width="1.6"/><line x1="5" y1="1" x2="5" y2="5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`

// Generate random sparkline data (stays consistent once loaded)
const sparkData = {
  accounts: [0.3, 0.5, 0.4, 0.6, 0.55, 0.7, 0.65, 0.8],
  balance: [0.4, 0.45, 0.5, 0.48, 0.55, 0.6, 0.58, 0.7],
  txCount: [0.2, 0.5, 0.3, 0.6, 0.4, 0.7, 0.55, 0.9],
  today: [0.6, 0.4, 0.7, 0.5, 0.65, 0.45, 0.75, 0.55],
}

const statCards = computed(() => [
  {
    label: 'Total Accounts',
    value: stats.value.total_accounts,
    icon: iconAccounts,
    format: 'number',
    auroraColors: ['rgba(0,122,255,0.5)', 'rgba(175,82,222,0.35)', 'rgba(0,122,255,0.3)', 'rgba(0,122,255,0.5)'],
    accentHex: '#007AFF',
    sparkline: sparkData.accounts,
    sub: null,
  },
  {
    label: 'Total Balance',
    value: stats.value.total_balance,
    icon: iconBalance,
    format: 'currency',
    auroraColors: ['rgba(52,199,89,0.45)', 'rgba(0,122,255,0.3)', 'rgba(52,199,89,0.25)', 'rgba(52,199,89,0.45)'],
    accentHex: '#34C759',
    sparkline: sparkData.balance,
    sub: null,
  },
  {
    label: 'Transactions',
    value: stats.value.total_transactions,
    icon: iconTxCount,
    format: 'number',
    auroraColors: ['rgba(175,82,222,0.45)', 'rgba(0,122,255,0.3)', 'rgba(175,82,222,0.25)', 'rgba(175,82,222,0.45)'],
    accentHex: '#AF52DE',
    sparkline: sparkData.txCount,
    sub: null,
  },
  {
    label: 'Today',
    value: stats.value.today_transactions,
    icon: iconToday,
    format: 'number',
    auroraColors: ['rgba(255,149,0,0.4)', 'rgba(255,59,48,0.25)', 'rgba(255,149,0,0.2)', 'rgba(255,149,0,0.4)'],
    accentHex: '#FF9500',
    sparkline: sparkData.today,
    sub: today,
  },
])

onMounted(async () => {
  try {
    const [s, t] = await Promise.all([api.getStatistics(), api.getAllTransactions(100)])
    if (s.success) stats.value = s.data
    if (t.success) transactions.value = t.data
  } catch (e) { console.error('Dashboard load:', e) }
})
</script>

<style scoped>
.app-layout { display: flex; min-height: 100vh; }

.main-content {
  flex: 1; transition: margin-left 0.4s cubic-bezier(0.16,1,0.3,1);
  padding: 40px 48px; width: 100%;
  position: relative;
}

/* Header */
.page-header { margin-bottom: 36px; position: relative; z-index: 1; }

.header-title-row { display: flex; align-items: center; gap: 14px; }

.page-title {
  font-size: 1.875rem; font-weight: 700;
  letter-spacing: -0.025em; color: var(--text-primary);
}

.page-desc {
  margin-top: 4px; font-size: 0.875rem;
  color: var(--text-tertiary);
}

.live-indicator {
  display: flex; align-items: center; gap: 6px;
  padding: 3px 12px; border-radius: 100px;
  background: var(--green-soft); border: 1px solid rgba(52,199,89,0.18);
}
.live-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--green);
  box-shadow: 0 0 8px var(--green-glow);
  animation: pulse-dot 2s ease-in-out infinite;
}
.live-text {
  font-size: 0.6875rem; font-weight: 600;
  color: var(--green); letter-spacing: 0.06em; text-transform: uppercase;
}

/* Stats Grid */
.stats-grid {
  display: grid; grid-template-columns: repeat(4, 1fr);
  gap: 20px; margin-bottom: 36px; position: relative; z-index: 1;
}

/* Stat card inner */
.stat-card-inner {
  padding: 22px 24px;
  background: var(--bg-elevated);
  border-radius: calc(var(--radius-lg) - 2px);
}

.stat-top {
  display: flex; align-items: center;
  justify-content: space-between; margin-bottom: 14px;
}
.stat-label {
  font-size: 0.6875rem; color: var(--text-muted);
  font-weight: 550; letter-spacing: 0.06em; text-transform: uppercase;
}
.stat-icon {
  width: 20px; height: 20px;
  display: flex; align-items: center; justify-content: center;
  color: var(--text-tertiary);
}
.stat-icon :deep(svg) { width: 18px; height: 18px; display: block; }

.stat-body { margin-bottom: 4px; }

.stat-value-row {
  display: flex; align-items: flex-end;
  justify-content: space-between; gap: 12px;
}
.stat-value {
  font-size: 1.75rem; font-weight: 700;
  letter-spacing: -0.025em; line-height: 1.1;
  color: var(--text-primary);
}
.stat-value.currency { font-size: 1.4rem; }

.stat-sub {
  margin-top: 6px; font-size: 0.75rem;
  color: var(--text-muted); font-weight: 480;
}

/* Recent Section */
.recent-section { position: relative; z-index: 1; }
.card {
  background: var(--bg-elevated);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}
.card-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 22px 28px 0;
}
.card-body { padding: 0; }

.section-title { font-size: 1rem; font-weight: 600; }

.section-link {
  display: flex; align-items: center; gap: 5px;
  font-size: 0.8125rem; color: var(--text-tertiary);
  font-weight: 500; transition: color var(--duration-fast);
}
.section-link:hover { color: var(--accent); text-decoration: none; }
.link-arrow { width: 10px; height: 10px; }

/* Transaction list */
.recent-item {
  display: flex; align-items: center; gap: 16px;
  padding: 16px 28px; border-bottom: 1px solid var(--border-hairline);
  transition: background var(--duration-fast);
  opacity: 0;
  animation: staggerIn 0.45s cubic-bezier(0.16,1,0.3,1) forwards;
}
.recent-item:last-child { border-bottom: none; }
.recent-item:hover { background: var(--bg-hover); }

@keyframes staggerIn {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}

.tx-type-icon {
  width: 38px; height: 38px; border-radius: var(--radius-sm);
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.tx-type-icon.deposit,
.tx-type-icon.transfer_in { background: var(--green-soft); color: var(--green); }
.tx-type-icon.withdraw,
.tx-type-icon.transfer_out { background: var(--red-soft); color: var(--red); }
.tx-type-svg { width: 14px; height: 14px; }

.tx-info { flex: 1; min-width: 0; }
.tx-name { font-size: 0.875rem; font-weight: 520; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: block; }
.tx-desc { font-size: 0.75rem; color: var(--text-muted); margin-top: 1px; }

.tx-amount { font-size: 0.9375rem; font-weight: 650; font-variant-numeric: tabular-nums; white-space: nowrap; }
.tx-amount.inflow  { color: var(--green); }
.tx-amount.outflow { color: var(--red); }
.tx-time { font-size: 0.75rem; color: var(--text-muted); white-space: nowrap; width: 48px; text-align: right; }

/* Empty */
.empty-state {
  display: flex; flex-direction: column; align-items: center;
  gap: 12px; padding: 52px 0; color: var(--text-muted);
}
.empty-svg { width: 40px; height: 40px; opacity: 0.35; }
.empty-state span { font-size: 0.875rem; }

/* Responsive */
@media (max-width: 1200px) { .stats-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 768px) {
  .main-content { margin-left: 68px; padding: 24px 20px; }
  .stats-grid { grid-template-columns: 1fr; }
  .stat-value { font-size: 1.5rem; }
}
</style>
