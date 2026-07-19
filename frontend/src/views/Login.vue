<template>
  <div class="login-page">
    <!-- ======= Left: Animated Characters (desktop only) ======= -->
    <div class="characters-panel">
      <!-- Decorative elements -->
      <div class="panel-grid-bg"></div>
      <div class="panel-glow panel-glow-1"></div>
      <div class="panel-glow panel-glow-2"></div>

      <!-- Brand -->
      <div class="panel-brand">
        <div class="brand-badge">
          <svg viewBox="0 0 40 40" fill="none" class="brand-badge-svg">
            <rect x="2" y="10" width="36" height="24" rx="6" stroke="currentColor" stroke-width="2.4" fill="none"/>
            <path d="M2 20h36" stroke="currentColor" stroke-width="2.4"/>
            <line x1="20" y1="20" x2="20" y2="34" stroke="currentColor" stroke-width="2.4"/>
          </svg>
        </div>
        <span class="brand-name">Zary1ne Bank</span>
      </div>

      <!-- Characters Stage -->
      <div class="characters-stage">
        <div class="characters-container">
          <!-- Purple tall rectangle - Back layer -->
          <div
            ref="purpleRef"
            class="character"
            :style="{
              left: '70px',
              width: '180px',
              height: isTyping || (password && !showPassword) ? '440px' : '400px',
              backgroundColor: '#6C3FF5',
              borderRadius: '10px 10px 0 0',
              zIndex: 1,
              transform: password && showPassword
                ? `skewX(0deg)`
                : isTyping || (password && !showPassword)
                  ? `skewX(${(purpleBodySkew || 0) - 12}deg) translateX(40px)`
                  : `skewX(${purpleBodySkew || 0}deg)`,
              transformOrigin: 'bottom center',
            }"
          >
            <!-- Eyes -->
            <div
              class="character-eyes gap-8"
              :style="{
                left: password && showPassword ? '20px' : isLookingAtEachOther ? '55px' : `${45 + purpleFaceX}px`,
                top: password && showPassword ? '35px' : isLookingAtEachOther ? '65px' : `${40 + purpleFaceY}px`,
              }"
            >
              <EyeBall
                :size="18" :pupilSize="7" :maxDistance="5"
                eyeColor="white" pupilColor="#2D2D2D"
                :isBlinking="isPurpleBlinking"
                :forceLookX="password && showPassword ? (isPurplePeeking ? 4 : -4) : isLookingAtEachOther ? 3 : undefined"
                :forceLookY="password && showPassword ? (isPurplePeeking ? 5 : -4) : isLookingAtEachOther ? 4 : undefined"
              />
              <EyeBall
                :size="18" :pupilSize="7" :maxDistance="5"
                eyeColor="white" pupilColor="#2D2D2D"
                :isBlinking="isPurpleBlinking"
                :forceLookX="password && showPassword ? (isPurplePeeking ? 4 : -4) : isLookingAtEachOther ? 3 : undefined"
                :forceLookY="password && showPassword ? (isPurplePeeking ? 5 : -4) : isLookingAtEachOther ? 4 : undefined"
              />
            </div>
          </div>

          <!-- Black tall rectangle - Middle layer -->
          <div
            ref="blackRef"
            class="character"
            :style="{
              left: '240px',
              width: '120px',
              height: '310px',
              backgroundColor: '#2D2D2D',
              borderRadius: '8px 8px 0 0',
              zIndex: 2,
              transform: password && showPassword
                ? `skewX(0deg)`
                : isLookingAtEachOther
                  ? `skewX(${(blackBodySkew || 0) * 1.5 + 10}deg) translateX(20px)`
                  : isTyping || (password && !showPassword)
                    ? `skewX(${(blackBodySkew || 0) * 1.5}deg)`
                    : `skewX(${blackBodySkew || 0}deg)`,
              transformOrigin: 'bottom center',
            }"
          >
            <div
              class="character-eyes gap-6"
              :style="{
                left: password && showPassword ? '10px' : isLookingAtEachOther ? '32px' : `${26 + blackFaceX}px`,
                top: password && showPassword ? '28px' : isLookingAtEachOther ? '12px' : `${32 + blackFaceY}px`,
              }"
            >
              <EyeBall
                :size="16" :pupilSize="6" :maxDistance="4"
                eyeColor="white" pupilColor="#2D2D2D"
                :isBlinking="isBlackBlinking"
                :forceLookX="password && showPassword ? -4 : isLookingAtEachOther ? 0 : undefined"
                :forceLookY="password && showPassword ? -4 : isLookingAtEachOther ? -4 : undefined"
              />
              <EyeBall
                :size="16" :pupilSize="6" :maxDistance="4"
                eyeColor="white" pupilColor="#2D2D2D"
                :isBlinking="isBlackBlinking"
                :forceLookX="password && showPassword ? -4 : isLookingAtEachOther ? 0 : undefined"
                :forceLookY="password && showPassword ? -4 : isLookingAtEachOther ? -4 : undefined"
              />
            </div>
          </div>

          <!-- Orange semi-circle - Front left -->
          <div
            ref="orangeRef"
            class="character"
            :style="{
              left: '0px',
              width: '240px',
              height: '200px',
              zIndex: 3,
              backgroundColor: '#FF9B6B',
              borderRadius: '120px 120px 0 0',
              transform: password && showPassword ? `skewX(0deg)` : `skewX(${orangeBodySkew || 0}deg)`,
              transformOrigin: 'bottom center',
            }"
          >
            <div
              class="character-eyes gap-8"
              :style="{
                left: password && showPassword ? '50px' : `${82 + (orangeFaceX || 0)}px`,
                top: password && showPassword ? '85px' : `${90 + (orangeFaceY || 0)}px`,
              }"
            >
              <Pupil :size="12" :maxDistance="5" pupilColor="#2D2D2D" :forceLookX="password && showPassword ? -5 : undefined" :forceLookY="password && showPassword ? -4 : undefined" />
              <Pupil :size="12" :maxDistance="5" pupilColor="#2D2D2D" :forceLookX="password && showPassword ? -5 : undefined" :forceLookY="password && showPassword ? -4 : undefined" />
            </div>
          </div>

          <!-- Yellow tall rectangle - Front right -->
          <div
            ref="yellowRef"
            class="character"
            :style="{
              left: '310px',
              width: '140px',
              height: '230px',
              backgroundColor: '#E8D754',
              borderRadius: '70px 70px 0 0',
              zIndex: 4,
              transform: password && showPassword ? `skewX(0deg)` : `skewX(${yellowBodySkew || 0}deg)`,
              transformOrigin: 'bottom center',
            }"
          >
            <div
              class="character-eyes gap-6"
              :style="{
                left: password && showPassword ? '20px' : `${52 + (yellowFaceX || 0)}px`,
                top: password && showPassword ? '35px' : `${40 + (yellowFaceY || 0)}px`,
              }"
            >
              <Pupil :size="12" :maxDistance="5" pupilColor="#2D2D2D" :forceLookX="password && showPassword ? -5 : undefined" :forceLookY="password && showPassword ? -4 : undefined" />
              <Pupil :size="12" :maxDistance="5" pupilColor="#2D2D2D" :forceLookX="password && showPassword ? -5 : undefined" :forceLookY="password && showPassword ? -4 : undefined" />
            </div>
            <!-- Mouth line -->
            <div
              class="mouth-line"
              :style="{
                left: password && showPassword ? '10px' : `${40 + (yellowFaceX || 0)}px`,
                top: password && showPassword ? '88px' : `${88 + (yellowFaceY || 0)}px`,
              }"
            ></div>
          </div>
        </div>
      </div>

      <!-- Footer links -->
      <div class="panel-footer">
        <a href="#">Privacy Policy</a>
        <a href="#">Terms of Service</a>
        <a href="#">Contact</a>
      </div>
    </div>

    <!-- ======= Right: Login Form ======= -->
    <div class="form-panel">
      <div class="form-card">
        <!-- Mobile brand -->
        <div class="mobile-brand">
          <div class="brand-badge">
            <svg viewBox="0 0 40 40" fill="none" class="brand-badge-svg">
              <rect x="2" y="10" width="36" height="24" rx="6" stroke="currentColor" stroke-width="2.4" fill="none"/>
              <path d="M2 20h36" stroke="currentColor" stroke-width="2.4"/>
              <line x1="20" y1="20" x2="20" y2="34" stroke="currentColor" stroke-width="2.4"/>
            </svg>
          </div>
          <span>Zary1ne Bank</span>
        </div>

        <!-- Header -->
        <div class="form-header">
          <h1>Sign In</h1>
          <p>Access your teller account</p>
        </div>

        <!-- Form -->
        <form @submit.prevent="handleLogin" class="form-body">
          <div class="input-group">
            <label class="input-label">Username</label>
            <input
              v-model="username"
              class="input-field"
              type="text"
              placeholder="Enter your username"
              autocomplete="off"
              required
              @focus="isTyping = true"
              @blur="isTyping = false"
            />
          </div>

          <div class="input-group">
            <label class="input-label">Password</label>
            <div class="password-wrap">
              <input
                v-model="password"
                class="input-field"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Enter your password"
                required
              />
              <button
                type="button"
                class="password-toggle"
                @click="showPassword = !showPassword"
                :title="showPassword ? 'Hide password' : 'Show password'"
              >
                <svg v-if="!showPassword" viewBox="0 0 20 20" class="toggle-svg">
                  <path d="M10 4C4 4 1 10 1 10s3 6 9 6 9-6 9-6-3-6-9-6z" stroke="currentColor" stroke-width="1.5" fill="none"/>
                  <circle cx="10" cy="10" r="3" stroke="currentColor" stroke-width="1.5" fill="none"/>
                </svg>
                <svg v-else viewBox="0 0 20 20" class="toggle-svg">
                  <path d="M1 1l18 18M4 4l2.5 2.5M13.5 13.5L16 16" stroke="currentColor" stroke-width="1.5" fill="none" stroke-linecap="round"/>
                  <path d="M10 4C4 4 1 10 1 10s3 6 9 6c1.5 0 3-.5 4-1.5" stroke="currentColor" stroke-width="1.5" fill="none"/>
                </svg>
              </button>
            </div>
          </div>

          <div class="form-options">
            <label class="remember-label">
              <input type="checkbox" v-model="rememberMe" class="remember-checkbox" />
              <span class="checkmark"></span>
              <span>Remember me</span>
            </label>
            <a href="#" class="forgot-link">Forgot password?</a>
          </div>

          <!-- Error -->
          <transition name="fade">
            <div v-if="error" class="form-error">
              <svg viewBox="0 0 16 16" class="error-icon">
                <circle cx="8" cy="8" r="6.5" stroke="currentColor" stroke-width="1.5" fill="none"/>
                <line x1="8" y1="5" x2="8" y2="9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                <circle cx="8" cy="11.5" r="0.8" fill="currentColor" stroke="none"/>
              </svg>
              {{ error }}
            </div>
          </transition>

          <button
            type="submit"
            class="submit-btn"
            :disabled="loading"
          >
            <span v-if="!loading">Sign In</span>
            <span v-else class="spinner"></span>
          </button>
        </form>

        <!-- Hint -->
        <p class="form-hint">
          Default <code>admin</code> · <code>admin123</code>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import Pupil from '../components/Pupil.vue'
import EyeBall from '../components/EyeBall.vue'
import { api } from '../api'

// ==================== Pupil Component Logic ====================
// (used inline in template via :style bindings)

// ==================== EyeBall Component Logic ====================
// (used inline in template as nested structure)

// ==================== State ====================
const router = useRouter()
const username = ref('')
const password = ref('')
const showPassword = ref(false)
const rememberMe = ref(false)
const error = ref('')
const loading = ref(false)

const mouseX = ref(0)
const mouseY = ref(0)
const isTyping = ref(false)
const isPurpleBlinking = ref(false)
const isBlackBlinking = ref(false)
const isLookingAtEachOther = ref(false)
const isPurplePeeking = ref(false)

const purpleRef = ref(null)
const blackRef = ref(null)
const yellowRef = ref(null)
const orangeRef = ref(null)

// Position data for each character
const purpleFaceX = ref(0), purpleFaceY = ref(0), purpleBodySkew = ref(0)
const blackFaceX = ref(0), blackFaceY = ref(0), blackBodySkew = ref(0)
const yellowFaceX = ref(0), yellowFaceY = ref(0), yellowBodySkew = ref(0)
const orangeFaceX = ref(0), orangeFaceY = ref(0), orangeBodySkew = ref(0)

// ==================== Mouse tracking ====================
function onMouseMove(e) {
  mouseX.value = e.clientX
  mouseY.value = e.clientY
}

function calcPosition(refEl) {
  if (!refEl) return { faceX: 0, faceY: 0, bodySkew: 0 }
  const rect = refEl.getBoundingClientRect()
  const cx = rect.left + rect.width / 2
  const cy = rect.top + rect.height / 3
  const dx = mouseX.value - cx
  const dy = mouseY.value - cy
  return {
    faceX: Math.max(-15, Math.min(15, dx / 20)),
    faceY: Math.max(-10, Math.min(10, dy / 30)),
    bodySkew: Math.max(-6, Math.min(6, -dx / 120)),
  }
}

let rafId = null
function updatePositions() {
  nextTick(() => {
    const p = calcPosition(purpleRef.value)
    purpleFaceX.value = p.faceX; purpleFaceY.value = p.faceY; purpleBodySkew.value = p.bodySkew
    const b = calcPosition(blackRef.value)
    blackFaceX.value = b.faceX; blackFaceY.value = b.faceY; blackBodySkew.value = b.bodySkew
    const y = calcPosition(yellowRef.value)
    yellowFaceX.value = y.faceX; yellowFaceY.value = y.faceY; yellowBodySkew.value = y.bodySkew
    const o = calcPosition(orangeRef.value)
    orangeFaceX.value = o.faceX; orangeFaceY.value = o.faceY; orangeBodySkew.value = o.bodySkew
  })
  rafId = requestAnimationFrame(updatePositions)
}

// ==================== Blinking ====================
let purpleBlinkTimer = null
let blackBlinkTimer = null

function schedulePurpleBlink() {
  const delay = Math.random() * 4000 + 3000
  purpleBlinkTimer = setTimeout(() => {
    isPurpleBlinking.value = true
    setTimeout(() => {
      isPurpleBlinking.value = false
      schedulePurpleBlink()
    }, 150)
  }, delay)
}

function scheduleBlackBlink() {
  const delay = Math.random() * 4000 + 3000
  blackBlinkTimer = setTimeout(() => {
    isBlackBlinking.value = true
    setTimeout(() => {
      isBlackBlinking.value = false
      scheduleBlackBlink()
    }, 150)
  }, delay)
}

// ==================== Character reactions ====================
watch(isTyping, (val) => {
  if (val) {
    isLookingAtEachOther.value = true
    setTimeout(() => { isLookingAtEachOther.value = false }, 800)
  } else {
    isLookingAtEachOther.value = false
  }
})

watch([password, showPassword], ([pwd, show]) => {
  if (pwd.length > 0 && show) {
    const schedulePeek = () => {
      const delay = Math.random() * 3000 + 2000
      setTimeout(() => {
        isPurplePeeking.value = true
        setTimeout(() => {
          isPurplePeeking.value = false
          schedulePeek()
        }, 800)
      }, delay)
    }
    schedulePeek()
  } else {
    isPurplePeeking.value = false
  }
})

// ==================== Login ====================
async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    const res = await api.login({ username: username.value, password: password.value })
    if (res.success) {
      localStorage.setItem('admin', JSON.stringify(res.admin))
      router.push('/dashboard')
    } else {
      error.value = res.message || 'Sign in failed. Please check your credentials.'
    }
  } catch (e) {
    error.value = 'Unable to connect. Please ensure the server is running.'
  } finally {
    loading.value = false
  }
}

// ==================== Lifecycle ====================
onMounted(() => {
  window.addEventListener('mousemove', onMouseMove)
  rafId = requestAnimationFrame(updatePositions)
  schedulePurpleBlink()
  scheduleBlackBlink()
})

onUnmounted(() => {
  window.removeEventListener('mousemove', onMouseMove)
  cancelAnimationFrame(rafId)
  clearTimeout(purpleBlinkTimer)
  clearTimeout(blackBlinkTimer)
})
</script>

<style scoped>
/* ==================== Layout ==================== */
.login-page {
  display: flex;
  min-height: 100vh;
  background: var(--bg-deep);
}

/* ==================== Left Characters Panel ==================== */
.characters-panel {
  display: none;
  position: relative;
  flex-direction: column;
  justify-content: space-between;
  width: 50%;
  background: linear-gradient(160deg, #f0f0f5 0%, #e8e8f0 30%, #dce0e8 100%);
  padding: 48px;
  overflow: hidden;
}

.panel-grid-bg {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(0,0,0,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0,0,0,0.03) 1px, transparent 1px);
  background-size: 24px 24px;
  pointer-events: none;
}

.panel-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
}
.panel-glow-1 {
  width: 320px; height: 320px;
  background: rgba(0,122,255,0.12);
  top: -80px; right: -80px;
}
.panel-glow-2 {
  width: 400px; height: 400px;
  background: rgba(175,82,222,0.08);
  bottom: -120px; left: -80px;
}

/* Brand */
.panel-brand {
  position: relative;
  z-index: 10;
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-badge {
  width: 36px; height: 36px;
  border-radius: 10px;
  background: rgba(0,0,0,0.06);
  backdrop-filter: blur(12px);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--accent);
}
.brand-badge-svg { width: 20px; height: 20px; }

.brand-name {
  font-size: 1.125rem;
  font-weight: 650;
  color: var(--text-primary);
  letter-spacing: -0.01em;
}

/* Characters stage */
.characters-stage {
  position: relative;
  z-index: 10;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  flex: 1;
}

.characters-container {
  position: relative;
  width: 460px;
  height: 420px;
  transform: scale(0.85);
}

/* Individual character */
.character {
  position: absolute;
  bottom: 0;
  transition: all 0.7s ease-in-out;
}

.character-eyes {
  position: absolute;
  display: flex;
  transition: all 0.7s ease-in-out;
}

/* Mouth line */
.mouth-line {
  position: absolute;
  width: 60px;
  height: 4px;
  background: #2D2D2D;
  border-radius: 4px;
  transition: all 0.2s ease-out;
}

/* Footer */
.panel-footer {
  position: relative;
  z-index: 10;
  display: flex;
  gap: 24px;
}
.panel-footer a {
  font-size: 0.8125rem;
  color: var(--text-tertiary);
  text-decoration: none;
  transition: color 0.2s;
}
.panel-footer a:hover { color: var(--text-primary); }

/* ==================== Right Form Panel ==================== */
.form-panel {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px;
  background: var(--bg-primary);
}

.form-card {
  width: 100%;
  max-width: 420px;
}

/* Mobile brand */
.mobile-brand {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 40px;
  font-size: 1.0625rem;
  font-weight: 650;
  color: var(--text-primary);
}
.mobile-brand .brand-badge {
  background: rgba(91,154,255,0.1);
  color: var(--accent);
}

/* Header */
.form-header {
  text-align: center;
  margin-bottom: 36px;
}
.form-header h1 {
  font-size: 1.75rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--text-primary);
}
.form-header p {
  margin-top: 6px;
  font-size: 0.875rem;
  color: var(--text-tertiary);
}

/* Form */
.form-body {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.input-label {
  font-size: 0.75rem;
  font-weight: 550;
  color: var(--text-tertiary);
  letter-spacing: 0.03em;
  text-transform: uppercase;
}

.input-field {
  width: 100%;
  padding: 12px 15px;
  background: var(--bg-input);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 0.9375rem;
  font-family: inherit;
  outline: none;
  transition: all 0.25s;
}
.input-field:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 4px var(--accent-soft);
  background: var(--bg-elevated);
}
.input-field::placeholder { color: var(--text-muted); }

/* Password field */
.password-wrap { position: relative; }
.password-toggle {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: var(--text-tertiary);
  cursor: pointer;
  padding: 4px;
  border-radius: 6px;
  transition: color 0.2s;
}
.password-toggle:hover { color: var(--text-primary); }
.toggle-svg { width: 18px; height: 18px; }

/* Options row */
.form-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.remember-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 0.8125rem;
  color: var(--text-secondary);
  user-select: none;
}

.remember-checkbox { display: none; }

.checkmark {
  width: 16px; height: 16px;
  border: 1.5px solid var(--border-default);
  border-radius: 5px;
  flex-shrink: 0;
  transition: all 0.2s;
  position: relative;
}
.remember-checkbox:checked + .checkmark {
  background: var(--accent);
  border-color: var(--accent);
}
.remember-checkbox:checked + .checkmark::after {
  content: '';
  position: absolute;
  left: 4px; top: 1px;
  width: 5px; height: 9px;
  border: solid #fff;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}

.forgot-link {
  font-size: 0.8125rem;
  color: var(--accent);
  font-weight: 500;
  text-decoration: none;
}
.forgot-link:hover { text-decoration: underline; }

/* Error */
.form-error {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 15px;
  background: var(--red-soft);
  border: 1px solid rgba(255,59,48,0.15);
  border-radius: var(--radius-sm);
  color: var(--red);
  font-size: 0.8125rem;
}
.error-icon { width: 16px; height: 16px; flex-shrink: 0; }

/* Submit */
.submit-btn {
  width: 100%;
  padding: 13px 0;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-full);
  font-size: 0.9375rem;
  font-weight: 590;
  letter-spacing: -0.01em;
  cursor: pointer;
  transition: all 0.25s;
}
.submit-btn:hover {
  background: #0070e9;
  box-shadow: 0 4px 14px rgba(0,122,255,0.3);
}
.submit-btn:active { transform: scale(0.97); }
.submit-btn:disabled { opacity: 0.4; pointer-events: none; }

/* Hint */
.form-hint {
  text-align: center;
  margin-top: 24px;
  font-size: 0.75rem;
  color: var(--text-muted);
}
.form-hint code {
  background: rgba(255,255,255,0.05);
  padding: 3px 8px;
  border-radius: 4px;
  font-family: 'SF Mono', 'Fira Code', monospace;
  font-size: 0.75rem;
  color: var(--text-secondary);
  border: 1px solid rgba(255,255,255,0.06);
}

/* Spinner */
.spinner {
  width: 22px; height: 22px;
  border: 2px solid rgba(255,255,255,0.25);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.65s linear infinite;
  display: inline-block;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ==================== Responsive ==================== */
@media (min-width: 1024px) {
  .characters-panel { display: flex; }
  .mobile-brand { display: none; }
}
</style>
