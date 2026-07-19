<template>
  <canvas
    ref="canvasRef"
    class="particle-canvas"
    :style="{ opacity: 0.35 }"
  ></canvas>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const canvasRef = ref(null)
let animId = null
let particles = []
let mouse = { x: -1000, y: -1000 }
const PARTICLE_COUNT = 70
const CONNECT_DIST = 140

class Particle {
  constructor(w, h) {
    this.x = Math.random() * w
    this.y = Math.random() * h
    this.vx = (Math.random() - 0.5) * 0.6
    this.vy = (Math.random() - 0.5) * 0.6
    this.r = Math.random() * 1.8 + 0.4
    this.w = w
    this.h = h
  }

  update() {
    this.x += this.vx
    this.y += this.vy

    // Wrap around edges
    if (this.x < 0) this.x = this.w
    if (this.x > this.w) this.x = 0
    if (this.y < 0) this.y = this.h
    if (this.y > this.h) this.y = 0
  }

  draw(ctx) {
    ctx.beginPath()
    ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2)
    ctx.fillStyle = 'rgba(0, 122, 255, 0.35)'
    ctx.fill()
  }
}

function init(canvas) {
  particles = []
  for (let i = 0; i < PARTICLE_COUNT; i++) {
    particles.push(new Particle(canvas.width, canvas.height))
  }
}

function animate() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  const { width, height } = canvas

  ctx.clearRect(0, 0, width, height)

  // Update & draw particles
  particles.forEach(p => {
    p.update()
    p.draw(ctx)
  })

  // Draw connections
  particles.forEach((a, i) => {
    particles.slice(i + 1).forEach(b => {
      const dx = a.x - b.x
      const dy = a.y - b.y
      const dist = Math.sqrt(dx * dx + dy * dy)
      if (dist < CONNECT_DIST) {
        const alpha = (1 - dist / CONNECT_DIST) * 0.18
        ctx.beginPath()
        ctx.moveTo(a.x, a.y)
        ctx.lineTo(b.x, b.y)
        ctx.strokeStyle = `rgba(0, 122, 255, ${alpha})`
        ctx.lineWidth = 0.5
        ctx.stroke()
      }
    })

    // Mouse interaction: attract nearby particles
    const mdx = mouse.x - a.x
    const mdy = mouse.y - a.y
    const mdist = Math.sqrt(mdx * mdx + mdy * mdy)
    if (mdist < 200 && mdist > 0) {
      const force = (200 - mdist) / 200 * 0.03
      a.vx += (mdx / mdist) * force
      a.vy += (mdy / mdist) * force
      // Dampen
      a.vx *= 0.995
      a.vy *= 0.995
    }
  })

  animId = requestAnimationFrame(animate)
}

function resize() {
  const canvas = canvasRef.value
  if (!canvas) return
  const rect = canvas.parentElement.getBoundingClientRect()
  canvas.width = rect.width
  canvas.height = rect.height
  init(canvas)
}

let resizeObserver = null

onMounted(() => {
  const canvas = canvasRef.value
  if (!canvas) return
  resize()
  animId = requestAnimationFrame(animate)

  resizeObserver = new ResizeObserver(resize)
  resizeObserver.observe(canvas.parentElement)

  document.addEventListener('mousemove', (e) => {
    const rect = canvas.getBoundingClientRect()
    mouse.x = e.clientX - rect.left
    mouse.y = e.clientY - rect.top
  })
})

onUnmounted(() => {
  cancelAnimationFrame(animId)
  resizeObserver?.disconnect()
})
</script>

<style scoped>
.particle-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}
</style>
