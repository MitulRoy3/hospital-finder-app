const API_BASE = import.meta.env.VITE_API_URL || ''

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/api/health`)
  if (!res.ok) throw new Error('Backend unavailable')
  return res.json()
}

export async function fetchHospitals() {
  const res = await fetch(`${API_BASE}/api/hospitals`)
  if (!res.ok) throw new Error('Failed to load hospitals')
  return res.json()
}

export async function fetchRoute(lat, lng, algorithm = 'aco') {
  const params = new URLSearchParams({ lat, lng, algorithm })
  const res = await fetch(`${API_BASE}/api/route?${params}`)
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || 'Failed to compute route')
  }
  return res.json()
}

export async function simulateAccident(sampleSize = 300) {
  const res = await fetch(`${API_BASE}/api/simulate?sample_size=${sampleSize}`, {
    method: 'POST',
  })
  if (!res.ok) throw new Error('Failed to simulate accident')
  return res.json()
}
