import axios from 'axios'

const http = axios.create({
  baseURL: 'http://localhost:5000',
  timeout: 60000,
})

// ── Patients ──────────────────────────────────────────────────
export const patients = {
  list:   ()         => http.get('/api/patients'),
  get:    id         => http.get(`/api/patients/${id}`),
  create: data       => http.post('/api/patients', data),
  update: (id, data) => http.put(`/api/patients/${id}`, data),
  remove: id         => http.delete(`/api/patients/${id}`),
}

// ── Scans ─────────────────────────────────────────────────────
export const scans = {
  upload:  (pid, fd)   => http.post(`/api/patients/${pid}/upload`, fd),
  get:     sid         => http.get(`/api/scans/${sid}`),
  analyze: sid         => http.post(`/api/analyze/${sid}`),
  notes:   (sid, data) => http.post(`/api/notes/${sid}`, data),
  imgUrl:  fname       => `http://localhost:5000/uploads/${fname}`,
  report:  sid         => `http://localhost:5000/scans/${sid}/report`,
}

// ── 3 AI Models ───────────────────────────────────────────────
export const models = {
  // Model 1 — Image Detection (EfficientNet-B3 histopathology CNN)
  image: sid => http.post(`/api/model/image/${sid}`),

  // Model 2 — Clinical Prediction (METABRIC · PREDICT-style)
  clinical: data => http.post('/api/model/clinical', data),

  // Model 3 — Survival Prediction (PANCAN BRCA)
  survival: data => http.post('/api/model/survival', data),
}

export default http