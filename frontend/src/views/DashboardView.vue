<template>
  <div class="page">
    <!-- Header -->
    <div class="page-header">
      <div>
        <h1 class="page-title">Dashboard</h1>
        <p class="page-sub">Breast Cancer Detection · Patient Registry</p>
      </div>
      <router-link to="/patients/new" class="btn-primary">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"/></svg>
        New Patient
      </router-link>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <div class="stat-card">
        <div class="icon-box bg-blue-50"><svg class="w-5 h-5 text-brand-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z"/></svg></div>
        <div><p class="text-xs text-gray-500 mb-0.5">Total Patients</p><p class="text-2xl font-bold text-gray-900">{{ store.totalPatients }}</p></div>
      </div>
      <div class="stat-card">
        <div class="icon-box bg-emerald-50"><svg class="w-5 h-5 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/></svg></div>
        <div><p class="text-xs text-gray-500 mb-0.5">Scans Done</p><p class="text-2xl font-bold text-gray-900">{{ store.withScans }}</p></div>
      </div>
      <div class="stat-card">
        <div class="icon-box bg-red-50"><svg class="w-5 h-5 text-red-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg></div>
        <div><p class="text-xs text-gray-500 mb-0.5">High Risk</p><p class="text-2xl font-bold text-gray-900">{{ store.highRisk }}</p></div>
      </div>
      <div class="stat-card">
        <div class="icon-box bg-purple-50"><svg class="w-5 h-5 text-purple-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/></svg></div>
        <div><p class="text-xs text-gray-500 mb-0.5">Model AUC</p><p class="text-2xl font-bold text-gray-900">0.956</p></div>
      </div>
    </div>

    <!-- Table -->
    <div class="card">
      <div class="card-header">
        <h2 class="font-semibold text-gray-900">Patient Registry</h2>
        <div class="relative">
          <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
          <input v-model="q" type="text" placeholder="Search patients..." class="input pl-9 w-56 text-sm py-2" />
        </div>
      </div>

      <!-- Loading -->
      <div v-if="store.loading" class="flex justify-center items-center py-20">
        <div class="spin border-brand-600"></div>
      </div>

      <!-- Empty -->
      <div v-else-if="!filtered.length" class="flex flex-col items-center justify-center py-20 text-center">
        <div class="w-16 h-16 bg-gray-100 rounded-2xl flex items-center justify-center mb-4">
          <svg class="w-8 h-8 text-gray-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
        </div>
        <p class="text-gray-500 font-medium mb-1">No patients found</p>
        <p class="text-gray-400 text-sm mb-4">Add your first patient to get started</p>
        <router-link to="/patients/new" class="btn-primary">Add Patient</router-link>
      </div>

      <!-- Table -->
      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="table-header">
            <tr>
              <th class="th">Patient</th>
              <th class="th">Age</th>
              <th class="th">Gender</th>
              <th class="th">Scans</th>
              <th class="th">Last Scan</th>
              <th class="th">Status</th>
              <th class="th"></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in filtered" :key="p.id" class="tr">
              <td class="td">
                <div class="flex items-center gap-3">
                  <div class="w-9 h-9 rounded-full bg-gradient-to-br from-brand-400 to-brand-600 flex items-center justify-center text-white text-sm font-semibold flex-shrink-0">{{ p.name?.[0] }}</div>
                  <div>
                    <p class="font-medium text-gray-900 text-sm">{{ p.name }}</p>
                    <p class="text-xs text-gray-400">{{ p.email || '—' }}</p>
                  </div>
                </div>
              </td>
              <td class="td">{{ p.age || '—' }}</td>
              <td class="td">{{ p.gender || '—' }}</td>
              <td class="td"><span class="badge-blue">{{ p.scan_count }} scan{{ p.scan_count !== 1 ? 's' : '' }}</span></td>
              <td class="td text-gray-400 text-xs">{{ p.last_scan ? p.last_scan.slice(0,10) : '—' }}</td>
              <td class="td">
                <span v-if="p.scan_count > 0" class="badge-green">Active</span>
                <span v-else class="badge-gray">New</span>
              </td>
              <td class="td">
                <router-link :to="`/patients/${p.id}`" class="btn-outline text-xs py-1.5 px-3">View →</router-link>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAppStore } from '../stores/app.js'
const store = useAppStore()
const q = ref('')
const filtered = computed(() =>
  store.patients.filter(p => p.name?.toLowerCase().includes(q.value.toLowerCase()))
)
onMounted(() => store.loadAll())
</script>