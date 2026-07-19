<template>
  <div class="app-layout">
    <Sidebar />
    <main class="main-content" :style="{ marginLeft: sidebarWidth + 'px' }">
      <!-- Back -->
      <button class="btn btn-ghost back-btn" @click="router.push('/accounts')">
        <svg viewBox="0 0 12 12" class="back-svg">
          <path d="M7.5 2 L3.5 6 l4 4" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        Back to Accounts
      </button>

      <!-- Loading -->
      <div v-if="loading" class="card"><div class="card-body" style="padding:60px;text-align:center;color:var(--text-muted)">Loading...</div></div>

      <template v-if="!loading && account">
        <!-- Profile Card -->
        <div class="card profile-card">
          <div class="card-body" style="padding:28px;">
            <div class="profile-top">
              <div class="profile-avatar">{{ account.name?.charAt(0) }}</div>
              <div class="profile-info">
                <div class="profile-name-row">
                  <h1 class="profile-name">{{ account.name }}</h1>
                  <button class="btn btn-sm btn-ghost edit-btn" @click="openEdit" title="Edit account info">
                    <svg viewBox="0 0 14 14" class="edit-svg">
                      <path d="M2 10.5V12h1.5l7.3-7.3-1.5-1.5L2 10.5z" stroke="currentColor" stroke-width="1.3" fill="none"/>
                      <path d="M10.5 2.5l1.5 1.5" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="round"/>
                    </svg>
                    Edit
                  </button>
                </div>
                <div class="profile-meta-row">
                  <span class="profile-number">{{ account.account_number }}</span>
                  <span class="badge" :class="account.is_locked ? 'badge-red' : 'badge-green'">
                    {{ account.is_locked ? 'Locked' : 'Active' }}
                  </span>
                </div>
              </div>
              <div class="profile-balance">
                <span class="balance-label">Current Balance</span>
                <span class="balance-value">¥{{ account.balance.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}</span>
              </div>
            </div>
            <div class="profile-details">
              <div class="detail-item">
                <span class="detail-label">Account Number</span>
                <span class="detail-value mono">{{ formatCardNum(account.account_number) }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">ID Number</span>
                <span class="detail-value">{{ account.id_card }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Phone</span>
                <span class="detail-value">{{ account.phone || 'N/A' }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Opened</span>
                <span class="detail-value">{{ account.created_at }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Action Cards -->
        <div class="actions-grid" v-if="!account.is_locked">
          <!-- Deposit -->
          <div class="card action-card">
            <div class="card-body" style="padding:24px;">
              <div class="action-header">
                <svg viewBox="0 0 18 18" class="action-icon green">
                  <circle cx="9" cy="9" r="7" stroke="currentColor" stroke-width="1.5" fill="none"/>
                  <line x1="9" y1="5" x2="9" y2="13" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
                  <line x1="5" y1="9" x2="13" y2="9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
                </svg>
                <h3 class="action-title">Deposit</h3>
              </div>
              <form @submit.prevent="handleDeposit" class="action-form">
                <input v-model.number="depositAmount" class="input-field" type="number" step="0.01" min="0.01" placeholder="Amount" required />
                <input v-model="depositDesc" class="input-field" placeholder="Note (optional)" />
                <button class="btn btn-primary btn-sm" type="submit" :disabled="depositing">Deposit</button>
              </form>
            </div>
          </div>

          <!-- Withdraw -->
          <div class="card action-card">
            <div class="card-body" style="padding:24px;">
              <div class="action-header">
                <svg viewBox="0 0 18 18" class="action-icon red">
                  <circle cx="9" cy="9" r="7" stroke="currentColor" stroke-width="1.5" fill="none"/>
                  <line x1="5" y1="9" x2="13" y2="9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
                </svg>
                <h3 class="action-title">Withdraw</h3>
              </div>
              <form @submit.prevent="handleWithdraw" class="action-form">
                <input v-model.number="withdrawAmount" class="input-field" type="number" step="0.01" min="0.01" placeholder="Amount" required />
                <input v-model="withdrawDesc" class="input-field" placeholder="Note (optional)" />
                <button class="btn btn-danger btn-sm" type="submit" :disabled="withdrawing">Withdraw</button>
              </form>
            </div>
          </div>

          <!-- Transfer -->
          <div class="card action-card">
            <div class="card-body" style="padding:24px;">
              <div class="action-header">
                <svg viewBox="0 0 18 18" class="action-icon violet">
                  <path d="M4 14V6.5h7.5M13 4l3 3-3 3" stroke="currentColor" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <h3 class="action-title">Transfer</h3>
              </div>
              <form @submit.prevent="handleTransfer" class="action-form">
                <input v-model="transferTo" class="input-field" placeholder="Recipient account" required />
                <input v-model.number="transferAmount" class="input-field" type="number" step="0.01" min="0.01" placeholder="Amount" required />
                <input v-model="transferDesc" class="input-field" placeholder="Note (optional)" />
                <button class="btn btn-secondary btn-sm" type="submit" :disabled="transferring">Transfer</button>
              </form>
            </div>
          </div>
        </div>

        <!-- Locked Notice -->
        <div v-else class="card locked-card">
          <div class="card-body" style="padding:20px 28px;">
            <div class="locked-notice">
              <svg viewBox="0 0 16 16" class="lock-svg">
                <rect x="2.5" y="6.5" width="11" height="7" rx="1.5" stroke="currentColor" stroke-width="1.5" fill="none"/>
                <path d="M4.5 6.5V4a3.5 3.5 0 1 1 7 0v2.5" stroke="currentColor" stroke-width="1.5" fill="none" stroke-linecap="round"/>
              </svg>
              <span>This account is locked. Unlock it before performing any transactions.</span>
            </div>
          </div>
        </div>

        <!-- Transaction History -->
        <div class="card tx-section">
          <div class="card-header">
            <h3 class="section-title">Transaction History</h3>
          </div>
          <div class="card-body" style="padding:0;">
            <div v-if="transactions.length">
              <div v-for="tx in transactions" :key="tx.id" class="tx-row">
                <div class="tx-type-icon" :class="tx.type">
                  <svg viewBox="0 0 14 14" class="tx-type-svg">
                    <g v-if="tx.type === 'deposit'">
                      <path d="M7 2v10M3.5 5.5L7 2l3.5 3.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                    <g v-else-if="tx.type === 'withdraw'">
                      <path d="M7 12V2M3.5 8.5L7 12l3.5-3.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                    <g v-else-if="tx.type === 'transfer_in'">
                      <path d="M10 4v5.5H4.5M3 11l7.5-7.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                    <g v-else>
                      <path d="M4 10V4.5h5.5M11 3l-7.5 7.5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                  </svg>
                </div>
                <div class="tx-detail">
                  <span class="tx-type-text">{{ typeText[tx.type] }}</span>
                  <span class="tx-desc-text">{{ tx.description }}</span>
                </div>
                <span class="tx-amount" :class="tx.type === 'deposit' || tx.type === 'transfer_in' ? 'inflow' : 'outflow'">
                  {{ tx.type === 'deposit' || tx.type === 'transfer_in' ? '+' : '−' }}¥{{ tx.amount.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}
                </span>
                <span class="tx-after">Balance ¥{{ tx.balance_after.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}</span>
                <span class="tx-time">{{ tx.created_at }}</span>
              </div>
            </div>
            <div v-else class="empty-tx">
              <svg viewBox="0 0 40 40" class="empty-tx-svg">
                <rect x="6" y="8" width="28" height="24" rx="3" stroke="currentColor" stroke-width="1.5" fill="none"/>
                <line x1="12" y1="16" x2="28" y2="16" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
              </svg>
              <span>No transactions yet</span>
            </div>
          </div>
        </div>
      </template>

      <!-- Not found -->
      <div v-if="!loading && !account" class="card">
        <div class="card-body empty-state">
          <span>Account not found or has been closed</span>
          <button class="btn btn-secondary btn-sm" @click="router.push('/accounts')">Back to Accounts</button>
        </div>
      </div>
    </main>

    <!-- Edit Account Modal -->
    <transition name="fade">
      <div class="modal-overlay" v-if="showEditModal" @click.self="showEditModal = false">
        <div class="modal-card">
          <div class="modal-header">
            <h3>Edit Account Info</h3>
            <button class="modal-close" @click="showEditModal = false">
              <svg viewBox="0 0 14 14" class="close-svg">
                <line x1="2" y1="2" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <line x1="12" y1="2" x2="2" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
          <form class="modal-body" @submit.prevent="handleEdit">
            <div class="input-group">
              <label class="input-label">Full Name</label>
              <input v-model="editForm.name" class="input-field" required placeholder="Account holder name" />
            </div>
            <div class="input-group">
              <label class="input-label">Phone</label>
              <input v-model="editForm.phone" class="input-field" placeholder="Phone number" />
            </div>
            <div class="input-group">
              <label class="input-label">ID Number</label>
              <input v-model="editForm.id_card" class="input-field" placeholder="ID card number" maxlength="20" />
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="showEditModal = false">Cancel</button>
              <button type="submit" class="btn btn-primary" :disabled="saving">Save Changes</button>
            </div>
          </form>
        </div>
      </div>
    </transition>

    <Toast :message="toast.msg" :type="toast.type" :show="toast.show" />

    <!-- Security Confirmation Modal (large amount operations) -->
    <transition name="fade">
      <div class="modal-overlay" v-if="securityModal.show" @click.self="cancelSecurity">
        <div class="modal-card security-modal">
          <div class="modal-header security-modal-header">
            <div class="security-icon-wrap">
              <svg viewBox="0 0 24 24" class="security-icon-svg">
                <path d="M12 2L3 7v6c0 5.25 3.83 10.15 9 11 5.17-.85 9-5.75 9-11V7l-9-5z" stroke="currentColor" stroke-width="1.5" fill="none"/>
                <line x1="12" y1="8" x2="12" y2="13" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <circle cx="12" cy="16" r="0.75" fill="currentColor"/>
              </svg>
            </div>
            <h3>Security — Large {{ securityModal.typeText }}</h3>
            <button class="modal-close" @click="cancelSecurity">
              <svg viewBox="0 0 14 14" class="close-svg">
                <line x1="2" y1="2" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <line x1="12" y1="2" x2="2" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
          <div class="modal-body security-modal-body">
            <div class="security-info">
              <div class="security-row">
                <span class="security-label">Operation</span>
                <span class="security-value" :class="securityModal.typeColor">{{ securityModal.typeText }}</span>
              </div>
              <div class="security-row">
                <span class="security-label">Account</span>
                <span class="security-value">{{ account?.name }} ({{ account?.account_number }})</span>
              </div>
              <div v-if="securityModal.type === 'transfer'" class="security-row">
                <span class="security-label">Recipient</span>
                <span class="security-value">{{ securityModal.transferTo }}</span>
              </div>
              <div class="security-row security-amount-row">
                <span class="security-label">Amount</span>
                <span class="security-amount">¥{{ securityModal.amount.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}</span>
              </div>
              <div v-if="securityModal.desc" class="security-row">
                <span class="security-label">Note</span>
                <span class="security-value">{{ securityModal.desc }}</span>
              </div>
            </div>

            <div class="security-warning">
              <svg viewBox="0 0 16 16" class="warning-svg">
                <path d="M8 1.5l6.5 12H1.5L8 1.5z" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linejoin="round"/>
                <line x1="8" y1="6.5" x2="8" y2="9.5" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>
                <circle cx="8" cy="12" r="0.6" fill="currentColor"/>
              </svg>
              <div class="warning-text">
                <p class="warning-title">Large Transaction Alert</p>
                <p class="warning-desc">This transaction exceeds ¥5,000 and requires admin password verification. Please verify the account and amount before proceeding.</p>
              </div>
            </div>

            <div class="security-password">
              <label class="input-label">Admin Password</label>
              <input
                v-model="securityModal.password"
                class="security-password-input"
                type="password"
                placeholder="Enter admin password to confirm"
                @keyup.enter="confirmSecurity"
              />
              <p v-if="securityModal.error" class="security-error">{{ securityModal.error }}</p>
            </div>

            <div class="modal-footer">
              <button class="btn btn-secondary" @click="cancelSecurity" :disabled="securityModal.verifying">Cancel</button>
              <button class="btn btn-warning" @click="confirmSecurity" :disabled="securityModal.verifying || !securityModal.password">
                {{ securityModal.verifying ? 'Verifying...' : 'Confirm' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import Sidebar from '../components/Sidebar.vue'
import Toast from '../components/Toast.vue'
import { useSidebar } from '../composables/useSidebar'
import { api } from '../api'

const { sidebarWidth } = useSidebar()

const router = useRouter()
const route = useRoute()
const accountId = Number(route.params.id)

const account = ref(null)
const transactions = ref([])
const loading = ref(true)
const toast = reactive({ msg: '', type: 'success', show: false })

function formatCardNum(num) {
  if (!num) return '—'
  return num.replace(/(\d{4})(?=\d)/g, '$1 ')
}

function showToast(msg, type = 'success') {
  Object.assign(toast, { msg, type, show: true })
  setTimeout(() => { toast.show = false }, 100)
}

const depositAmount = ref(null), depositDesc = ref(''), depositing = ref(false)
const withdrawAmount = ref(null), withdrawDesc = ref(''), withdrawing = ref(false)
const transferTo = ref(''), transferAmount = ref(null), transferDesc = ref(''), transferring = ref(false)

// 大额交易安全阈值
const LARGE_AMOUNT_THRESHOLD = 5000

// 安全确认弹窗状态
const securityModal = reactive({
  show: false,
  type: '',        // 'deposit' | 'withdraw' | 'transfer'
  typeText: '',
  typeColor: '',
  amount: 0,
  desc: '',
  transferTo: '',
  password: '',
  error: '',
  verifying: false,
})

// Edit
const showEditModal = ref(false)
const saving = ref(false)
const editForm = reactive({ name: '', phone: '', id_card: '' })

function openEdit() {
  if (!account.value) return
  editForm.name = account.value.name || ''
  editForm.phone = account.value.phone || ''
  editForm.id_card = account.value.id_card || ''
  showEditModal.value = true
}

async function handleEdit() {
  saving.value = true
  try {
    const res = await api.updateAccount(accountId, { ...editForm })
    if (res.success) {
      showToast('Account updated')
      showEditModal.value = false
      await loadData()
    }
  } catch (e) { showToast(e.message || 'Failed to update', 'error') }
  finally { saving.value = false }
}

const typeText = { deposit: 'Deposit', withdraw: 'Withdrawal', transfer_in: 'Transfer In', transfer_out: 'Transfer Out' }

async function loadData() {
  loading.value = true
  try {
    const [a, t] = await Promise.all([api.getAccount(accountId), api.getTransactions(accountId)])
    if (a.success) account.value = a.data
    if (t.success) transactions.value = t.data
  } catch (e) { showToast('Failed to load', 'error') }
  finally { loading.value = false }
}

// ==================== 安全确认弹窗逻辑 ====================

function openSecurityModal(type, amount, desc, transferToAcc = '') {
  const typeConfig = {
    deposit:  { typeText: 'Deposit', typeColor: 'green' },
    withdraw: { typeText: 'Withdraw', typeColor: 'red' },
    transfer: { typeText: 'Transfer', typeColor: 'violet' },
  }
  const cfg = typeConfig[type] || { typeText: type, typeColor: '' }
  Object.assign(securityModal, {
    show: true,
    type,
    typeText: cfg.typeText,
    typeColor: cfg.typeColor,
    amount,
    desc: desc || '',
    transferTo: transferToAcc,
    password: '',
    error: '',
    verifying: false,
  })
}

function cancelSecurity() {
  securityModal.show = false
}

async function confirmSecurity() {
  if (!securityModal.password) return
  securityModal.verifying = true
  securityModal.error = ''
  try {
    const res = await api.verifyAdmin({ username: 'admin', password: securityModal.password })
    if (res.success) {
      securityModal.show = false
      // 验证通过，执行实际交易
      await executeTransaction(securityModal.type)
    } else {
      securityModal.error = 'Incorrect admin password'
    }
  } catch (e) {
    securityModal.error = '验证失败: ' + (e.message || '网络错误')
  } finally {
    securityModal.verifying = false
  }
}

async function executeTransaction(type) {
  if (type === 'deposit') await doDeposit()
  else if (type === 'withdraw') await doWithdraw()
  else if (type === 'transfer') await doTransfer()
}

// ==================== 实际交易执行 ====================

async function doDeposit() {
  depositing.value = true
  try {
    const res = await api.deposit(accountId, { amount: depositAmount.value, description: depositDesc.value || undefined })
    if (res.success) { showToast(`Deposited ¥${depositAmount.value.toLocaleString()}`); depositAmount.value = null; depositDesc.value = ''; await loadData() }
  } catch (e) { showToast(e.message, 'error') }
  finally { depositing.value = false }
}

async function doWithdraw() {
  withdrawing.value = true
  try {
    const res = await api.withdraw(accountId, { amount: withdrawAmount.value, description: withdrawDesc.value || undefined })
    if (res.success) { showToast(`Withdrawn ¥${withdrawAmount.value.toLocaleString()}`); withdrawAmount.value = null; withdrawDesc.value = ''; await loadData() }
  } catch (e) { showToast(e.message, 'error') }
  finally { withdrawing.value = false }
}

async function doTransfer() {
  transferring.value = true
  try {
    const res = await api.transfer(accountId, { to_account_number: transferTo.value, amount: transferAmount.value, description: transferDesc.value || undefined })
    if (res.success) { showToast(`Transferred ¥${transferAmount.value.toLocaleString()}`); transferTo.value = ''; transferAmount.value = null; transferDesc.value = ''; await loadData() }
  } catch (e) { showToast(e.message, 'error') }
  finally { transferring.value = false }
}

// ==================== 表单提交入口（含安全检查） ====================

async function handleDeposit() {
  if (!depositAmount.value || depositAmount.value <= 0) return
  if (depositAmount.value >= LARGE_AMOUNT_THRESHOLD) {
    openSecurityModal('deposit', depositAmount.value, depositDesc.value)
    return
  }
  await doDeposit()
}

async function handleWithdraw() {
  if (!withdrawAmount.value || withdrawAmount.value <= 0) return
  if (withdrawAmount.value >= LARGE_AMOUNT_THRESHOLD) {
    openSecurityModal('withdraw', withdrawAmount.value, withdrawDesc.value)
    return
  }
  await doWithdraw()
}

async function handleTransfer() {
  if (!transferTo.value || !transferAmount.value || transferAmount.value <= 0) return
  if (transferAmount.value >= LARGE_AMOUNT_THRESHOLD) {
    openSecurityModal('transfer', transferAmount.value, transferDesc.value, transferTo.value)
    return
  }
  await doTransfer()
}

onMounted(loadData)
</script>

<style scoped>
.app-layout { display: flex; min-height: 100vh; }

.main-content {
  flex: 1; transition: margin-left 0.4s cubic-bezier(0.16,1,0.3,1);
  padding: 40px 48px; width: 100%;
}

.back-btn { margin-bottom: 24px; gap: 6px; }
.back-svg { width: 10px; height: 10px; }

/* ---- Card ---- */
.card {
  background: var(--bg-elevated);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  margin-bottom: 24px;
}
.card-body { padding: 0; }
.card-header {
  padding: 22px 28px 0;
}

/* ---- Profile Card ---- */
.profile-top {
  display: flex; align-items: center; gap: 22px;
}
.profile-avatar {
  width: 56px; height: 56px;
  border-radius: var(--radius);
  background: var(--accent-soft); color: var(--accent);
  display: flex; align-items: center; justify-content: center;
  font-size: 1.375rem; font-weight: 700; flex-shrink: 0;
}
.profile-info { flex: 1; }
.profile-name-row {
  display: flex; align-items: center; gap: 10px;
}
.profile-name { font-size: 1.375rem; font-weight: 700; }
.edit-btn {
  color: var(--text-tertiary);
  padding: 4px 10px;
  font-size: 0.75rem;
  gap: 5px;
}
.edit-btn:hover { color: var(--accent); }
.edit-svg { width: 12px; height: 12px; }
.profile-meta-row {
  display: flex; align-items: center; gap: 10px; margin-top: 4px;
}
.profile-number {
  font-size: 0.8125rem; font-family: 'SF Mono', 'Fira Code', monospace;
  color: var(--text-muted); letter-spacing: 0.05em;
}
.profile-balance { text-align: right; flex-shrink: 0; }
.balance-label {
  display: block; font-size: 0.6875rem; color: var(--text-muted);
  text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px;
}
.balance-value { font-size: 1.875rem; font-weight: 750; letter-spacing: -0.02em; }

.profile-details {
  display: flex; gap: 40px;
  margin-top: 24px; padding-top: 22px;
  border-top: 1px solid var(--border-hairline);
}
.detail-item { display: flex; flex-direction: column; gap: 4px; }
.detail-label {
  font-size: 0.6875rem; color: var(--text-muted);
  text-transform: uppercase; letter-spacing: 0.06em;
}
.detail-value {
  font-size: 0.875rem; color: var(--text-secondary);
  font-family: 'SF Mono', 'Fira Code', monospace;
}
.detail-value.mono {
  letter-spacing: 0.06em;
}

/* ---- Action Cards ---- */
.actions-grid {
  display: grid; grid-template-columns: repeat(3, 1fr);
  gap: 18px; margin-bottom: 24px;
}
.action-card { transition: all var(--duration); }
.action-card:hover { border-color: var(--border-default); box-shadow: var(--shadow); }

.action-header {
  display: flex; align-items: center; gap: 10px; margin-bottom: 16px;
}
.action-icon { width: 20px; height: 20px; }
.action-icon.green  { color: var(--green); }
.action-icon.red    { color: var(--red); }
.action-icon.violet { color: var(--violet); }
.action-title { font-size: 0.9375rem; font-weight: 600; }

.action-form { display: flex; flex-direction: column; gap: 10px; }

/* ---- Locked Card ---- */
.locked-card { border-color: rgba(251,191,36,0.18); }
.locked-notice {
  display: flex; align-items: center; gap: 12px;
  color: var(--amber); font-size: 0.9375rem; font-weight: 500;
}
.lock-svg { width: 18px; height: 18px; flex-shrink: 0; }

/* ---- Transaction Section ---- */
.section-title { font-size: 1.0625rem; font-weight: 600; }

.tx-row {
  display: flex; align-items: center; gap: 14px;
  padding: 16px 28px; border-bottom: 1px solid var(--border-hairline);
  transition: background var(--duration-fast);
}
.tx-row:last-child { border-bottom: none; }
.tx-row:hover { background: var(--bg-hover); }

.tx-type-icon {
  width: 38px; height: 38px; border-radius: var(--radius-sm);
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.tx-type-icon.deposit,
.tx-type-icon.transfer_in { background: var(--green-soft); color: var(--green); }
.tx-type-icon.withdraw,
.tx-type-icon.transfer_out { background: var(--red-soft); color: var(--red); }
.tx-type-svg { width: 14px; height: 14px; }

.tx-detail { flex: 1; min-width: 0; }
.tx-type-text { font-size: 0.875rem; font-weight: 520; }
.tx-desc-text { font-size: 0.75rem; color: var(--text-muted); display: block; margin-top: 1px; }

.tx-amount { font-size: 0.9375rem; font-weight: 650; white-space: nowrap; }
.tx-amount.inflow  { color: var(--green); }
.tx-amount.outflow { color: var(--red); }

.tx-after, .tx-time { font-size: 0.75rem; color: var(--text-muted); white-space: nowrap; }

.empty-tx {
  display: flex; flex-direction: column; align-items: center;
  gap: 12px; padding: 52px 0; color: var(--text-muted); font-size: 0.875rem;
}
.empty-tx-svg { width: 40px; height: 40px; opacity: 0.35; }

.empty-state {
  display: flex; flex-direction: column; align-items: center;
  gap: 14px; padding: 60px 24px; color: var(--text-muted); font-size: 0.875rem;
}

/* ---- Modal ---- */
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.3); backdrop-filter: blur(4px);
  display: flex; align-items: center; justify-content: center;
  z-index: 200; padding: 24px;
}
/* ---- Security Confirmation Modal ---- */
.modal-card.security-modal {
  max-width: 480px;
}
.security-modal-header {
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-hairline);
}
.security-modal-header h3 {
  color: var(--red);
  font-weight: 620;
}
.security-icon-wrap {
  width: 40px; height: 40px;
  display: flex; align-items: center; justify-content: center;
  background: var(--red-soft);
  border-radius: var(--radius-sm);
}
.security-icon-svg {
  width: 22px; height: 22px;
  color: var(--red);
}
.security-modal-body {
  padding: 0 26px 26px;
  gap: 18px;
}

/* Transaction detail card */
.security-info {
  background: var(--bg-primary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius);
  padding: 18px 20px;
  display: flex; flex-direction: column; gap: 10px;
}
.security-row {
  display: flex; align-items: center; justify-content: space-between;
}
.security-label {
  font-size: 0.75rem;
  color: var(--text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.04em;
  font-weight: 520;
}
.security-value {
  font-size: 0.875rem;
  color: var(--text-primary);
  font-weight: 500;
  text-align: right;
  max-width: 60%;
  word-break: break-all;
}
.security-value.green  { color: var(--green); }
.security-value.red    { color: var(--red); }
.security-value.violet { color: var(--violet); }
.security-amount-row {
  padding-top: 10px;
  border-top: 1px solid var(--border-subtle);
}
.security-amount {
  font-size: 1.375rem;
  font-weight: 700;
  color: var(--red);
  letter-spacing: -0.02em;
}

/* Warning box */
.security-warning {
  display: flex; gap: 12px;
  background: var(--red-soft);
  border: 1px solid rgba(255,59,48,0.15);
  border-radius: var(--radius-sm);
  padding: 14px 16px;
}
.warning-svg {
  width: 18px; height: 18px;
  color: var(--red);
  flex-shrink: 0;
  margin-top: 1px;
}
.warning-title {
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--red);
  margin: 0 0 3px;
}
.warning-desc {
  font-size: 0.75rem;
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.55;
}

/* Password field */
.security-password {
  display: flex; flex-direction: column; gap: 6px;
}
.security-password-input {
  font-size: 0.9375rem;
  padding: 11px 14px;
  background: var(--bg-input);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  letter-spacing: 0.12em;
  color: var(--text-primary);
  outline: none;
  transition: all var(--duration);
}
.security-password-input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 4px var(--accent-soft);
}
.security-error {
  font-size: 0.8125rem;
  color: var(--red);
  margin: 2px 0 0;
}

/* Confirm action button (danger-themed for security) */
.btn-warning {
  background: var(--red);
  color: #fff;
  border: none;
  padding: 9px 22px;
  border-radius: var(--radius-full);
  font-size: 0.875rem;
  font-weight: 550;
  cursor: pointer;
  font-family: inherit;
  transition: all var(--duration-fast);
}
.btn-warning:hover {
  background: #e0352b;
  box-shadow: 0 4px 16px var(--red-glow);
}
.btn-warning:disabled {
  opacity: 0.4;
  pointer-events: none;
}
@keyframes modalIn {
  from { opacity: 0; transform: translateY(12px) scale(0.97); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
.modal-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 22px 26px 0;
}
.modal-header h3 { font-size: 1.125rem; font-weight: 620; }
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

@media (max-width: 768px) {
  .main-content { margin-left: 68px; padding: 24px 20px; }
  .profile-top { flex-direction: column; align-items: flex-start; }
  .profile-details { flex-direction: column; gap: 14px; }
  .actions-grid { grid-template-columns: 1fr; }
  .tx-after, .tx-time { display: none; }
}
</style>
