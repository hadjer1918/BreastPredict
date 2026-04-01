import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'dashboard',
    component: () => import('../views/DashboardView.vue'),
  },
  {
    path: '/patients/new',
    name: 'new-patient',
    component: () => import('../views/NewPatientView.vue'),
  },
  {
    path: '/patients/:id',
    name: 'patient',
    component: () => import('../views/PatientView.vue'),
  },
  {
    path: '/scans/:id',
    name: 'scan',
    component: () => import('../views/ScanView.vue'),
  },
  {
    path: '/models',
    name: 'models',
    component: () => import('../views/ModelsView.vue'),
  },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})