<template>
  <div class="page">
    <div v-if="store.loading" class="flex justify-center py-20"><div class="spin border-brand-600 w-8 h-8 border-4"></div></div>

    <template v-else-if="patient">
      <!-- Header -->
      <div class="page-header">
        <div class="flex items-center gap-4">
          <div class="w-14 h-14 rounded-2xl bg-gradient-to-br from-brand-400 to-brand-700 flex items-center justify-center text-white text-xl font-bold shadow-sm">{{ patient.name?.[0] }}</div>
          <div>
            <h1 class="text-2xl font-bold text-gray-900">{{ patient.name }}</h1>
            <p class="text-sm text-gray-500">{{ [patient.gender, patient.age ? patient.age + ' years' : null].filter(Boolean).join(' · ') }}</p>
          </div>
        </div>
        <router-link to="/" class="btn-outline">← Dashboard</router-link>
      </div>

      <!-- Info -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
        <div class="card p-4"><p class="text-xs text-gray-400 mb-1">Phone</p><p class="text-sm font-medium text-gray-900 truncate">{{ patient.phone || '—' }}</p></div>
        <div class="card p-4"><p class="text-xs text-gray-400 mb-1">Email</p><p class="text-sm font-medium text-gray-900 truncate">{{ patient.email || '—' }}</p></div>
        <div class="card p-4"><p class="text-xs text-gray-400 mb-1">Date of Birth</p><p class="text-sm font-medium text-gray-900">{{ patient.dob || '—' }}</p></div>
        <div class="card p-4"><p class="text-xs text-gray-400 mb-1">Total Scans</p><p class="text-sm font-medium text-gray-900">{{ scans.length }}</p></div>
        <div class="card p-4 col-span-2 sm:col-span-4"><p class="text-xs text-gray-400 mb-1">Clinical Notes</p><p class="text-sm text-gray-700">{{ patient.notes || 'None' }}</p></div>
      </div>

      <!-- Upload -->
      <div class="card mb-6">
        <div class="card-header">
          <h2 class="font-semibold text-gray-900">Upload Scan</h2>
          <span class="badge-blue">Mammography / Histopathology</span>
        </div>
        <div class="p-6">
          <div
            class="upload-zone"
            :class="{ dragging: isDragging }"
            @dragover.prevent="isDragging=true"
            @dragleave="isDragging=false"
            @drop.prevent="onDrop"
            @click="$refs.file.click()">
            <input ref="file" type="file" accept="image/*,.dcm,.tif,.tiff" class="hidden" @change="e => onFile(e.target.files[0])" />
            <div v-if="!uploading">
              <div class="w-14 h-14 bg-brand-50 rounded-2xl flex items-center justify-center mx-auto mb-4">
                <svg class="w-7 h-7 text-brand-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5"/></svg>
              </div>
              <p class="text-gray-600 font-medium mb-1">Drop scan here or <span class="text-brand-600">browse files</span></p>
              <p class="text-xs text-gray-400">PNG, JPEG, TIFF, DICOM — max 50MB</p>
            </div>
            <div v-else class="w-full">
              <p class="text-sm text-brand-600 font-medium mb-3">Uploading...</p>
              <div class="progress-bar"><div class="progress-fill" :style="{ width: pct + '%' }"></div></div>
              <p class="text-xs text-gray-400 mt-2">{{ pct }}%</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Scan list -->
      <div class="card">
        <div class="card-header">
          <h2 class="font-semibold text-gray-900">Scan History</h2>
          <span class="text-sm text-gray-400">{{ scans.length }} record{{ scans.length !== 1 ? 's' : '' }}</span>
        </div>
        <div v-if="!scans.length" class="flex flex-col items-center justify-center py-14 text-center">
          <svg class="w-10 h-10 text-gray-200 mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M2.25 15.75l5.159-5.159a2.25 2.25 0 013.182 0l5.159 5.159m-1.5-1.5l1.409-1.409a2.25 2.25 0 013.182 0l2.909 2.909m-18 3.75h16.5a1.5 1.5 0 001.5-1.5V6a1.5 1.5 0 00-1.5-1.5H3.75A1.5 1.5 0 002.25 6v12a1.5 1.5 0 001.5 1.5zm10.5-11.25h.008v.008h-.008V8.25zm.375 0a.375.375 0 11-.75 0 .375.375 0 01.75 0z"/></svg>
          <p class="text-gray-400 text-sm">No scans yet — upload one above</p>
        </div>
        <div v-else class="divide-y divide-gray-50">
          <div v-for="s in scans" :key="s.id" class="flex items-center gap-4 p-4 hover:bg-gray-50 transition-colors">
            <div class="w-16 h-16 rounded-xl bg-gray-100 overflow-hidden flex-shrink-0 flex items-center justify-center">
              <img :src="`http://localhost:5000/uploads/${s.filename}`" class="w-full h-full object-cover" @error="e => e.target.style.display='none'" />
            </div>
            <div class="flex-1 min-w-0">
              <p class="font-semibold text-sm text-gray-900">Scan #{{ s.id }}</p>
              <p class="text-xs text-gray-400 mb-1.5">{{ s.uploaded_at?.slice(0,16).replace('T',' ') }}</p>
              <div class="flex items-center gap-2 flex-wrap">
                <span v-if="s.risk_level === 'High'"     class="badge-red">High Risk</span>
                <span v-else-if="s.risk_level === 'Moderate'" class="badge-yellow">Moderate Risk</span>
                <span v-else-if="s.risk_level === 'Low'" class="badge-green">Low Risk</span>
                <span v-if="s.stage"            class="badge-blue">Stage {{ s.stage }}</span>
                <span v-if="s.malignancy_score" class="badge-gray">{{ Number(s.malignancy_score).toFixed(1) }}%</span>
              </div>
            </div>
            <router-link :to="`/scans/${s.id}`" class="btn-primary text-xs py-2 flex-shrink-0">
              {{ s.status === 'analyzed' ? 'View Results →' : 'Analyze →' }}
            </router-link>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAppStore } from '../stores/app.js'
import { scans as scanAPI } from '../api/index.js'

const route   = useRoute()
const router  = useRouter()
const store   = useAppStore()
const isDragging = ref(false)
const uploading  = ref(false)
const pct        = ref(0)

const patient = computed(() => store.current?.patient)
const scans   = computed(() => store.current?.scans || [])

onMounted(() => store.loadOne(route.params.id))

function onDrop(e) { isDragging.value = false; onFile(e.dataTransfer.files[0]) }

async function onFile(file) {
  if (!file) return
  uploading.value = true; pct.value = 0
  const iv = setInterval(() => { if (pct.value < 85) pct.value += Math.random() * 10 }, 150)
  try {
    const fd = new FormData(); fd.append('file', file)
    const res = await scanAPI.upload(route.params.id, fd)
    pct.value = 100; clearInterval(iv)
    setTimeout(() => router.push(`/scans/${res.data.scan_id}`), 500)
  } catch(e) {
    clearInterval(iv); uploading.value = false
    alert('Upload failed: ' + (e.response?.data?.error || e.message))
  }
}
</script>