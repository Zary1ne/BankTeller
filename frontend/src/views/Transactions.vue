<template>
  <div class="app-layout">
    <Sidebar />
    <main class="main-content" :style="{ marginLeft: sidebarWidth + 'px' }">
      <!-- Page Header -->
      <div class="page-header">
        <div>
          <h1 class="page-title">Transactions</h1>
          <p class="page-desc">Global transaction ledger</p>
        </div>
        <button class="btn btn-secondary" @click="fetchTransactions">
          <svg viewBox="0 0 14 14" class="refresh-svg" :class="{ spinning: refreshing }">
            <path d="M2 7a5 5 0 0 1 5-5 4.8 4.8 0 0 1 4 2.5M12 7a5 5 0 0 1-5 5 4.8 4.8 0 0 1-4-2.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/>
            <polyline points="12,2 12,5 9,5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <polyline points="2,12 2,9 5,9" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          Refresh
        </button>
      </div>

      <!-- Filter Bar -->
      <div class="filter-bar">
        <span class="filter-count">{{ filteredTransactions.length }} entries</span>
        <div class="filter-chips">
          <button
            v-for="f in filters"
            :key="f.value"
            class="chip"
            :class="{ active: activeFilter === f.value }"
            @click="activeFilter = f.value"
          >{{ f.label }}</button>
        </div>
      </div>

      <!-- Table Card -->
      <div class="card" v-if="filteredTransactions.length">
        <div class="card-body" style="padding:0;">
          <div class="tx-table">
            <!-- Header -->
            <div class="tx-head">
              <span class="col col-type">Type</span>
              <span class="col col-account">Account</span>
              <span class="col col-amount">Amount</span>
              <span class="col col-balance">Balance</span>
              <span class="col col-desc">Note</span>
              <span class="col col-time">Time</span>
            </div>
            <!-- Rows -->
            <div v-for="tx in filteredTransactions" :key="tx.id" class="tx-row">
              <span class="col col-type">
                <span class="type-chip" :class="tx.type">
                  <svg viewBox="0 0 10 10" class="chip-dot">
                    <circle cx="5" cy="5" r="4" fill="currentColor" stroke="none"/>
                  </svg>
                  {{ typeText[tx.type] }}
                </span>
              </span>
              <span class="col col-account">
                <span class="acc-name">{{ tx.name || '—' }}</span>
                <span class="acc-num">{{ tx.account_number }}</span>
              </span>
              <span class="col col-amount" :class="tx.type === 'deposit' || tx.type === 'transfer_in' ? 'inflow' : 'outflow'">
                {{ tx.type === 'deposit' || tx.type === 'transfer_in' ? '+' : '−' }}¥{{ tx.amount.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}
              </span>
              <span class="col col-balance">¥{{ tx.balance_after.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}</span>
              <span class="col col-desc">
                {{ tx.description || '—' }}
                <span v-if="tx.related_account" class="related-tag">→ {{ tx.related_account }}</span>
              </span>
              <span class="col col-time">{{ tx.created_at }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty -->
      <div v-else class="card">
        <div class="card-body empty-state">
          <svg viewBox="0 0 48 48" class="empty-svg">
            <rect x="8" y="10" width="32" height="28" rx="3" stroke="currentColor" stroke-width="1.4" fill="none"/>
            <line x1="14" y1="19" x2="34" y2="19" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
            <line x1="14" y1="25" x2="20" y2="25" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
          </svg>
          <span>No transactions yet</span>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import Sidebar from '../components/Sidebar.vue'
import { useSidebar } from '../composables/useSidebar'
import { api } from '../api'

const { sidebarWidth } = useSidebar()

const transactions = ref([])
const activeFilter = ref('all')
const refreshing = ref(false)

const filters = [
  { label: 'All', value: 'all' },
  { label: 'Deposit', value: 'deposit' },
  { label: 'Withdrawal', value: 'withdraw' },
  { label: 'Transfer', value: 'transfer' },
]

const typeText = { deposit: 'Deposit', withdraw: 'Withdrawal', transfer_in: 'Transfer In', transfer_out: 'Transfer Out' }

const filteredTransactions = computed(() => {
  if (activeFilter.value === 'all') return transactions.value
  if (activeFilter.value === 'transfer') return transactions.value.filter(t => t.type === 'transfer_in' || t.type === 'transfer_out')
  return transactions.value.filter(t => t.type === activeFilter.value)
})

async function fetchTransactions() {
  refreshing.value = true
  try {
    const res = await api.getAllTransactions(500)
    if (res.success) transactions.value = res.data
  } catch (e) { console.error('Failed to load transactions:', e) }
  finally { setTimeout(() => { refreshing.value = false }, 400) }
}

onMounted(fetchTransactions)
</script>

<style scoped>
.app-layout { display: flex; min-height: 100vh; }

.main-content {
  flex: 1; transition: margin-left 0.4s cubic-bezier(0.16,1,0.3,1);
  padding: 40px 48px; width: 100%;
}

/* ---- Header ---- */
.page-header {
  display: flex; align-items: flex-start;
  justify-content: space-between; gap: 16px;
  margin-bottom: 24px;
}
.page-title {
  font-size: 1.875rem; font-weight: 700;
  letter-spacing: -0.025em; color: var(--text-primary);
}
.page-desc {
  margin-top: 4px; font-size: 0.875rem;
  color: var(--text-tertiary);
}
.refresh-svg { width: 14px; height: 14px; }
.refresh-svg.spinning { animation: spin 0.6s linear; }

/* ---- Filter ---- */
.filter-bar {
  display: flex; align-items: center;
  justify-content: space-between; gap: 14px;
  margin-bottom: 20px;
}
.filter-count {
  font-size: 0.8125rem; color: var(--text-tertiary); font-weight: 520;
}
.filter-chips { display: flex; gap: 6px; }
.chip {
  padding: 7px 16px;
  border: 1px solid var(--border-default);
  border-radius: 100px; background: transparent;
  color: var(--text-tertiary); font-size: 0.8125rem;
  font-weight: 500; cursor: pointer; font-family: inherit;
  transition: all var(--duration-fast);
}
.chip:hover { border-color: var(--border-strong); color: var(--text-secondary); }
.chip.active {
  background: var(--accent-soft); border-color: rgba(0,122,255,0.3); color: var(--accent);
}

/* ---- Card ---- */
.card {
  background: var(--bg-elevated);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}
.card-body { padding: 0; }

/* ---- Table ---- */
.tx-head {
  display: flex; align-items: center; gap: 12px;
  padding: 14px 24px;
  border-bottom: 1px solid var(--border-subtle);
  font-size: 0.6875rem; color: var(--text-muted);
  text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600;
}
.tx-row {
  display: flex; align-items: center; gap: 12px;
  padding: 16px 24px;
  border-bottom: 1px solid var(--border-hairline);
  font-size: 0.875rem; transition: background var(--duration-fast);
}
.tx-row:last-child { border-bottom: none; }
.tx-row:hover { background: var(--bg-hover); }

.col { flex-shrink: 0; }
.col-type    { width: 90px; }
.col-account { width: 140px; }
.col-amount  { width: 140px; text-align: right; }
.col-balance { width: 140px; text-align: right; }
.col-desc    { flex: 1; min-width: 120px; }
.col-time    { width: 150px; text-align: right; }

/* Type chip */
.type-chip {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 10px; border-radius: 100px;
  font-size: 0.75rem; font-weight: 550;
}
.type-chip.deposit      { background: var(--green-soft);  color: var(--green);  }
.type-chip.withdraw     { background: var(--red-soft);    color: var(--red);    }
.type-chip.transfer_in  { background: var(--violet-soft); color: var(--violet); }
.type-chip.transfer_out { background: var(--amber-soft);  color: var(--amber);  }
.chip-dot { width: 8px; height: 8px; flex-shrink: 0; }

.acc-name { font-weight: 520; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.acc-num {
  font-size: 0.6875rem; color: var(--text-muted);
  font-family: 'SF Mono', 'Fira Code', monospace;
}

.col-amount { font-weight: 650; font-variant-numeric: tabular-nums; }
.col-amount.inflow  { color: var(--green); }
.col-amount.outflow { color: var(--red); }

.col-balance { font-variant-numeric: tabular-nums; color: var(--text-secondary); }

.col-desc {
  color: var(--text-secondary); white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis;
}
.related-tag {
  color: var(--text-tertiary); font-size: 0.75rem; margin-left: 6px;
  font-family: 'SF Mono', 'Fira Code', monospace;
  background: var(--bg-hover); padding: 2px 6px; border-radius: 4px;
}

.col-time { color: var(--text-muted); font-size: 0.8125rem; }

/* ---- Empty ---- */
.empty-state {
  display: flex; flex-direction: column; align-items: center;
  gap: 14px; padding: 80px 24px; color: var(--text-muted); font-size: 0.875rem;
}
.empty-svg { width: 48px; height: 48px; opacity: 0.3; }

/* ---- Spin ---- */
@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 768px) {
  .main-content { margin-left: 68px; padding: 24px 20px; }
  .col-account, .col-balance, .col-time { display: none; }
  .tx-row { gap: 8px; }
}
</style>
