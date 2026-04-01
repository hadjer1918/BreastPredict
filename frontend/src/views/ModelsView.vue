<template>
  <div class="page">
    <div class="page-header">
      <div><h1 class="page-title">AI Models</h1><p class="page-sub">Three specialized models for breast cancer detection</p></div>
    </div>

    <!-- 3 model cards -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-5 mb-8">

      <div class="model-card border-brand-500">
        <div class="flex items-center justify-between mb-4">
          <div class="icon-box bg-brand-50"><svg class="w-5 h-5 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg></div>
          <span class="badge-blue">Model 1</span>
        </div>
        <h3 class="font-bold text-gray-900 mb-1">Image Detection</h3>
        <p class="text-sm text-gray-500 mb-4">EfficientNet-B3 CNN trained on 220k histopathology patches. Detects cancer from scan images.</p>
        <div class="space-y-2 text-xs mb-4">
          <div class="flex justify-between"><span class="text-gray-400">Architecture</span><span class="font-medium">EfficientNet-B3</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Dataset</span><span class="font-medium">Histopathologic Cancer</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Best AUC</span><span class="font-medium text-emerald-600">0.9564</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Input</span><span class="font-medium">96×96 px patches</span></div>
        </div>
        <div class="bg-brand-50 rounded-xl p-3 text-center text-xs text-brand-600 font-medium">
          ✅ Used in Scan page — /api/analyze/:id
        </div>
      </div>

      <div class="model-card border-purple-500">
        <div class="flex items-center justify-between mb-4">
          <div class="icon-box bg-purple-50"><svg class="w-5 h-5 text-purple-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg></div>
          <span class="badge-purple">Model 2</span>
        </div>
        <h3 class="font-bold text-gray-900 mb-1">Clinical Prediction</h3>
        <p class="text-sm text-gray-500 mb-4">PREDICT-style form. Doctor inputs clinical data to predict survival probability.</p>
        <div class="space-y-2 text-xs mb-4">
          <div class="flex justify-between"><span class="text-gray-400">Architecture</span><span class="font-medium">XGBoost / RF</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Dataset</span><span class="font-medium">METABRIC (1,904 pts)</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Input</span><span class="font-medium">ER, HER2, grade, size...</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Output</span><span class="font-medium">Survival probability</span></div>
        </div>
        <div class="bg-purple-50 rounded-xl p-3 text-center text-xs text-purple-600 font-medium">
          🔌 Plug model → /api/model/clinical
        </div>
      </div>

      <div class="model-card border-emerald-500">
        <div class="flex items-center justify-between mb-4">
          <div class="icon-box bg-emerald-50"><svg class="w-5 h-5 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/></svg></div>
          <span class="badge-green">Model 3</span>
        </div>
        <h3 class="font-bold text-gray-900 mb-1">Survival Prediction</h3>
        <p class="text-sm text-gray-500 mb-4">Predicts survival days and recurrence from PANCAN clinical features.</p>
        <div class="space-y-2 text-xs mb-4">
          <div class="flex justify-between"><span class="text-gray-400">Architecture</span><span class="font-medium">Cox PH / DeepSurv</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Dataset</span><span class="font-medium">PANCAN BRCA (1,099 pts)</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Input</span><span class="font-medium">Stage, T/N/M, treatment</span></div>
          <div class="flex justify-between"><span class="text-gray-400">Output</span><span class="font-medium">Days / recurrence %</span></div>
        </div>
        <div class="bg-emerald-50 rounded-xl p-3 text-center text-xs text-emerald-600 font-medium">
          🔌 Plug model → /api/model/survival
        </div>
      </div>

    </div>

    <!-- Clinical form (Model 2) -->
    <div class="card">
      <div class="card-header">
        <div class="flex items-center gap-3">
          <div class="icon-box bg-purple-50 w-9 h-9"><svg class="w-4 h-4 text-purple-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg></div>
          <div><p class="font-semibold text-gray-900">Clinical Prediction Form</p><p class="text-xs text-gray-400">Model 2 — METABRIC · PREDICT-style</p></div>
        </div>
        <button @click="reset" class="btn-outline text-xs py-1.5">Reset</button>
      </div>

      <div class="p-6">
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">

          <div>
            <label class="label">DCIS or LCIS only?</label>
            <div class="flex gap-2">
              <button v-for="o in ['Yes','No']" :key="o" @click="f.dcis=o" :class="['toggle-btn', f.dcis===o ? 'on' : 'off']">{{ o }}</button>
            </div>
          </div>

          <div>
            <label class="label">Age at diagnosis <span class="text-gray-400 font-normal">(25–85)</span></label>
            <input v-model="f.age" type="number" min="25" max="85" class="input" placeholder="e.g. 52" />
          </div>

          <div>
            <label class="label">Post Menopausal?</label>
            <div class="flex gap-1.5">
              <button v-for="o in ['Yes','No','Unknown']" :key="o" @click="f.menopause=o" :class="['toggle-btn', f.menopause===o ? 'on' : 'off']">{{ o }}</button>
            </div>
          </div>

          <div>
            <label class="label">ER Status</label>
            <div class="flex gap-2">
              <button v-for="o in ['Positive','Negative']" :key="o" @click="f.er=o" :class="['toggle-btn', f.er===o ? 'on' : 'off']">{{ o }}</button>
            </div>
          </div>

          <div>
            <label class="label">HER2 / ERRB2 Status</label>
            <div class="flex gap-1.5">
              <button v-for="o in ['Positive','Negative','Unknown']" :key="o" @click="f.her2=o" :class="['toggle-btn', f.her2===o ? 'on' : 'off']">{{ o }}</button>
            </div>
          </div>

          <div>
            <label class="label">Ki-67 Status <span class="text-gray-400 font-normal">(>10% = Positive)</span></label>
            <div class="flex gap-1.5">
              <button v-for="o in ['Positive','Negative','Unknown']" :key="o" @click="f.ki67=o" :class="['toggle-btn', f.ki67===o ? 'on' : 'off']">{{ o }}</button>
            </div>
          </div>

          <div>
            <label class="label">Invasive Tumour Size (mm)</label>
            <input v-model="f.tumour_size" type="number" min="0" class="input" placeholder="e.g. 22" />
          </div>

          <div>
            <label class="label">Tumour Grade</label>
            <div class="flex gap-2">
              <button v-for="o in ['1','2','3']" :key="o" @click="f.grade=o" :class="['toggle-btn', f.grade===o ? 'on' : 'off']">{{ o }}</button>
            </div>
          </div>

          <div>
            <label class="label">Detected By</label>
            <div class="flex gap-1.5">
              <button v-for="o in ['Screening','Symptoms','Unknown']" :key="o" @click="f.detected=o" :class="['toggle-btn', f.detected===o ? 'on' : 'off']">{{ o }}</button>
            </div>
          </div>

          <div>
            <label class="label">Positive Nodes</label>
            <input v-model="f.nodes" type="number" min="0" class="input" placeholder="0" />
          </div>

          <div>
            <label class="label">Micrometastases Only <span class="text-gray-400 font-normal">(nodes = 1)</span></label>
            <div class="flex gap-1.5">
              <button v-for="o in ['Yes','No','Unknown']" :key="o" @click="f.micro=o"
                :class="['toggle-btn', f.micro===o ? 'on' : 'off', Number(f.nodes)!==1 ? 'opacity-40 pointer-events-none' : '']"
                :disabled="Number(f.nodes)!==1">{{ o }}</button>
            </div>
          </div>

        </div>

        <div class="flex items-center justify-end mt-6 pt-5 border-t border-gray-100">
          <button @click="runModel2" :disabled="running" class="btn-primary px-8">
            <span v-if="running" class="spin border-white"></span>
            <svg v-else class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
            Run Clinical Prediction
          </button>
        </div>

        <!-- Result -->
        <div v-if="result" class="mt-5 bg-slate-50 border border-slate-200 rounded-2xl p-5">
          <p class="text-sm font-semibold text-gray-900 mb-3">Prediction Result</p>
          <pre class="text-xs text-gray-600 whitespace-pre-wrap">{{ JSON.stringify(result, null, 2) }}</pre>
        </div>

        <div v-else class="placeholder-box mt-5">
          <p>Results appear here after running prediction</p>
          <p class="text-xs text-gray-300 mt-1">Connect METABRIC model to <code>/api/model/clinical</code></p>
        </div>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { models } from '../api/index.js'

const running = ref(false)
const result  = ref(null)

const defaultF = () => ({ dcis:'No', age:'', menopause:'Unknown', er:'', her2:'Unknown', ki67:'Unknown', tumour_size:'', grade:'', detected:'Unknown', nodes:'0', micro:'Unknown' })
const f = ref(defaultF())

function reset() { f.value = defaultF(); result.value = null }

async function runModel2() {
  running.value = true
  try {
    const r = await models.clinical(f.value)
    result.value = r.data
  } catch(e) {
    result.value = { status: 'not_connected', message: 'Plug your METABRIC model into /api/model/clinical in app.py' }
  } finally {
    running.value = false
  }
}
</script>