<template>
  <!-- Floating trigger button -->
  <button
    v-if="!isOpen"
    class="ai-trigger"
    @click="isOpen = true"
    title="AI Assistant"
  >
    <svg viewBox="0 0 24 24" class="ai-trigger-svg">
      <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.8" fill="none"/>
      <circle cx="8" cy="10" r="1.5" fill="currentColor" stroke="none"/>
      <circle cx="16" cy="10" r="1.5" fill="currentColor" stroke="none"/>
      <path d="M7 15c1.5 2 3.5 3 5 3s3.5-1 5-3" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>
    </svg>
    <span class="ai-trigger-label">AI</span>
  </button>

  <!-- Chat panel -->
  <transition name="panel-slide">
    <div v-if="isOpen" class="ai-panel">
      <div class="ai-panel-header">
        <div class="ai-panel-title">
          <svg viewBox="0 0 20 20" class="ai-title-svg">
            <circle cx="10" cy="10" r="8" stroke="currentColor" stroke-width="1.5" fill="none"/>
            <circle cx="7" cy="8.5" r="1.2" fill="currentColor" stroke="none"/>
            <circle cx="13" cy="8.5" r="1.2" fill="currentColor" stroke="none"/>
            <path d="M6 13c1.2 1.5 2.5 2.5 4 2.5s2.8-1 4-2.5" stroke="currentColor" stroke-width="1.5" fill="none" stroke-linecap="round"/>
          </svg>
          <span>AI 助手</span>
          <span class="ai-model-badge" :class="engineLabel === 'Ollama' ? '' : 'rule-mode'">{{ engineLabel }}</span>
        </div>
        <button class="ai-close" @click="isOpen = false">
          <svg viewBox="0 0 14 14" class="ai-close-svg">
            <line x1="2" y1="2" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="12" y1="2" x2="2" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </button>
      </div>

      <!-- Messages -->
      <div class="ai-messages" ref="msgRef">
        <div class="ai-msg ai-msg-bot">
          <div class="ai-msg-content">
            <p>你好！我是银行柜员助手，你可以直接跟我说：</p>
            <div class="ai-suggestions">
              <button v-for="s in suggestions" :key="s" class="ai-suggestion-chip" @click="sendMessage(s)">{{ s }}</button>
            </div>
          </div>
        </div>

        <div v-for="(msg, i) in messages" :key="i" class="ai-msg" :class="msg.role === 'user' ? 'ai-msg-user' : 'ai-msg-bot'">
          <div class="ai-msg-content" v-html="formatMessage(msg.content)"></div>
          <!-- Confirm/Cancel buttons for pending operations -->
          <div v-if="msg.pending && msg.role === 'bot'" class="ai-confirm-row">
            <button class="ai-confirm-btn confirm" @click="sendMessage('确认')" :disabled="loading">
              <svg viewBox="0 0 14 14" class="confirm-svg"><polyline points="3,7 6,10 11,4" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
              确认
            </button>
            <button class="ai-confirm-btn cancel" @click="sendMessage('取消')" :disabled="loading">
              <svg viewBox="0 0 14 14" class="confirm-svg"><line x1="3" y1="3" x2="11" y2="11" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><line x1="11" y1="3" x2="3" y2="11" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
              取消
            </button>
          </div>
          <!-- Action result data display -->
          <div v-if="msg.data && msg.data.accounts" class="ai-data-card">
            <div v-for="acc in msg.data.accounts.slice(0, 5)" :key="acc.id" class="ai-data-row">
              <span class="ai-data-name">{{ acc.name }}</span>
              <span class="ai-data-num">{{ acc.account_number }}</span>
              <span class="ai-data-bal">¥{{ acc.balance?.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}</span>
              <span class="ai-data-status" :class="acc.is_locked ? 'locked' : 'active'">{{ acc.is_locked ? '已锁定' : '正常' }}</span>
            </div>
          </div>
        </div>

        <div v-if="loading" class="ai-msg ai-msg-bot">
          <div class="ai-typing"><span></span><span></span><span></span></div>
        </div>
      </div>

      <!-- Input -->
      <form class="ai-input-area" @submit.prevent="sendMessage(inputText)">
        <input
          v-model="inputText"
          class="ai-input"
          placeholder="输入指令，如：存500到账户1..."
          :disabled="loading"
          autofocus
        />
        <button type="submit" class="ai-send-btn" :disabled="loading || !inputText.trim()">
          <svg viewBox="0 0 16 16" class="ai-send-svg">
            <line x1="2" y1="8" x2="12" y2="8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <polyline points="8,3 13,8 8,13" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </form>
    </div>
  </transition>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue'
import { api } from '../api'

const isOpen = ref(false)
const inputText = ref('')
const loading = ref(false)
const messages = ref([])
const msgRef = ref(null)
const engineLabel = ref('Rules')
const sessionId = 'session_' + Math.random().toString(36).slice(2, 10)

const suggestions = [
  '查看统计',
  '列出所有账户',
  '存500到账户1',
  '搜索 admin',
  '查看所有交易',
]

function formatMessage(text) {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
}

function scrollToBottom() {
  nextTick(() => {
    if (msgRef.value) msgRef.value.scrollTop = msgRef.value.scrollHeight
  })
}

async function sendMessage(text) {
  const msg = text.trim()
  if (!msg || loading.value) return

  messages.value.push({ role: 'user', content: msg })
  inputText.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const res = await fetch('/api/agent', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: msg, session_id: sessionId }),
    })
    const data = await res.json()

    if (data.success) {
      // Update engine indicator
      if (data.engine) {
        engineLabel.value = data.engine
      }
      messages.value.push({
        role: 'bot',
        content: data.message || 'Done.',
        data: data.data,
        pending: data.pending || false,
      })
    } else {
      messages.value.push({
        role: 'bot',
        content: data.message || 'Sorry, something went wrong.',
        data: data.data,
      })
    }
  } catch (e) {
    messages.value.push({
      role: 'bot',
      content: '无法连接到后端服务，请确认后端已启动。',
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

watch(isOpen, (val) => {
  if (val) {
    nextTick(() => {
      const input = document.querySelector('.ai-input')
      input?.focus()
    })
  }
})
</script>

<style scoped>
/* Trigger button */
.ai-trigger {
  position: fixed;
  bottom: 28px; right: 28px;
  width: 56px; height: 56px;
  border-radius: 50%;
  background: var(--accent);
  color: #fff;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  flex-direction: column;
  box-shadow: 0 4px 20px rgba(0,122,255,0.35);
  z-index: 150;
  transition: all 0.25s cubic-bezier(0.16,1,0.3,1);
}
.ai-trigger:hover {
  transform: scale(1.08);
  box-shadow: 0 6px 28px rgba(0,122,255,0.45);
}
.ai-trigger-svg { width: 22px; height: 22px; }
.ai-trigger-label {
  font-size: 0.5rem; font-weight: 700;
  letter-spacing: 0.06em; margin-top: 1px;
}

/* Panel */
.ai-panel {
  position: fixed;
  bottom: 28px; right: 28px;
  width: 400px; max-width: calc(100vw - 56px);
  height: 560px; max-height: calc(100vh - 100px);
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xl);
  box-shadow: 0 8px 40px rgba(0,0,0,0.15);
  display: flex; flex-direction: column;
  z-index: 150;
  overflow: hidden;
}

/* Header */
.ai-panel-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-hairline);
  flex-shrink: 0;
}
.ai-panel-title {
  display: flex; align-items: center; gap: 8px;
  font-size: 0.9375rem; font-weight: 620;
}
.ai-title-svg { width: 18px; height: 18px; color: var(--accent); }
.ai-model-badge {
  font-size: 0.625rem; font-weight: 600;
  padding: 2px 8px; border-radius: 100px;
  background: var(--green-soft); color: var(--green);
  letter-spacing: 0.03em;
}
.ai-model-badge.rule-mode {
  background: var(--amber-soft); color: var(--amber);
}
.ai-close {
  background: none; border: none; color: var(--text-muted);
  cursor: pointer; padding: 4px; border-radius: 6px;
}
.ai-close:hover { color: var(--text-primary); background: var(--bg-hover); }
.ai-close-svg { width: 14px; height: 14px; }

/* Messages */
.ai-messages {
  flex: 1; overflow-y: auto;
  padding: 16px 20px;
  display: flex; flex-direction: column; gap: 12px;
}
.ai-msg { display: flex; }
.ai-msg-user { justify-content: flex-end; }
.ai-msg-user .ai-msg-content {
  background: var(--accent);
  color: #fff;
  border-radius: 18px 18px 4px 18px;
  padding: 10px 16px;
  max-width: 80%;
  font-size: 0.875rem;
  line-height: 1.5;
}
.ai-msg-bot .ai-msg-content {
  background: var(--bg-input);
  color: var(--text-primary);
  border-radius: 18px 18px 18px 4px;
  padding: 12px 16px;
  max-width: 85%;
  font-size: 0.875rem;
  line-height: 1.55;
}
.ai-msg-content :deep(code) {
  background: rgba(0,0,0,0.06);
  padding: 2px 6px; border-radius: 4px;
  font-family: 'SF Mono', 'Fira Code', monospace;
  font-size: 0.8125rem;
}

/* Suggestions */
.ai-suggestions {
  display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px;
}
.ai-suggestion-chip {
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 100px;
  padding: 5px 12px;
  font-size: 0.75rem; color: var(--text-secondary);
  cursor: pointer; font-family: inherit;
  transition: all 0.15s;
}
.ai-suggestion-chip:hover {
  border-color: var(--accent);
  color: var(--accent);
  background: var(--accent-subtle);
}

/* Data card in messages */
.ai-data-card {
  margin-top: 8px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-sm);
  overflow: hidden;
}
.ai-data-row {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 12px; border-bottom: 1px solid var(--border-hairline);
  font-size: 0.75rem;
}
.ai-data-row:last-child { border-bottom: none; }
.ai-data-name { font-weight: 550; flex: 1; }
.ai-data-num { color: var(--text-muted); font-family: 'SF Mono', monospace; font-size: 0.6875rem; }
.ai-data-bal { font-weight: 600; }
.ai-data-status { font-size: 0.6875rem; }
.ai-data-status.active { color: var(--green); }
.ai-data-status.locked { color: var(--red); }

/* Typing indicator */
.ai-typing {
  display: flex; gap: 4px; padding: 8px 0;
}
.ai-typing span {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--text-muted);
  animation: typingBounce 1.2s ease-in-out infinite;
}
.ai-typing span:nth-child(2) { animation-delay: 0.15s; }
.ai-typing span:nth-child(3) { animation-delay: 0.3s; }
@keyframes typingBounce {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
  30% { transform: translateY(-6px); opacity: 1; }
}

/* Input area */
.ai-input-area {
  display: flex; align-items: center; gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid var(--border-hairline);
  flex-shrink: 0;
}
.ai-input {
  flex: 1;
  padding: 10px 14px;
  background: var(--bg-input);
  border: 1px solid var(--border-subtle);
  border-radius: 100px;
  font-size: 0.875rem; font-family: inherit;
  color: var(--text-primary); outline: none;
  transition: border-color 0.2s;
}
.ai-input:focus { border-color: var(--accent); }
.ai-send-btn {
  width: 38px; height: 38px;
  border-radius: 50%;
  background: var(--accent);
  color: #fff; border: none;
  cursor: pointer; display: flex;
  align-items: center; justify-content: center;
  flex-shrink: 0;
  transition: all 0.2s;
}
.ai-send-btn:hover { background: var(--accent-deep); }
.ai-send-btn:disabled { opacity: 0.35; cursor: default; }
.ai-send-svg { width: 14px; height: 14px; }

/* Transition */
.panel-slide-enter-active {
  transition: all 0.35s cubic-bezier(0.34,1.56,0.64,1);
}
.panel-slide-leave-active {
  transition: all 0.2s ease-in;
}
.panel-slide-enter-from {
  opacity: 0;
  transform: translateY(20px) scale(0.92);
}
.panel-slide-leave-to {
  opacity: 0;
  transform: translateY(12px) scale(0.96);
}

/* Confirm buttons */
.ai-confirm-row {
  display: flex; gap: 10px; margin-top: 10px;
}
.ai-confirm-btn {
  display: flex; align-items: center; gap: 6px;
  padding: 8px 16px; border-radius: 100px;
  font-size: 0.8125rem; font-weight: 550;
  font-family: inherit; cursor: pointer;
  border: 1px solid; transition: all 0.2s;
}
.ai-confirm-btn.confirm {
  background: var(--green-soft); color: var(--green);
  border-color: rgba(52,199,89,0.25);
}
.ai-confirm-btn.confirm:hover {
  background: rgba(52,199,89,0.2);
  box-shadow: 0 0 12px var(--green-glow);
}
.ai-confirm-btn.cancel {
  background: var(--red-soft); color: var(--red);
  border-color: rgba(255,59,48,0.2);
}
.ai-confirm-btn.cancel:hover {
  background: rgba(255,59,48,0.18);
  box-shadow: 0 0 12px var(--red-glow);
}
.confirm-svg { width: 14px; height: 14px; }
.ai-confirm-btn:disabled { opacity: 0.4; pointer-events: none; }
</style>
