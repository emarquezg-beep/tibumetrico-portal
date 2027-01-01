<script setup>
import { ref } from 'vue'

const emit = defineEmits(['volver'])

const PDF_URL = '/downloads/blueprint-pipeline-python-duckdb.pdf'
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/

const email = ref('')
const enviando = ref(false)
const error = ref('')
const enviado = ref(false)
const esDuplicado = ref(false)

function dispararDescarga() {
  const link = document.createElement('a')
  link.href = PDF_URL
  link.download = 'blueprint-pipeline-python-duckdb.pdf'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

async function enviarFormulario() {
  error.value = ''
  const limpio = email.value.trim().toLowerCase()

  if (!limpio || !EMAIL_REGEX.test(limpio)) {
    error.value = 'Ingresa un correo electrónico válido.'
    return
  }

  enviando.value = true
  try {
    const resp = await fetch('/api/leads', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: limpio, source: 'sistema' }),
    })

    const data = await resp.json().catch(() => ({}))
    if (!resp.ok || !data.ok) {
      error.value = data.error || 'No se pudo procesar tu solicitud. Intenta nuevamente.'
      return
    }

    esDuplicado.value = Boolean(data.duplicate)
    enviado.value = true
    dispararDescarga()
  } catch {
    error.value = 'Error de conexión. Verifica tu internet e intenta nuevamente.'
  } finally {
    enviando.value = false
  }
}
</script>

<template>
  <div class="sistema-page min-h-screen w-full text-[#F4F7FA] flex flex-col relative overflow-x-hidden">
    <!-- Grid y glow sutiles estilo Tibumétrico -->
    <div class="sistema-grid pointer-events-none absolute inset-0"></div>
    <div class="sistema-glow pointer-events-none absolute -top-40 left-1/2 -translate-x-1/2 w-[580px] h-[380px] rounded-full"></div>

    <!-- Header minimalista -->
    <header class="relative z-10 w-full max-w-3xl mx-auto px-5 pt-6 pb-2 flex items-center justify-between">
      <button
        @click="emit('volver')"
        class="inline-flex items-center gap-2 cursor-pointer group"
        type="button"
      >
        <span class="w-2 h-2 rounded-full bg-[#2CE59B]"></span>
        <span class="font-mono text-xs sm:text-sm font-bold tracking-[0.2em] uppercase text-[#F4F7FA] group-hover:text-[#00E5FF] transition">
          Tibumétrico
        </span>
      </button>
      <span class="font-mono text-[10px] sm:text-xs tracking-[0.16em] uppercase text-[#00E5FF] border border-[#00E5FF]/35 bg-[#00E5FF]/10 px-2.5 py-1 rounded-full">
        SISTEMA
      </span>
    </header>

    <!-- Contenido principal -->
    <main class="relative z-10 flex-1 w-full max-w-2xl mx-auto px-5 py-10 sm:py-16 flex flex-col justify-center">
      <!-- Hero -->
      <div class="text-center mb-8 sm:mb-10">
        <p class="font-mono text-[11px] font-bold tracking-[0.2em] uppercase text-[#2CE59B] mb-4">
          PDF Técnico Gratuito · 5 Páginas
        </p>

        <h1 class="text-3xl sm:text-5xl font-black tracking-tight leading-[1.1] text-[#F4F7FA] mb-5">
          Blueprint técnico:<br class="hidden sm:inline" />
          Pipeline de béisbol con
          <span class="text-[#00E5FF]">Python y DuckDB</span>
          en 1 día
        </h1>

        <p class="text-base sm:text-lg text-[#94A3B8] leading-relaxed max-w-xl mx-auto">
          La arquitectura real que usamos en Tibumétrico para procesar, validar y despachar reportes automáticos.
        </p>
      </div>

      <!-- 3 bullets rápidos -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-8">
        <div class="rounded-xl border border-[#00E5FF]/20 bg-[#101A24]/80 px-4 py-3.5 text-center sm:text-left">
          <div class="font-mono text-[10px] font-bold tracking-wider uppercase text-[#00E5FF] mb-1">01 · Flujo</div>
          <div class="text-sm font-medium text-[#E2E8F0]">Diagrama de las 4 etapas</div>
        </div>
        <div class="rounded-xl border border-[#2CE59B]/25 bg-[#0C1C1A]/70 px-4 py-3.5 text-center sm:text-left">
          <div class="font-mono text-[10px] font-bold tracking-wider uppercase text-[#2CE59B] mb-1">02 · Código</div>
          <div class="text-sm font-medium text-[#E2E8F0]">Estructura <code class="font-mono text-xs text-[#2CE59B]">pipeline.py</code> + DDL DuckDB</div>
        </div>
        <div class="rounded-xl border border-[#00E5FF]/20 bg-[#101A24]/80 px-4 py-3.5 text-center sm:text-left">
          <div class="font-mono text-[10px] font-bold tracking-wider uppercase text-[#00E5FF] mb-1">03 · Ops</div>
          <div class="text-sm font-medium text-[#E2E8F0]">Checklist de idempotencia y despliegue</div>
        </div>
      </div>

      <!-- Tarjeta de formulario / estado de éxito -->
      <div class="rounded-2xl border border-[#00E5FF]/30 bg-[#0D1520]/95 backdrop-blur p-6 sm:p-8 shadow-2xl shadow-black/50">
        <template v-if="!enviado">
          <form @submit.prevent="enviarFormulario" class="space-y-4" novalidate>
            <div>
              <label for="lead-email" class="block font-mono text-xs uppercase tracking-[0.14em] text-[#94A3B8] mb-2">
                Email
              </label>
              <input
                id="lead-email"
                v-model="email"
                type="email"
                inputmode="email"
                autocomplete="email"
                required
                placeholder="tu@correo.com"
                :disabled="enviando"
                class="w-full rounded-xl bg-[#070B10] border border-[#334155] focus:border-[#00E5FF] focus:outline-none focus:ring-2 focus:ring-[#00E5FF]/25 px-4 py-3.5 text-base text-[#F4F7FA] placeholder:text-[#475569] transition"
              />
            </div>

            <p v-if="error" class="text-sm text-[#FF6B78] font-medium" role="alert">
              {{ error }}
            </p>

            <button
              type="submit"
              :disabled="enviando"
              class="w-full rounded-xl bg-[#00E5FF] hover:bg-[#33ECFF] active:scale-[0.99] disabled:opacity-60 disabled:cursor-not-allowed text-[#0B0F14] font-extrabold text-base py-3.5 px-6 transition cursor-pointer shadow-lg shadow-[#00E5FF]/20"
            >
              {{ enviando ? 'Preparando tu descarga...' : 'Descargar Blueprint (PDF)' }}
            </button>

            <p class="text-center text-xs text-[#64748B] pt-1">
              Sin spam. Recibirás acceso inmediato al PDF.
            </p>
          </form>
        </template>

        <template v-else>
          <div class="text-center space-y-4 py-2">
            <div class="mx-auto w-12 h-12 rounded-full bg-[#2CE59B]/15 border border-[#2CE59B]/50 flex items-center justify-center text-[#2CE59B] text-2xl font-black">
              ✓
            </div>
            <h2 class="text-xl sm:text-2xl font-extrabold text-[#F4F7FA]">
              {{ esDuplicado ? '¡Tu correo ya estaba registrado!' : '¡Listo! Tu Blueprint está descargándose' }}
            </h2>
            <p class="text-sm text-[#94A3B8] max-w-md mx-auto">
              Si la descarga no comenzó automáticamente en tu navegador, usa el botón de abajo para abrir o guardar el PDF.
            </p>
            <div class="pt-2">
              <a
                :href="PDF_URL"
                download="blueprint-pipeline-python-duckdb.pdf"
                class="inline-flex items-center justify-center gap-2 w-full sm:w-auto rounded-xl bg-[#2CE59B] hover:bg-[#49EEA9] text-[#0B0F14] font-extrabold text-base py-3.5 px-7 transition shadow-lg shadow-[#2CE59B]/20"
              >
                Descargar Blueprint (PDF)
              </a>
            </div>
            <p class="text-xs font-mono text-[#64748B] pt-1">
              Archivo: blueprint-pipeline-python-duckdb.pdf · 5 páginas
            </p>
          </div>
        </template>
      </div>
    </main>

    <!-- Footer discreto -->
    <footer class="relative z-10 w-full max-w-3xl mx-auto px-5 py-6 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs font-mono text-[#64748B]">
      <span>Tibumétrico · X: @tibumetricoIA · IG: @tibumetrico</span>
      <button
        @click="emit('volver')"
        type="button"
        class="hover:text-[#00E5FF] transition cursor-pointer"
      >
        Ir a tibumetrico.com →
      </button>
    </footer>
  </div>
</template>

<style scoped>
.sistema-page {
  background: linear-gradient(165deg, #0b0f14 0%, #0e1621 55%, #101a24 100%);
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
}
.sistema-grid {
  background-image:
    linear-gradient(to right, rgba(0, 229, 255, 0.05) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(0, 229, 255, 0.05) 1px, transparent 1px);
  background-size: 48px 48px;
}
.sistema-glow {
  background: radial-gradient(circle, rgba(0, 229, 255, 0.14) 0%, rgba(0, 229, 255, 0) 70%);
}
</style>
