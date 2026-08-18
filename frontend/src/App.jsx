import { useCallback, useEffect, useState } from 'react'
import MapView from './components/MapView'
import ControlPanel from './components/ControlPanel'
import { fetchHealth, fetchHospitals, fetchRoute, simulateAccident } from './api/client'

export default function App() {
  const [health, setHealth] = useState(null)
  const [hospitals, setHospitals] = useState([])
  const [accident, setAccident] = useState(null)
  const [routeResult, setRouteResult] = useState(null)
  const [algorithm, setAlgorithm] = useState('aco')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    async function bootstrap() {
      try {
        const [healthData, hospitalData] = await Promise.all([fetchHealth(), fetchHospitals()])
        setHealth(healthData)
        setHospitals(hospitalData.hospitals)
      } catch (err) {
        setError(err.message)
      }
    }
    bootstrap()
  }, [])

  const runRoute = useCallback(async (point, algo = algorithm) => {
    if (!point) return
    setLoading(true)
    setError('')
    try {
      const result = await fetchRoute(point.lat, point.lng, algo)
      setRouteResult(result)
      setAccident(result.accident)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [algorithm])

  const handleMapClick = (point) => {
    setAccident(point)
    setRouteResult(null)
  }

  const handleSimulate = async () => {
    setLoading(true)
    setError('')
    try {
      const simulated = await simulateAccident()
      setAccident(simulated.accident)
      await runRoute(simulated.accident, algorithm)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-shell">
      <ControlPanel
        health={health}
        loading={loading}
        error={error}
        algorithm={algorithm}
        setAlgorithm={setAlgorithm}
        routeResult={routeResult}
        onSimulate={handleSimulate}
        onFindRoute={() => runRoute(accident)}
        accident={accident}
      />
      <main className="map-shell">
        <MapView
          hospitals={hospitals}
          accident={accident}
          route={routeResult?.route}
          dijkstraRoute={routeResult?.dijkstra_route}
          onMapClick={handleMapClick}
        />
      </main>
    </div>
  )
}
