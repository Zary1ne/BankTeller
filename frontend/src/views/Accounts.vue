<template>
  <div class="app-layout">
    <Sidebar />
    <main class="main-content" :style="{ marginLeft: sidebarWidth + 'px' }">
      <!-- Page Header -->
      <div class="page-header">
        <div>
          <h1 class="page-title">Accounts</h1>
          <p class="page-desc">Open &middot; Search &middot; Manage</p>
        </div>
        <button class="btn btn-primary" @click="showCreateModal = true">
          <svg viewBox="0 0 14 14" class="btn-icon">
            <line x1="7" y1="2" x2="7" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="2" y1="7" x2="12" y2="7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          New Account
        </button>
      </div>

      <!-- Search -->
      <div class="search-bar">
        <svg viewBox="0 0 16 16" class="search-icon">
          <circle cx="7" cy="7" r="4.5" stroke="currentColor" stroke-width="1.6" fill="none"/>
          <line x1="10.5" y1="10.5" x2="14" y2="14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
        </svg>
        <input
          v-model="search"
          class="search-input"
          type="text"
          placeholder="Search name or account number..."
          @input="fetchAccounts"
        />
      </div>

      <!-- Account List -->
      <div v-if="filteredAccounts.length" class="card">
        <div class="card-body" style="padding: 0;">
          <div
            v-for="acc in filteredAccounts"
            :key="acc.id"
            class="account-row"
            @click="router.push(`/accounts/${acc.id}`)"
          >
            <div class="acc-main">
              <div class="acc-avatar">{{ acc.name?.charAt(0) }}</div>
              <div class="acc-info">
                <span class="acc-name">{{ acc.name }}</span>
                <span class="acc-number">{{ formatCard(acc.account_number) }}</span>
              </div>
              <div class="acc-balance">
                <span class="balance-amount">¥{{ acc.balance.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}</span>
              </div>
              <span class="badge" :class="acc.is_locked ? 'badge-red' : 'badge-green'">
                {{ acc.is_locked ? 'Locked' : 'Active' }}
              </span>
              <div class="acc-actions" @click.stop>
                <button v-if="!acc.is_locked" class="btn btn-sm btn-ghost" @click="handleLock(acc)" title="Lock account">
                  <svg viewBox="0 0 14 14" class="btn-icon">
                    <rect x="2.5" y="6" width="9" height="6" rx="1.5" stroke="currentColor" stroke-width="1.5" fill="none"/>
                    <path d="M4.5 6V3.5a2.5 2.5 0 1 1 5 0V6" stroke="currentColor" stroke-width="1.5" fill="none" stroke-linecap="round"/>
                  </svg>
                  Lock
                </button>
                <button v-else class="btn btn-sm btn-success" @click="handleUnlock(acc)" title="Unlock account">
                  <svg viewBox="0 0 14 14" class="btn-icon">
                    <rect x="2.5" y="6" width="9" height="6" rx="1.5" stroke="currentColor" stroke-width="1.5" fill="none"/>
                    <path d="M4.5 6V3.5a2.5 2.5 0 1 1 5 0" stroke="currentColor" stroke-width="1.5" fill="none" stroke-linecap="round"/>
                  </svg>
                  Unlock
                </button>
                <button class="btn btn-sm btn-danger" @click="confirmClose(acc)" title="Close account">
                  <svg viewBox="0 0 14 14" class="btn-icon">
                    <line x1="3" y1="7" x2="11" y2="7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
                  </svg>
                  Close
                </button>
              </div>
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
            <line x1="14" y1="25" x2="28" y2="25" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
          </svg>
          <span>No accounts yet</span>
          <button class="btn btn-secondary btn-sm" @click="showCreateModal = true">Create your first account</button>
        </div>
      </div>
    </main>

    <!-- Create Modal -->
    <transition name="fade">
      <div class="modal-overlay" v-if="showCreateModal" @click.self="showCreateModal = false">
        <div class="modal-card">
          <div class="modal-header">
            <h3>Open New Account</h3>
            <button class="modal-close" @click="showCreateModal = false">
              <svg viewBox="0 0 14 14" class="close-svg">
                <line x1="2" y1="2" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <line x1="12" y1="2" x2="2" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
          <form class="modal-body" @submit.prevent="handleCreate">
            <div class="input-group">
              <label class="input-label">Full Name</label>
              <input v-model="createForm.name" class="input-field" required placeholder="Account holder name" />
            </div>
            <div class="input-group">
              <label class="input-label">ID Number</label>
              <input v-model="createForm.id_card" class="input-field" required placeholder="Government-issued ID" maxlength="20" />
            </div>
            <div class="input-group">
              <label class="input-label">Phone</label>
              <input v-model="createForm.phone" class="input-field" placeholder="Optional" maxlength="20" />
            </div>
            <div class="input-group">
              <label class="input-label">Initial Deposit</label>
              <input v-model.number="createForm.initial_deposit" class="input-field" type="number" step="0.01" min="0" placeholder="0.00" />
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="showCreateModal = false">Cancel</button>
              <button type="submit" class="btn btn-primary" :disabled="creating">
                {{ creating ? 'Processing...' : 'Create Account' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </transition>

    <!-- Confirm Close Modal -->
    <transition name="fade">
      <div class="modal-overlay" v-if="closeTarget" @click.self="closeTarget = null">
        <div class="modal-card modal-sm">
          <div class="modal-header">
            <h3 class="text-red">Close Account</h3>
          </div>
          <div class="modal-body">
            <p class="confirm-text">
              Are you sure you want to close the account for <strong>{{ closeTarget.name }}</strong>?
            </p>
            <p class="confirm-meta"><code>{{ closeTarget.account_number }}</code></p>
            <p class="confirm-warn">This action cannot be undone. The account balance will be cleared.</p>
            <div class="modal-footer">
              <button class="btn btn-secondary" @click="closeTarget = null">Cancel</button>
              <button class="btn btn-danger" @click="handleClose">Confirm</button>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <Toast :message="toast.msg" :type="toast.type" :show="toast.show" />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import Sidebar from '../components/Sidebar.vue'
import Toast from '../components/Toast.vue'
import { useSidebar } from '../composables/useSidebar'
import { api } from '../api'

const { sidebarWidth } = useSidebar()

const router = useRouter()
const accounts = ref([])
const search = ref('')
const showCreateModal = ref(false)
const creating = ref(false)
const closeTarget = ref(null)
const toast = reactive({ msg: '', type: 'success', show: false })

function formatCard(num) {
  if (!num) return ''
  return num.replace(/(\d{4})(?=\d)/g, '$1 ')
}

function showToast(msg, type = 'success') {
  Object.assign(toast, { msg, type, show: true })
  setTimeout(() => { toast.show = false }, 100)
}

const filteredAccounts = computed(() => {
  if (!search.value) return accounts.value
  const kw = search.value.toLowerCase()
  return accounts.value.filter(a => a.name?.toLowerCase().includes(kw) || a.account_number?.includes(kw))
})

const createForm = reactive({ name: '', id_card: '', phone: '', initial_deposit: 0 })

async function fetchAccounts() {
  try { const res = await api.getAccounts(search.value); if (res.success) accounts.value = res.data }
  catch (e) { showToast('Failed to load accounts', 'error') }
}

async function handleCreate() {
  creating.value = true
  try {
    const res = await api.createAccount({ ...createForm })
    if (res.success) {
      showToast(`Account created! No. ${res.data.account_number}`)
      showCreateModal.value = false
      Object.assign(createForm, { name: '', id_card: '', phone: '', initial_deposit: 0 })
      await fetchAccounts()
    }
  } catch (e) { showToast(e.message || 'Failed to create account', 'error') }
  finally { creating.value = false }
}

async function handleLock(acc) {
  try { await api.lockAccount(acc.id); showToast(`Account ${acc.account_number} locked`); await fetchAccounts() }
  catch (e) { showToast('Failed to lock account', 'error') }
}

async function handleUnlock(acc) {
  try { await api.unlockAccount(acc.id); showToast(`Account ${acc.account_number} unlocked`); await fetchAccounts() }
  catch (e) { showToast('Failed to unlock account', 'error') }
}

function confirmClose(acc) { closeTarget.value = acc }

async function handleClose() {
  try { await api.closeAccount(closeTarget.value.id); showToast('Account closed'); closeTarget.value = null; await fetchAccounts() }
  catch (e) { showToast('Failed to close account', 'error') }
}

onMounted(fetchAccounts)
</script>

<style scoped>
.app-layout { display: flex; min-height: 100vh; }

.main-content {
  flex: 1; transition: margin-left 0.4s cubic-bezier(0.16,1,0.3,1);
  padding: 40px 48px; width: 100%;
}

/* ---- Page Header ---- */
.page-header {
  display: flex; align-items: flex-start;
  justify-content: space-between; gap: 16px;
  margin-bottom: 28px;
}
.page-title {
  font-size: 1.875rem; font-weight: 700;
  letter-spacing: -0.025em; color: var(--text-primary);
}
.page-desc {
  margin-top: 4px; font-size: 0.875rem;
  color: var(--text-tertiary);
}

/* ---- Search ---- */
.search-bar { position: relative; margin-bottom: 24px; }
.search-icon {
  position: absolute; left: 14px; top: 50%;
  transform: translateY(-50%); width: 16px; height: 16px;
  color: var(--text-muted); pointer-events: none;
}
.search-input {
  width: 100%; max-width: 440px;
  padding: 10px 14px 10px 42px;
  background: var(--bg-input); border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm); color: var(--text-primary);
  font-size: 0.875rem; outline: none; transition: all var(--duration);
}
.search-input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 4px var(--accent-soft);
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

/* ---- Account Row ---- */
.account-row {
  cursor: pointer;
  transition: background var(--duration-fast);
  border-bottom: 1px solid var(--border-hairline);
}
.account-row:last-child { border-bottom: none; }
.account-row:hover { background: var(--bg-hover); }

.acc-main {
  display: flex; align-items: center; gap: 18px;
  padding: 18px 24px;
}
.acc-avatar {
  width: 40px; height: 40px;
  border-radius: var(--radius-sm);
  background: var(--accent-soft); color: var(--accent);
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.9375rem; flex-shrink: 0;
}
.acc-info { flex: 1.2; min-width: 0; }
.acc-name { font-weight: 600; font-size: 0.9375rem; color: var(--text-primary); }
.acc-number {
  font-size: 0.8125rem; color: var(--text-tertiary);
  font-family: 'SF Mono', 'Fira Code', monospace; letter-spacing: 0.06em;
  display: block; margin-top: 2px;
}
.acc-balance { flex: 1; text-align: right; }
.balance-amount { font-size: 1.0625rem; font-weight: 650; }
.acc-actions { display: flex; gap: 6px; flex-shrink: 0; }

.btn-icon { width: 14px; height: 14px; }

/* ---- Empty ---- */
.empty-state {
  display: flex; flex-direction: column; align-items: center;
  gap: 14px; padding: 60px 24px; text-align: center;
  color: var(--text-muted); font-size: 0.875rem;
}
.empty-svg { width: 48px; height: 48px; opacity: 0.3; }

/* ---- Modal ---- */
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.3); backdrop-filter: blur(4px);
  display: flex; align-items: center; justify-content: center;
  z-index: 200; padding: 24px;
}
.modal-card {
  width: 100%; max-width: 460px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  animation: modalIn 0.25s var(--ease-spring);
}
.modal-sm { max-width: 400px; }

@keyframes modalIn {
  from { opacity: 0; transform: translateY(12px) scale(0.97); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.modal-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 22px 26px 0;
}
.modal-header h3 { font-size: 1.125rem; font-weight: 620; }
.text-red { color: var(--red); }
.modal-close {
  background: none; border: none; color: var(--text-muted);
  cursor: pointer; padding: 6px; border-radius: var(--radius-xs);
  transition: all var(--duration-fast);
}
.modal-close:hover { color: var(--text-primary); background: var(--bg-hover); }
.close-svg { width: 14px; height: 14px; }

.modal-body {
  padding: 20px 26px 26px;
  display: flex; flex-direction: column; gap: 18px;
}
.modal-footer {
  display: flex; justify-content: flex-end; gap: 10px; margin-top: 4px;
}
.confirm-text { font-size: 0.9375rem; line-height: 1.6; }
.confirm-meta { margin-top: -12px; }
.confirm-meta code {
  font-family: 'SF Mono', 'Fira Code', monospace;
  font-size: 0.8125rem; color: var(--text-secondary);
}
.confirm-warn {
  font-size: 0.8125rem; color: var(--amber);
  margin-top: -6px;
}

@media (max-width: 768px) {
  .main-content { margin-left: 68px; padding: 24px 20px; }
  .acc-main { flex-wrap: wrap; gap: 12px; }
  .acc-actions { width: 100%; justify-content: flex-end; }
}
</style>
