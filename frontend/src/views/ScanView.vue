<template>
  <div class="page">
    <div v-if="loading" class="flex justify-center py-20"><div class="spin border-brand-600 w-8 h-8 border-4"></div></div>

    <template v-else-if="scan">
      <div class="page-header">
        <div>
          <h1 class="page-title">Scan #{{ scan.id }}</h1>
          <p class="page-sub">{{ scan.patient_name }} · {{ scan.uploaded_at?.slice(0,10) }}</p>
        </div>
        <div class="flex gap-3">
          <a v-if="scan.status === 'analyzed'" :href="reportUrl" target="_blank" class="btn-outline">📄 PDF Report</a>
          <router-link :to="`/patients/${scan.patient_id}`" class="btn-outline">← Patient</router-link>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-5 gap-6">

        <!-- Image panel -->
        <div class="lg:col-span-2 card overflow-hidden">
          <div class="card-header">
            <span class="font-semibold text-gray-900 text-sm">Scan Image</span>
            <span :class="scan.status === 'analyzed' ? 'badge-green' : 'badge-gray'">
              {{ scan.status === 'analyzed' ? 'Analyzed' : 'Pending' }}
            </span>
          </div>
          <div class="bg-slate-900 min-h-64 flex items-center justify-center relative overflow-hidden">
            <img :src="imgUrl" class="max-w-full max-h-80 object-contain" alt="Scan" />
          </div>
          <div class="p-4">
            <button v-if="scan.status !== 'analyzed'" @click="analyze" :disabled="analyzing"
              class="btn-primary w-full justify-center">
              <span v-if="analyzing" class="spin border-white"></span>
              <svg v-else class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/></svg>
              {{ analyzing ? 'Running Model 1...' : 'Run Image Analysis (Model 1)' }}
            </button>
            <div v-else class="flex items-center justify-center gap-2 text-emerald-600 text-sm font-medium py-2">
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/></svg>
              Analysis Complete
            </div>
          </div>
        </div>

        <!-- Results panel -->
        <div class="lg:col-span-3 space-y-4">

          <!-- Model 1 results -->
          <div class="card p-5">
            <div class="flex items-center gap-2 mb-4">
              <div class="w-6 h-6 bg-brand-100 rounded-lg flex items-center justify-center"><span class="text-xs font-bold text-brand-600">1</span></div>
              <h3 class="font-semibold text-gray-900">Image Detection — Model 1</h3>
              <span class="badge-blue ml-auto text-xs">EfficientNet-B3</span>
            </div>

            <div v-if="scan.malignancy_score != null">
              <!-- Score -->
              <div class="mb-4">
                <div class="flex justify-between text-sm mb-1.5">
                  <span class="text-gray-500">Malignancy Score</span>
                  <span class="font-bold text-lg" :class="scoreColor">{{ Number(scan.malignancy_score).toFixed(1) }}%</span>
                </div>
                <div class="progress-bar h-3">
                  <div class="progress-fill h-3" :class="barColor" :style="{ width: scan.malignancy_score + '%' }"></div>
                </div>
              </div>

              <!-- Metrics grid -->
              <div class="grid grid-cols-2 gap-3 mb-4">
                <div class="bg-slate-50 rounded-xl p-3">
                  <p class="text-xs text-gray-400 mb-1">Risk Level</p>
                  <span :class="riskClass">{{ scan.risk_level || '—' }}</span>
                </div>
                <div class="bg-slate-50 rounded-xl p-3">
                  <p class="text-xs text-gray-400 mb-1">Estimated Stage</p>
                  <p class="text-sm font-semibold text-gray-800">{{ scan.stage || '—' }}</p>
                </div>
                <div class="bg-slate-50 rounded-xl p-3">
                  <p class="text-xs text-gray-400 mb-1">Zones Detected</p>
                  <p class="text-sm font-semibold text-gray-800">{{ scan.zone_count || 0 }}</p>
                </div>
                <div class="bg-slate-50 rounded-xl p-3">
                  <p class="text-xs text-gray-400 mb-1">Largest Lesion</p>
                  <p class="text-sm font-semibold text-gray-800">{{ scan.largest_lesion_cm ? scan.largest_lesion_cm + ' cm' : '—' }}</p>
                </div>
              </div>

              <!-- BIRADS -->
              <div class="bg-blue-50 border border-blue-100 rounded-xl p-3 mb-3">
                <p class="text-xs font-semibold text-blue-700 mb-0.5">BIRADS Assessment</p>
                <p class="text-xs text-blue-600">{{ scan.birads || '—' }}</p>
              </div>

              <!-- Recommendation -->
              <div class="bg-amber-50 border border-amber-100 rounded-xl p-3">
                <p class="text-xs font-semibold text-amber-700 mb-0.5">Clinical Recommendation</p>
                <p class="text-xs text-amber-700">{{ scan.recommendation || '—' }}</p>
              </div>
            </div>

            <div v-else class="placeholder-box">
              <svg class="w-8 h-8 text-gray-200 mx-auto mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/></svg>
              Run image analysis to see results
            </div>
          </div>

          <!-- Model 2 placeholder -->
          <div class="card p-5 border border-dashed border-purple-200">
            <div class="flex items-center gap-2 mb-2">
              <div class="w-6 h-6 bg-purple-100 rounded-lg flex items-center justify-center"><span class="text-xs font-bold text-purple-600">2</span></div>
              <h3 class="font-semibold text-gray-900 text-sm">Clinical Prediction — Model 2</h3>
              <span class="badge-purple ml-auto text-xs">METABRIC</span>
            </div>
            <p class="text-xs text-gray-400 text-center py-3">
              → Go to <router-link to="/models" class="text-brand-600 font-medium">AI Models</router-link> to run PREDICT-style clinical prediction
            </p>
          </div>

          <!-- Model 3 placeholder -->
          <div class="card p-5 border border-dashed border-emerald-200">
            <div class="flex items-center gap-2 mb-2">
              <div class="w-6 h-6 bg-emerald-100 rounded-lg flex items-center justify-center"><span class="text-xs font-bold text-emerald-600">3</span></div>
              <h3 class="font-semibold text-gray-900 text-sm">Survival Prediction — Model 3</h3>
              <span class="badge-green ml-auto text-xs">PANCAN</span>
            </div>
            <p class="text-xs text-gray-400 text-center py-3">
              Connect your PANCAN model to <code class="bg-gray-100 px-1.5 py-0.5 rounded text-gray-600">/api/model/survival</code>
            </p>
          </div>

        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { scans as scanAPI } from '../api/index.js'

const route    = useRoute()
const scan     = ref(null)
const loading  = ref(true)
const analyzing = ref(false)

const imgUrl    = computed(() => scanAPI.imgUrl(scan.value?.filename))
const reportUrl = computed(() => scanAPI.report(route.params.id))

const scoreColor = computed(() => {
  const s = scan.value?.malignancy_score
  return s >= 80 ? 'text-red-600' : s >= 55 ? 'text-amber-600' : 'text-emerald-600'
})
const barColor = computed(() => {
  const s = scan.value?.malignancy_score
  return s >= 80 ? 'bg-red-500' : s >= 55 ? 'bg-amber-500' : 'bg-emerald-500'
})
const riskClass = computed(() => {
  const r = scan.value?.risk_level
  return r === 'High' ? 'badge-red' : r === 'Moderate' ? 'badge-yellow' : 'badge-green'
})

async function load() {
  loading.value = true
  try { const r = await scanAPI.get(route.params.id); scan.value = r.data }
  finally { loading.value = false }
}

async function analyze() {
  analyzing.value = true
  try {
    const r = await scanAPI.analyze(route.params.id)
    scan.value = { ...scan.value, ...r.data.result, status: 'analyzed' }
  } catch(e) {
    alert('Analysis failed: ' + (e.response?.data?.error || e.message))
  } finally {
    analyzing.value = false
  }
}

onMounted(load)
</script>