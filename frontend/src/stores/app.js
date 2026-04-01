import { defineStore } from 'pinia'
import { patients as api } from '../api/index.js'

export const useAppStore = defineStore('app', {
  state: () => ({
    patients: [],
    current:  null,
    loading:  false,
    error:    null,
  }),

  getters: {
    totalPatients: s => s.patients.length,
    withScans:     s => s.patients.filter(p => p.scan_count > 0).length,
    highRisk:      s => s.patients.filter(p => p.last_risk === 'High').length,
  },

  actions: {
    async loadAll() {
      this.loading = true
      try {
        const r = await api.list()
        this.patients = r.data
      } catch(e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },

    async loadOne(id) {
      this.loading = true
      try {
        const r = await api.get(id)
        this.current = r.data
      } catch(e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },

    async addPatient(data) {
      const r = await api.create(data)
      return r.data
    },

    async removePatient(id) {
      await api.remove(id)
      this.patients = this.patients.filter(p => p.id !== id)
    },
  },
})