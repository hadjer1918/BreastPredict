<template>
  <div class="page max-w-3xl">
    <div class="page-header">
      <div><h1 class="page-title">New Patient</h1><p class="page-sub">Register for breast cancer screening</p></div>
      <router-link to="/" class="btn-outline">← Back</router-link>
    </div>

    <div class="card p-8">
      <form @submit.prevent="submit" novalidate>

        <div class="form-section">
          <p class="form-section-title">Personal Information</p>
          <div class="form-grid">
            <div class="form-full">
              <label class="label">Full Name *</label>
              <input v-model="f.name" required class="input" placeholder="e.g. Amira Benali" />
            </div>
            <div>
              <label class="label">Age</label>
              <input v-model="f.age" type="number" min="1" max="120" class="input" placeholder="42" />
            </div>
            <div>
              <label class="label">Gender</label>
              <select v-model="f.gender" class="select">
                <option value="">Select gender</option>
                <option>Female</option><option>Male</option><option>Other</option>
              </select>
            </div>
            <div>
              <label class="label">Date of Birth</label>
              <input v-model="f.dob" type="date" class="input" />
            </div>
            <div>
              <label class="label">Phone</label>
              <input v-model="f.phone" class="input" placeholder="+213 550 000000" />
            </div>
            <div class="form-full">
              <label class="label">Email</label>
              <input v-model="f.email" type="email" class="input" placeholder="patient@example.com" />
            </div>
            <div class="form-full">
              <label class="label">Clinical Notes</label>
              <textarea v-model="f.notes" rows="3" class="input resize-none" placeholder="Symptoms, family history, referral reason..."></textarea>
            </div>
          </div>
        </div>

        <div class="flex items-center justify-end gap-3 pt-5 border-t border-gray-100">
          <router-link to="/" class="btn-outline">Cancel</router-link>
          <button type="submit" :disabled="!f.name || saving" class="btn-primary">
            <span v-if="saving" class="spin border-white"></span>
            <span>{{ saving ? 'Saving...' : 'Create Patient →' }}</span>
          </button>
        </div>

      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '../stores/app.js'

const router = useRouter()
const store  = useAppStore()
const saving = ref(false)
const f = ref({ name:'', age:'', gender:'', dob:'', phone:'', email:'', notes:'' })

async function submit() {
  if (!f.value.name) return
  saving.value = true
  try {
    const res = await store.addPatient(f.value)
    router.push(`/patients/${res.id}`)
  } catch(e) {
    alert('Error: ' + (e.response?.data?.error || e.message))
  } finally {
    saving.value = false
  }
}
</script>